#!/usr/bin/env python3
"""Render a silent property-tour interface from a JSON timeline and stills."""

import argparse
from bisect import bisect_right
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import tempfile

import cv2
import numpy as np

import viewer as ui
from viewer import W, H, place, interp, mix


def require(ok, message):
    if not ok:
        raise ValueError(message)


def picture(root, spec):
    """Single 16:9 view or #top / #bottom of a vertically stacked pair."""
    file, _, crop = spec.partition("#")
    src = root / file
    im = cv2.imdecode(np.frombuffer(src.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    require(im is not None, f"Cannot read image {src}")
    if crop:
        require(crop in ("top", "bottom"), f"Unknown crop {spec}")
        half = im.shape[0] // 2
        y = 0 if crop == "top" else half
        im = im[y : y + half]
    h, w = im.shape[:2]
    require(abs(w / h - W / H) < 0.05, f"Prepare a 16:9 view for {spec} ({w}×{h})")
    if crop:
        # Avoid picking up pixels from the opposite exposure at the seam.
        im = im[3:-3, 5:-5]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), (w, h)


def blend(a, b, t):
    return cv2.addWeighted(a, 1 - t, b, t, 0)


class Film:
    def __init__(self, config, root):
        self.fps = Fraction(str(config["fps"]))
        self.count = config["frames"]
        require(
            0 < self.fps <= 240 and type(self.count) is int and self.count > 0,
            "Invalid frame rate or frame count",
        )
        self.brand = config["brand"]
        self.title = config["title"]
        self.rooms = config["rooms"]
        require(1 <= len(self.rooms) <= 5, "Set 1–5 rooms for this panel")
        require(
            0 < len(self.brand) <= 16 and 0 < len(self.title) <= 10,
            "Check brand or title length",
        )
        self.ends = [r["at"] for r in self.rooms] + [self.count]
        self.radii = [
            max(2, round(float(self.fps) * s))
            for s in [0.5] + [0.30] * (len(self.rooms) - 1)
        ]
        prev = 0
        for room, radius in zip(self.rooms, self.radii):
            c = room["at"]
            require(
                type(c) is int and c - radius > prev and c + radius < self.count,
                "Transitions overlap or extend beyond the film",
            )
            require(
                0 < len(room["tab"]) <= 3 and 0 < len(room["name"]) <= 10,
                "Check room name/tab length",
            )
            prev = c + radius

        def keys(k):
            pairs = config[k]
            require(pairs and pairs[0][0] == 0, f"Start {k} at frame 0")
            last = -1
            for f, value in pairs:
                require(
                    type(f) is int and last < f < self.count, f"Invalid {k} frame {f}"
                )
                last = f
            return pairs

        self.select = keys("select")
        require(
            self.select[-1][0] < self.ends[0] - self.radii[0],
            "Finish floor selection before entry",
        )
        levels = keys("light")
        require(all(0 <= v <= 1 for _, v in levels), "Light must be between 0 and 1")
        self.light = np.interp(np.arange(self.count), *zip(*levels))
        self.floor = str(self.select[-1][1])
        self.facade, dim = picture(root, config["facade"])
        self.polygons = {}
        for _, floor in self.select:
            key = str(floor)
            require(
                key.isdigit() and len(key) <= 3,
                "Use numeric floor labels with up to three digits",
            )
            v = np.asarray(config["floors"][key], float) / dim
            require(
                v.ndim == 2
                and v.shape[0] >= 3
                and v.shape[1] == 2
                and np.all((v >= 0) & (v <= 1)),
                f"Check {key}F polygon against facade dimensions {dim}",
            )
            pts = np.rint(v * (W - 1, H - 1)).astype(np.int32)
            require(cv2.contourArea(pts) > 20, f"Degenerate polygon for {key}F")
            self.polygons[key] = pts
        self.plates = []
        self.moves = []
        for i, r in enumerate(self.rooms):
            specs = r["images"]
            require(
                len(specs) in (2, 3, 4), "Provide 2–4 aligned lighting views per room"
            )
            self.plates.append([picture(root, s)[0] for s in specs])
            start = self.ends[i] + self.radii[i]
            stop = self.ends[i + 1] - (
                self.radii[i + 1] if i + 1 < len(self.rooms) else 0
            )
            motion = np.flatnonzero(np.abs(np.diff(self.light[start:stop])) > 1e-6)
            self.moves.append(
                (start + int(motion[0]), start + int(motion[-1]) + 1)
                if len(motion)
                else (start, start)
            )
        self.cuts = self.ends[:-1]

    def exposure(self, s, p):
        views = self.plates[s]
        stops = {2: [0, 1], 3: [0, 0.5, 1], 4: [0, 0.5, 0.735, 1]}[len(views)]
        k = max(0, bisect_right(stops, p) - 1)
        if k == len(views) - 1:
            return k, k, 0
        t = (p - stops[k]) / (stops[k + 1] - stops[k])
        return k, k + 1, mix(t, ui.smooth(t), 0.58)

    @lru_cache(maxsize=32)
    def thumbnail(self, s, k):
        return cv2.resize(self.plates[s][k], (182, 104), interpolation=cv2.INTER_AREA)

    @lru_cache(maxsize=40)
    def panel(self, s):
        a = ui.Art(277, 90 + 75 * len(self.rooms))
        a.t(24, 39, self.floor + "F", 38, "num")
        a.t(249, 40, "空间导览", 21, "cn", ui.white, 1.5, "rm")
        a.line((21, 75, 255, 75), (255, 250, 226, 103), 1.4)
        for i, r in enumerate(self.rooms):
            y = 121 + i * 75
            if s == i:
                a.box(
                    (12, y - 34, 265, y + 34),
                    12,
                    (254, 234, 187, 60),
                    (255, 233, 182, 232),
                    1.6,
                )
                a.ring(243, y, 5, ui.gold)
            else:
                a.line((239, y - 6, 245, y, 239, y + 6), ui.white, 2.3)
            a.t(137, y, r["tab"], 23, "cn", ui.ivory if i == s else ui.white, 1)
        return a.done()

    @lru_cache(maxsize=100)
    def small(self, i, k):
        a = ui.Art(91, 52)
        a.thumb(0, 0, 91, 52, self.thumbnail(i, k))
        return a.done()

    def cursor(self, s, f, p):
        start = self.ends[s] + self.radii[s]
        last = s == len(self.rooms) - 1
        stop = self.ends[s + 1] - (0 if last else self.radii[s + 1])
        down, up = self.moves[s]
        glide = max(1, round(0.85 * float(self.fps)))
        # Arrive at the slider before it moves. Return to the button before the next cut.
        t = interp(
            f, min(start, down - 1) if down - start < glide else down - glide, down
        )
        if not last:
            t *= 1 - interp(f, up, max(up + 1, stop - 3))
        age = f - down if f < stop - 3 or last else f - (stop - 3)
        return mix(862, 130 + 390 * p, t), 794 - 44 * np.sin(t * np.pi), age

    def inside(self, f, s, opacity):
        p = self.light[f]
        i, j, t = self.exposure(s, p)
        bg = blend(self.plates[s][i], self.plates[s][j], t)
        if opacity <= 0:
            return bg
        layer = bg.copy() if opacity < 1 else bg
        place(layer, ui.shade(False))
        place(layer, ui.header(self.brand, True))
        place(
            layer, ui.title(self.rooms[s]["name"], s + 1), 97, 535 + 16 * (1 - opacity)
        )
        h = 90 + 75 * len(self.rooms)
        x, y = 1266 + round(18 * (1 - opacity)), (H - h) // 2
        ui.glass(layer, x, y, 277, h)
        place(layer, self.panel(s), x, y)
        for row in range(len(self.rooms)):
            a, b, u = self.exposure(row, p)
            ta, alpha = self.small(row, a)
            tb, _ = self.small(row, b)
            place(layer, (blend(ta, tb, u), alpha), x + 24, y + 95 + row * 75)
        ui.slider(layer, p)
        px, py, age = self.cursor(s, f, p)
        tab = self.rooms[s + 1]["tab"] if s + 1 < len(self.rooms) else ""
        place(layer, ui.onward(tab, px > 705 and py > 770), 681, 754)
        ui.point(layer, px, py, age)
        return layer if opacity >= 1 else blend(bg, layer, opacity)

    @lru_cache(maxsize=4)
    def highlight(self, n):
        pts = self.polygons[n]
        mask = np.zeros((H, W), np.uint8)
        cv2.fillPoly(mask, [pts], 255, cv2.LINE_AA)
        glow = cv2.resize(
            cv2.GaussianBlur(cv2.resize(mask, (400, 225)), (0, 0), 4.5), (W, H)
        )
        outline = np.zeros_like(mask)
        cv2.polylines(outline, [pts], True, 255, 3, cv2.LINE_AA)
        alpha = (mask.astype(np.float32) * 0.58 / 255)[:, :, None]
        effect = (
            alpha * [36, 195, 255]
            + glow[:, :, None] * [0.02, 0.16, 0.28]
            + outline[:, :, None] * 0.88
        )
        return np.minimum(effect, 255).astype(np.uint8), cv2.cvtColor(
            (255 * (1 - alpha)).astype(np.uint8), cv2.COLOR_GRAY2BGR
        )

    def outside(self, f, opacity):
        n = str(next(k for at, k in reversed(self.select) if at <= f))
        pts = self.polygons[n]
        x, y, w, h = cv2.boundingRect(pts)
        cx, cy = x + w / 2, y + h / 2
        img = self.facade.copy()
        if opacity > 0:
            top = img.copy() if opacity < 1 else img
            place(top, ui.shade(True))
            place(top, self.highlight(n))
            place(top, ui.header(self.brand, False))
            place(top, ui.title(self.title, 0), 92, 205)
            ui.glass(top, 1300, 280, 250, 277)
            place(top, ui.menu(n, len(self.rooms), self.rooms[0]["tab"]), 1300, 280)
            ui.slider(top, self.light[f])
            ui.point(top, cx, cy, f - (self.cuts[0] - self.radii[0] - 3))
            if opacity < 1:
                img = blend(img, top, opacity)
        # Keep the camera within the facade plate, including recessed top floors.
        t = interp(f, self.cuts[0] - self.radii[0], self.cuts[0] + self.radii[0])
        if t:
            z = 1 + 4.3 * t**1.3
            left = np.clip((W / 2 - cx) * t + cx * (1 - z), W * (1 - z), 0)
            up = np.clip((H / 2 - cy) * t + cy * (1 - z), H * (1 - z), 0)
            img = cv2.warpAffine(
                img,
                np.float32([[z, 0, left], [0, z, up]]),
                (W, H),
                borderMode=cv2.BORDER_REPLICATE,
            )
        return img

    def frame(self, f):
        for s, (center, radius) in enumerate(zip(self.cuts, self.radii)):
            if f < center - radius:
                return self.inside(f, s - 1, 1) if s else self.outside(f, 1)
            if f <= center + radius:
                t = (f - center) / radius
                fade = 1 - interp(t, -1, -0.33)
                outgoing = self.inside(f, s - 1, fade) if s else self.outside(f, fade)
                incoming = self.inside(f, s, interp(t, 0.33, 1))
                return blend(outgoing, incoming, interp(t, -0.77, 0.77))
        return self.inside(f, len(self.rooms) - 1, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config", type=Path)
    p.add_argument(
        "--assets",
        type=Path,
        help="Root for images (default: folder containing the JSON)",
    )
    p.add_argument(
        "--font", type=Path, help="CJK font file, e.g. NotoSansCJKsc-Regular.otf"
    )
    p.add_argument(
        "--out", type=Path, required=True, help="New .mp4, or .png with --frame"
    )
    p.add_argument("--frame", type=int, help="Preview a single frame (0-based)")
    args = p.parse_args()
    try:
        output = args.out.resolve()
        require(not output.exists(), f"Output already exists: {output}")
        require(
            output.suffix.lower() == (".mp4" if args.frame is None else ".png"),
            "Check --out extension",
        )
        cv2.setNumThreads(4)
        ui.setup_fonts(args.font)
        config = json.loads(args.config.read_text(encoding="utf-8"))
        film = Film(config, args.assets or args.config.parent)
        output.parent.mkdir(parents=True, exist_ok=True)
        if args.frame is not None:
            require(0 <= args.frame < film.count, "Preview frame outside film")
            with output.open("xb") as stream:
                stream.write(cv2.imencode(".png", film.frame(args.frame))[1])
            return
        with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
            partial = Path(tmp) / "movie.mp4"
            cmd = [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-s",
                f"{W}x{H}",
                "-framerate",
                str(film.fps),
                "-i",
                "pipe:0",
                "-an",
                "-vf",
                "scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "16",
                "-colorspace",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_primaries",
                "bt709",
                "-movflags",
                "+faststart",
                str(partial),
            ]
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
                for n in range(film.count):
                    proc.stdin.write(memoryview(film.frame(n)))
            require(proc.returncode == 0, "FFmpeg encode failed")
            require(not output.exists(), "Output already exists")
            partial.rename(output)
        print(f"{output} | {film.count} frames | {film.fps} fps")
    except (
        OSError,
        ValueError,
        ZeroDivisionError,
        KeyError,
        TypeError,
        cv2.error,
    ) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
