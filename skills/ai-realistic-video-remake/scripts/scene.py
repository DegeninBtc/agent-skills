"""Temporal person matting and cover-cropped background compositing."""
import math

import cv2 as cv
import numpy as np

from portrait import blob, read_image, session, smoothstep


class Reflections:
    """Animate existing highlights in the water region while leaving banks and rocks stable."""
    def __init__(self, plate, line):
        thumb = cv.resize(plate, (256, 384), interpolation=cv.INTER_AREA)
        b, g, r = cv.split(thumb.astype(np.float32))
        h, w = b.shape
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        water = smoothstep(line, line + .042, y / h)
        water *= smoothstep(-33, 1, b - g) * smoothstep(46, 112, g)
        self.weight = cv.GaussianBlur(water, (0, 0), 1.1) * smoothstep(96, 227, (b + g + r) / 3)
        self.horizontal = x * .47 + 5 * np.sin(y * .12)
        self.vertical = y * .89 + np.cos(x * .16)

    def add(self, plate, seconds):
        t = seconds
        first = np.sin(1.45 * self.vertical - 7.5 * t + 2.4 * np.sin(self.horizontal * .72 + 3.2 * t))
        second = np.sin(self.vertical * .58 - self.horizontal * .32 - 3.5 * t)
        glints = smoothstep(1.1, 1.96, first + second) * self.weight
        light = cv.GaussianBlur((glints * 78).astype(np.uint8), (0, 0), .74)
        full = cv.resize(light, (plate.shape[1], plate.shape[0]))
        return cv.add(plate, cv.cvtColor(full, cv.COLOR_GRAY2BGR))


class Scene:
    def __init__(self, background, model, size, blur, outdoor, water_line):
        self.model = session(model)
        self.state = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]
        self.size = size
        width, height = size
        factor = min(1, 1280 / max(size))
        self.work_size = (round(width * factor), round(height * factor))
        self.ratio = np.array([min(1, 480 / max(self.work_size))], np.float32)
        self.outdoor = outdoor
        image = read_image(background)
        h, w = image.shape[:2]
        scale = max(width / w, height / h)
        if outdoor:
            scale *= 1.045
        enlarged = cv.resize(image, (round(w * scale), round(h * scale)), interpolation=cv.INTER_CUBIC)
        # Crop before applying the optional camera drift, even on extreme aspect ratios.
        self.extra = round(min(size) * .02) if outdoor else 0
        x = (enlarged.shape[1] - width) // 2 - self.extra
        y = (enlarged.shape[0] - height) // 2 - self.extra
        self.plate = enlarged[y:y + height + 2 * self.extra, x:x + width + 2 * self.extra]
        self.bokeh = self.plate
        self.focus = None
        self.water = Reflections(self.plate, water_line) if water_line is not None else None
        if blur > 0:
            sigma = blur * min(size) / 1080
            self.bokeh = cv.GaussianBlur(self.plate, (0, 0), sigma)

    def alpha(self, frame):
        small = cv.resize(frame, self.work_size, interpolation=cv.INTER_AREA)
        inputs = {"src": blob(small), "downsample_ratio": self.ratio}
        inputs.update({f"r{i}i": tensor for i, tensor in enumerate(self.state, 1)})
        _, matte, *self.state = self.model.run(None, inputs)
        mask = smoothstep(.025, .96, cv.GaussianBlur(matte[0, 0], (0, 0), .55))
        if self.outdoor:
            # Local support above the hair only. Avoid keying an entire bright sky.
            h, w = mask.shape
            top = round(h * .43)
            b, g, r = cv.split(small[:top].astype(np.float32))
            warm = smoothstep(17, 3, g - r)
            dark = smoothstep(79, 34, g) * smoothstep(16, 3, g - b)
            silver = smoothstep(134, 218, r) * smoothstep(19, 4, g - r) * smoothstep(32, 6, b - r)
            sky = smoothstep(167, 227, g) * smoothstep(-3, 6, g - r) * smoothstep(-7, 1, b - r)
            gray = cv.cvtColor(small[:top], cv.COLOR_BGR2GRAY)
            edges = cv.morphologyEx(gray, cv.MORPH_GRADIENT, np.ones((11, 11), np.uint8))
            key = np.maximum.reduce([dark, silver, warm * smoothstep(1, 14, r - g)])
            key *= (1 - sky) * np.maximum(smoothstep(13, 56, edges.astype(np.float32)),
                                           1 - smoothstep(122, 219, g))
            seed = cv.resize((mask[:top] > .64).astype(np.float32), (96, 96))
            area = cv.dilate(seed, cv.getStructuringElement(cv.MORPH_ELLIPSE, (21, 73)))
            support = cv.resize(cv.GaussianBlur(area, (0, 0), 2), (w, top))
            fade = smoothstep(top - 1, .80 * top, np.arange(top, dtype=np.float32))[:, None]
            mask[:top] = np.maximum(mask[:top], cv.GaussianBlur(key, (0, 0), .85) * support * fade)
        return cv.resize(mask.astype(np.float32), self.size)

    def composite(self, frame, alpha, seconds):
        plate = self.bokeh
        if self.outdoor:
            # Lead approaching the lens pulls focus away from the scenery.
            target = float(smoothstep(.09, .54, alpha[::12, ::12].mean()))
            self.focus = target if self.focus is None else self.focus * .86 + target * .14
            plate = cv.addWeighted(self.plate, 1 - self.focus, self.bokeh, self.focus, 0)
        if self.water:
            plate = self.water.add(plate, seconds)
        if self.extra:
            dx = self.extra * (1 + .72 * math.sin(seconds * 1.16))
            dy = self.extra * (1 + .58 * math.cos(seconds * 1.52))
            plate = cv.warpAffine(plate, np.float32([[1, 0, -dx], [0, 1, -dy]]), self.size)
        cv.blendLinear(frame, plate, alpha, 1 - alpha, dst=frame)
        if self.outdoor:
            # Gentle warm highlights and cooler shadow tones.
            cv.LUT(frame, DAYLIGHT, dst=frame)


LEVELS = [0, 25, 65, 128, 192, 230, 255]
DAYLIGHT = np.stack([
    np.interp(np.arange(256), LEVELS, channel) for channel in (
        [12, 26, 60, 122, 186, 226, 251],
        [7, 23, 64, 132, 197, 234, 253],
        [5, 21, 62, 132, 201, 238, 255],
    )
], axis=-1).astype(np.uint8)[None]
