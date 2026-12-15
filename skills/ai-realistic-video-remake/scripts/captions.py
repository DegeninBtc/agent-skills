"""UTF-8 SRT or dialogue JSON, timed on the original source timeline."""
import json
import re
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def seconds(stamp):
    hours, minutes, value = stamp.replace(",", ".").split(":")
    return int(hours) * 3600 + int(minutes) * 60 + float(value)


def read_cues(path):
    data = path.read_text(encoding="utf-8-sig").strip()
    if path.suffix.lower() == ".json":
        rows = json.loads(data)
        if isinstance(rows, dict):
            rows = rows["dialogue"]
        for row in rows:
            yield float(row["start"]), float(row.get("caption_end", row.get("end"))), row["text"]
        return
    for block in re.split(r"\n\s*\n", data):
        lines = block.splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        start, end = lines[0].split("-->")
        yield seconds(start.strip()), seconds(end.strip()), "\n".join(lines[1:])


class Captions:
    def __init__(self, path, font, size, box, position):
        self.cues = sorted(read_cues(path))
        if not self.cues:
            raise ValueError("字幕为空")
        last = 0
        for start, end, text in self.cues:
            if start < last or not start < end or not text.strip():
                raise ValueError("字幕须非空且时间有效，重叠的多行字幕请合为一条")
            last = end
        self.font = str(font)
        self.size = size
        self.box = box
        self.position = position
        self.index = 0
        self.previous = None

    def at(self, time):
        while self.index < len(self.cues) and time >= self.cues[self.index][1]:
            self.index += 1
        if self.index < len(self.cues) and time >= self.cues[self.index][0]:
            return self.cues[self.index][2]
        return ""

    def clean(self, frame):
        if not self.box:
            return
        w, h = self.size
        x0, y0, x1, y1 = self.box
        roi = frame[round(y0*h):round(y1*h), round(x0*w):round(x1*w)]
        gray = cv.cvtColor(roi, cv.COLOR_BGR2GRAY)
        # White strokes adjacent to a dark outline inside a user-measured band.
        k = 2 * max(2, round(w / 220)) + 1
        ring = cv.getStructuringElement(cv.MORPH_ELLIPSE, (k, k))
        strokes = (gray > 195) & (cv.dilate(np.uint8(gray < 65), ring) > 0)
        mask = cv.dilate(np.uint8(strokes) * 255, ring, iterations=2)
        if mask.any():
            roi[:] = cv.inpaint(roi, mask, max(2, k // 2), cv.INPAINT_TELEA)

    def render(self, text):
        width, height = self.size
        base = round(min(width * .063, height * .079))
        edge = max(1, round(base * .045))
        scratch = ImageDraw.Draw(Image.new("L", (1, 1)))
        for font_size in range(max(8, base), 5, -1):
            font = ImageFont.truetype(self.font, font_size)
            bounds = scratch.multiline_textbbox((0, 0), text, font, align="center", stroke_width=edge)
            w, h = bounds[2] - bounds[0], bounds[3] - bounds[1]
            if w <= width * .90 and h <= height * .22:
                break
        else:
            raise ValueError("字幕过长，请断句或缩短单条字幕")
        image = Image.new("RGBA", (w, h))
        draw = ImageDraw.Draw(image)
        draw.multiline_text((-bounds[0], -bounds[1]), text, font=font, align="center",
                            fill=(255, 250, 234), stroke_width=edge, stroke_fill=(18, 21, 17, 245))
        self.label = np.asarray(image)
        self.previous = text

    def draw(self, frame, text):
        if text != self.previous:
            self.render(text)
        h, w = self.label.shape[:2]
        left = (self.size[0] - w) // 2
        top = np.clip(round(self.position * self.size[1] - h / 2), 0, self.size[1] - h)
        roi = frame[top:top+h, left:left+w]
        alpha = self.label[:, :, 3:4].astype(np.float32) / 255
        roi[:] = roi * (1 - alpha) + self.label[:, :, 2::-1] * alpha
