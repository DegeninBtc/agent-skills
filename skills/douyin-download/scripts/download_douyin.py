#!/usr/bin/env python3
"""Download Douyin shares through the BugPK parser and record a batch manifest."""

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

API = "https://api.bugpk.com/api/douyin"
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
SHORT_URL = re.compile(r"https://v\.douyin\.com/[A-Za-z0-9_-]+/?")
WORK_ID = re.compile(r"/(?:video|note)/(\d+)(?=[/?#]|$)")
IMAGE_EXTENSIONS = {"mjpeg": "jpg", "png": "png", "webp": "webp", "gif": "gif", "bmp": "bmp"}
NETWORK_ERRORS = (OSError, HTTPException, ValueError)


class ResolveError(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status


def request(url, media=False):
    headers = {"User-Agent": USER_AGENT}
    if media:
        headers["Referer"] = "https://www.douyin.com/"
    return urlopen(Request(url, headers=headers), timeout=30)


def resolve(short_url):
    url = f"{API}?{urlencode({'url': short_url})}"
    outage_detail = None
    for attempt in range(3):
        try:
            with request(url) as response:
                payload = json.load(response)
            if not isinstance(payload, dict):
                raise ValueError("Invalid response from parser")
            code = str(payload.get("code"))
            if code == "200" and isinstance(payload.get("data"), dict) and payload["data"]:
                return payload["data"]
            detail = f"Parser JSON code {code}"
        except HTTPError as error:
            code = str(error.code)
            detail = f"Parser HTTP {code}"
            error.close()
        except NETWORK_ERRORS as error:
            code = ""
            detail = f"Parser request failed ({type(error).__name__})"

        if code == "404":
            raise ResolveError("deleted", detail)
        if code == "522":
            outage_detail = detail
        if attempt < 2:
            time.sleep(3)

    if outage_detail:
        raise ResolveError("resolver_522", outage_detail)
    raise ResolveError("resolve_failed", detail)


def redirected_id(short_url):
    try:
        with request(short_url) as response:
            final_url = response.geturl()
    except HTTPError as error:
        final_url = error.geturl()
        error.close()
    except NETWORK_ERRORS:
        return None
    match = WORK_ID.search(urlsplit(final_url).path)
    return match.group(1) if match else None


def probe(path):
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
            capture_output=True, text=True, check=True, timeout=30,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        raise ValueError("ffprobe could not read the media") from error
    info = json.loads(result.stdout)
    stream = next(
        (
            stream for stream in info.get("streams", [])
            if stream.get("codec_type") == "video"
            and not stream.get("disposition", {}).get("attached_pic")
        ),
        {},
    )
    if not stream.get("width") or not stream.get("height"):
        raise ValueError("Media has no valid resolution")
    return stream, info.get("format", {})


def media_url(value):
    return value.get("url") if isinstance(value, dict) else value


def save_media(value, output, stem, video):
    url = media_url(value)
    if not isinstance(url, str) or not url.startswith(("https://", "http://")):
        raise ValueError("Missing or invalid media URL")

    with tempfile.TemporaryDirectory(dir=output) as folder:
        staged = Path(folder) / "download"
        with request(url, media=True) as response, staged.open("wb") as destination:
            content_type = response.headers.get_content_type()
            content_length = response.headers.get("Content-Length", "").strip()
            shutil.copyfileobj(response, destination)
        size = staged.stat().st_size
        if size == 0:
            raise ValueError("Empty download")
        if content_length.isascii() and content_length.isdecimal() and size != int(content_length):
            raise ValueError("Incomplete download")

        stream, container = probe(staged)
        details = {"width": stream["width"], "height": stream["height"]}
        if video:
            duration = float(container.get("duration") or 0)
            if "mp4" not in container.get("format_name", "").split(","):
                raise ValueError("Invalid MP4 container")
            if not math.isfinite(duration) or duration <= 0:
                raise ValueError("Video has no valid duration")
            extension = "mp4"
            details["duration_seconds"] = duration
        else:
            extension = IMAGE_EXTENSIONS.get(stream.get("codec_name"))
            if content_type == "image/avif" and stream.get("codec_name") == "av1":
                extension = "avif"
            if not extension:
                raise ValueError("Unsupported image format")

        filename = f"{stem}.{extension}"
        staged.replace(output / filename)
    return filename, details


def file_component(value, fallback, byte_limit):
    clean = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", str(value or ""))
    return clean.encode("utf-8")[:byte_limit].decode("utf-8", "ignore").strip(" .") or fallback


def download_video(data, output, stem, entry):
    candidates = [data.get("url")]
    backups = data.get("video_backup")
    if isinstance(backups, list) and backups:
        candidates.append(backups[0])

    errors = []
    for index, candidate in enumerate(candidates):
        try:
            filename, details = save_media(candidate, output, stem, video=True)
        except NETWORK_ERRORS as error:
            errors.append(media_error(error))
            continue
        entry.update(details, files=[filename], status="downloaded", used_backup=index > 0)
        return
    entry.update(status="download_failed", error=" / ".join(errors))


def media_error(error):
    if isinstance(error, HTTPError):
        error.close()
        return f"HTTP {error.code}"
    if isinstance(error, ValueError):
        return str(error)
    return type(error).__name__


def download_images(data, output, stem, entry):
    images = data.get("images")
    if not isinstance(images, list) or not images:
        entry.update(status="download_failed", error="Parser returned no images")
        return
    errors = {}
    for index, image in enumerate(images, start=1):
        try:
            filename, _ = save_media(image, output, f"{stem}-{index:02d}", video=False)
            entry["files"].append(filename)
        except NETWORK_ERRORS as error:
            errors[str(index)] = media_error(error)
    if errors:
        status = "partial" if entry["files"] else "download_failed"
        entry.update(status=status, image_errors=errors)
    else:
        entry["status"] = "downloaded"


def process(entry, output, digits):
    entry.pop("error", None)
    short_url = entry["short_url"]
    try:
        data = resolve(short_url)
    except ResolveError as error:
        entry.update(status=error.status, error=str(error))
        if error.status != "deleted" and entry["video_id"] is None:
            entry["video_id"] = redirected_id(short_url)
        return

    author = data.get("author")
    entry.update(
        title=data.get("title"),
        author=author.get("name") if isinstance(author, dict) else None,
        video_id=data.get("video_id") or entry["video_id"],
        duration=data.get("duration"),
        type=data.get("type"),
    )
    name = file_component(entry["author"], "未知作者", 48)
    title = file_component(entry["title"], "无标题", 120)
    stem = f"{entry['index']:0{digits}d}-{name}-{title}"
    if data.get("type") == "video":
        download_video(data, output, stem, entry)
    else:
        download_images(data, output, stem, entry)


def read_entries(path):
    entries = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        tag, separator, share = line.partition("\t")
        match = SHORT_URL.search(share if separator else line)
        entries.append(dict(
            index=len(entries) + 1,
            tag=(tag.strip() or None) if separator else None,
            short_url=match.group() if match else None,
            title=None, author=None, video_id=None, duration=None, files=[],
            status="pending" if match else "invalid_link",
        ))
    return entries


def save_manifest(path, entries):
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / path.name
        staged.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staged.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("links", type=Path, help="UTF-8 file with one share per line")
    parser.add_argument("--output", type=Path, required=True, help="Output directory for this batch")
    parser.add_argument("--no-wait-522", action="store_true", help="Skip five-minute retry rounds")
    args = parser.parse_args()

    if not shutil.which("ffprobe"):
        parser.error("ffprobe is required")
    entries = read_entries(args.links)
    if not entries:
        parser.error("the input file contains no entries")
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = args.output / "manifest.json"
    try:
        with manifest.open("x", encoding="utf-8") as initial:
            json.dump(entries, initial, ensure_ascii=False, indent=2)
    except FileExistsError:
        parser.error("this output directory already has a manifest. Choose a directory for the new batch")

    digits = max(2, len(str(len(entries))))
    pending = [entry for entry in entries if entry["status"] == "pending"]
    for round_index in range(1 if args.no_wait_522 else 7):
        if not pending:
            break
        if round_index:
            print(f"Retrying {len(pending)} parser 522 result(s) in 5 minutes", flush=True)
            time.sleep(300)
        for entry in pending:
            process(entry, args.output, digits)
            save_manifest(manifest, entries)
            print(f"{entry['index']}/{len(entries)} {entry['status']}", flush=True)
        pending = [entry for entry in pending if entry["status"] == "resolver_522"]

    downloaded = sum(entry["status"] == "downloaded" for entry in entries)
    print(f"{downloaded}/{len(entries)} downloaded. Manifest: {manifest}")
    return 0 if downloaded == len(entries) else 1


if __name__ == "__main__":
    raise SystemExit(main())
