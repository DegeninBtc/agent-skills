#!/usr/bin/env python3
"""Replace the soundtrack of an MP4 without re-encoding its picture."""

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path
import shutil
import subprocess
import tempfile


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        parser.error("Install FFmpeg with FFprobe and add them to PATH.")
    if not args.video.is_file() or not args.audio.is_file():
        parser.error("Both input files must exist.")
    if args.output.suffix.lower() != ".mp4":
        parser.error("The output filename must end with .mp4.")
    if args.output.exists() or args.output.is_symlink():
        parser.error(f"The output already exists: {args.output}")
    if not args.output.parent.is_dir():
        parser.error(f"Create the output directory first: {args.output.parent}")

    read_duration = subprocess.run(
        [
            ffprobe, "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=duration", "-of", "csv=p=0",
            str(args.video.resolve()),
        ],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        duration = Decimal(read_duration.stdout.strip())
        if not duration.is_finite() or duration <= 0:
            raise InvalidOperation
    except InvalidOperation:
        parser.error("The input must report a positive duration for its first video stream.")

    with tempfile.TemporaryDirectory(dir=args.output.parent) as work:
        staged = Path(work, "result.mp4")
        subprocess.run(
            [
                ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error",
                "-i", str(args.video.resolve()), "-i", str(args.audio.resolve()),
                "-map", "0:v:0", "-map", "1:a:0",
                "-map_metadata", "0", "-map_metadata:s:a:0", "1:s:a:0",
                "-c:v", "copy",
                "-af", f"asetpts=PTS-STARTPTS,apad,atrim=duration={duration:f}",
                "-c:a", "aac", "-b:a", "320k",
                "-movflags", "+faststart", str(staged.resolve()),
            ],
            check=True,
        )
        # Publish the finished file atomically. Keep any file created in the meantime.
        try:
            args.output.hardlink_to(staged)
        except FileExistsError:
            parser.error(f"The output already exists: {args.output}")


if __name__ == "__main__":
    main()
