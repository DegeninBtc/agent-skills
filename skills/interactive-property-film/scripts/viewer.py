"""Draw the 16:9 property viewer. Panels use premultiplied, cached layers."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 900
white = (255, 255, 250, 255)
ivory = (255, 246, 215, 255)
gold = (255, 221, 150, 255)
ink = (15, 33, 41, 255)


def mix(a, b, r):
    return a + (b - a) * r


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def interp(t, a, b):
    return smooth((t - a) / (b - a))


def setup_fonts(override=None):
    global fallback
    options = [
        ("/System/Library/Fonts/STHeiti Medium.ttc", 1),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 2),
        ("C:/Windows/Fonts/msyh.ttc", 0),
        ("C:/Windows/Fonts/simhei.ttf", 0),
        ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    ]
    if override:
        options = [(override, 0)]
    fallback = next(((str(p), i) for p, i in options if Path(p).is_file()), None)
    if not fallback:
        raise ValueError("Provide a CJK font using --font /path/to/font.ttf")
    font.cache_clear()


@lru_cache(None)
def font(style, size):
    styles = {
        "song": ("Supplemental/Songti.ttc", 1),
        "en": ("Avenir Next.ttc", 2),
        "num": ("Supplemental/Baskerville.ttc", 0),
        "bk": ("Supplemental/Baskerville.ttc", 4),
    }
    path, ix = fallback
    if style in styles:
        file, index = styles[style]
        file = Path("/System/Library/Fonts") / file
        if file.is_file():
            path, ix = str(file), index
    return ImageFont.truetype(path, size, index=ix)


# Small graphic layers are supersampled and cached. Blend in premultiplied space.
class Art:
    def __init__(self, w, h, k=2):
        self.k = k
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w * k, h * k))
        self.d = ImageDraw.Draw(self.im)

    def p(self, vals):
        return tuple(round(v * self.k) for v in vals)

    def line(self, xy, c=white, width=2):
        self.d.line(self.p(xy), fill=c, width=round(width * self.k), joint="curve")

    def poly(self, xy, c=white):
        self.d.polygon(self.p(xy), fill=c)

    def ring(self, x, y, r, c=white, stroke=None, width=1):
        self.d.ellipse(
            self.p((x - r, y - r, x + r, y + r)),
            fill=c,
            outline=stroke,
            width=round(width * self.k),
        )

    def box(self, rect, r, fill=None, outline=None, w=1):
        self.d.rounded_rectangle(
            self.p(rect), int(r * self.k), fill, outline, round(self.k * w)
        )

    def t(self, x, y, s, size, style="cn", color=white, space=0, anc="lm"):
        ft = font(style, round(size * self.k))
        if not space:
            self.d.text(self.p((x, y)), s, font=ft, fill=color, anchor=anc)
            return
        lengths = [ft.getlength(letter) / self.k for letter in s]
        full = sum(lengths) + space * (len(s) - 1)
        x -= dict(l=0, m=full / 2, r=full)[anc[0]]
        for letter, length in zip(s, lengths):
            self.d.text(
                self.p((x, y)), letter, font=ft, fill=color, anchor="l" + anc[1]
            )
            x += length + space

    def arrow(self, x, y, w=24, c=white):
        a = 1 if w > 0 else -1
        self.line((x, y, x + w, y), c, 2.1)
        self.line((x + w - a * 8, y - 8, x + w, y, x + w - a * 8, y + 8), c, 2.1)

    def thumb(self, x, y, w, h, pic):
        p = Image.fromarray(cv2.cvtColor(pic, cv2.COLOR_BGR2RGB)).resize(
            (w * self.k, h * self.k), Image.Resampling.LANCZOS
        )
        mask = Image.new("L", p.size)
        ImageDraw.Draw(mask).rounded_rectangle(
            (0, 0, p.width - 1, p.height - 1), radius=6 * self.k, fill=255
        )
        self.im.paste(p, self.p((x, y)), mask)

    def done(self, shadow=0):
        snap = self.im
        if shadow:
            sh = Image.new("RGBA", snap.size, (2, 13, 21, 0))
            sh.putalpha(
                snap.getchannel("A")
                .filter(ImageFilter.GaussianBlur(shadow * self.k))
                .point(lambda i: min(210, 1.4 * i))
            )
            snap = Image.alpha_composite(sh, snap)
        p = np.array(
            snap.convert("RGBa").resize((self.w, self.h), Image.Resampling.LANCZOS)
        )
        return np.ascontiguousarray(p[:, :, :3][:, :, ::-1]), cv2.cvtColor(
            255 - p[:, :, 3], cv2.COLOR_GRAY2BGR
        )


def place(img, layer, x=0, y=0, opacity=1.0):
    if opacity <= 0:
        return
    x = int(round(x))
    y = int(round(y))
    col, inv = layer
    h, w = inv.shape[:2]
    X, Y = max(x, 0), max(y, 0)
    if X >= W or Y >= H or x + w <= 0 or y + h <= 0:
        return
    part = img[Y : min(H, y + h), X : min(W, x + w)]
    q = np.s_[Y - y : Y - y + part.shape[0], X - x : X - x + part.shape[1]]
    out = cv2.add(cv2.multiply(part, inv[q], scale=1 / 255), col[q])
    if opacity > 0.999:
        part[:] = out
    else:
        cv2.addWeighted(part, 1 - opacity, out, opacity, 0, dst=part)


@lru_cache(None)
def header(brand, indoor):
    a = Art(W, 102)
    # A sunrise over the two ridges, with two ripples in the lake below.
    a.ring(119, 42, 6.5, gold)
    a.line((96, 63, 113, 47, 134, 63), white, 3)
    a.line((123, 54, 135, 42, 155, 63, 96, 63), white, 3)
    a.line((102, 70, 149, 70), white, 2.2)
    a.line((113, 77, 139, 77), white, 2.2)
    a.t(173, 56, brand, 35, "song", white, 5)

    if indoor:
        a.arrow(1198, 55, -22)
        a.t(1211, 55, "返回选层", 21, "cn", white, 1)
    a.poly((1349, 45, 1349, 65, 1365, 55))
    a.t(1377, 55, "自动导览", 21, "cn", white, 1)
    a.line((1492, 43, 1492, 67), (255, 255, 255, 165), 1.5)
    for xx in (-1, 1):
        for yy in (-1, 1):
            a.line(
                (
                    1531 + xx * 3,
                    55 + yy * 12,
                    1531 + xx * 12,
                    55 + yy * 12,
                    1531 + xx * 12,
                    55 + yy * 3,
                ),
                white,
                2.7,
            )
    return a.done(3)


@lru_cache(None)
def shell(w, h):
    a = Art(w + 28, h + 28)
    a.box((14, 14, w + 13, h + 13), 22, (255, 255, 255, 255))
    mask = a.done()[0]
    a = Art(w + 28, h + 28)
    a.box((14, 14, w + 13, h + 13), 22, None, (255, 255, 255, 125), 1.4)
    return mask, a.done()


def glass(img, x, y, w, h, r=0.69):
    mask, rim = shell(w, h)
    x -= 14
    y -= 14
    section = img[y : y + h + 28, x : x + w + 28]
    small = cv2.resize(section, None, fx=0.14, fy=0.14, interpolation=cv2.INTER_AREA)
    frost = cv2.resize(
        cv2.GaussianBlur(small, (0, 0), 3),
        section.shape[1::-1],
        interpolation=cv2.INTER_CUBIC,
    )
    frost = cv2.addWeighted(frost, 1 - r, np.full_like(frost, (45, 37, 14)), r, 0)
    section[:] = cv2.add(
        cv2.multiply(section, 255 - mask, scale=1 / 255),
        cv2.multiply(frost, mask, scale=1 / 255),
    )
    place(img, rim, x, y)


@lru_cache(None)
def sliderbase():
    a = Art(493, 126)
    for j, name in enumerate(["日间", "黄昏", "夜景"]):
        x = 48 + j * 195
        y = 33
        a.t(x, 97, name, 19, "cn", white, 1.3, "mm")
        if j == 2:
            pts = [
                (x + 12 * cos(i * pi / 180), y + 12 * sin(i * pi / 180))
                for i in range(24, 247)
            ]
            pts += [
                (x + 5.1 + 10.5 * cos(i * pi / 180), y - 5.1 + 10.5 * sin(i * pi / 180))
                for i in range(213, 54, -1)
            ]
            a.poly(sum(pts, ()))
        else:
            rr = 7.3 if j == 0 else 8
            if j == 0:
                a.ring(x, y, rr, None, white, 2.5)
            else:
                a.d.arc(
                    a.p((x - rr, y + 3 - rr, x + rr, y + 3 + rr)),
                    180,
                    360,
                    fill=white,
                    width=a.k * 2,
                )
                a.line((x - 15, y + 4, x + 15, y + 4), white, 2)
                a.line((x - 10, y + 10, x + 10, y + 10), white, 2)
            for i in range(8) if j == 0 else range(1, 8, 2):
                ang = pi / 4 * i if j == 0 else pi / 8 * i
                if j == 1 and i % 2 == 0:
                    continue
                a.line(
                    (
                        x + cos(ang) * 11,
                        y - sin(ang) * 11,
                        x + cos(ang) * 15,
                        y - sin(ang) * 15,
                    ),
                    white,
                    2,
                )
    a.line((48, 62, 438, 62), (255, 253, 239, 200), 3)
    for x in (48, 243, 438):
        a.ring(x, 62, 3.5, white)
    return a.done(3)


@lru_cache(None)
def sliderknob():
    a = Art(80, 80)
    for r in range(34, 8, -1):
        a.ring(40, 40, r, (255, 207, 115, round(160 * ((34 - r) / 25) ** 2)))
    a.ring(40, 40, 11, ivory, white, 2)
    a.ring(40, 40, 7, gold)
    return a.done()


def slider(img, p):
    place(img, sliderbase(), 82, 730)
    x = round(130 + p * 390)
    cv2.line(img, (130, 792), (x, 792), gold[2::-1], 2, cv2.LINE_AA)
    place(img, sliderknob(), x - 40, 752)


@lru_cache(None)
def shade(outside):
    y, x = np.mgrid[:H, :W].astype(np.float32)
    x /= W
    y /= H
    strength = 0.41 * np.exp(-((y / 0.125) ** 2)) + 0.19 * np.exp(
        -(((y - 1) / 0.14) ** 2)
    )
    strength += 0.58 * np.exp(-(((x - 0.094) / 0.275) ** 2) - ((y - 0.84) / 0.235) ** 2)
    if outside:
        strength += 0.44 * np.exp(
            -(((x - 0.11) / 0.228) ** 2) - ((y - 0.40) / 0.253) ** 2
        )
    a = np.minimum(0.78, strength)[:, :, None]
    return (a * np.array([38, 26, 9])).astype(np.uint8), cv2.cvtColor(
        (255 * (1 - a)).astype(np.uint8), cv2.COLOR_GRAY2BGR
    )


@lru_cache(None)
def mouse():
    a = Art(58, 60, 4)
    pts = (12, 10, 13, 39, 20, 32, 25, 44, 32, 41, 26, 29, 36, 29, 12, 10)
    a.poly(pts, white)
    a.line(pts, (13, 24, 34, 255), 1.8)
    return a.done(2.2)


@lru_cache(None)
def pulse(i):
    a = Art(120, 120)
    f = i / 14.0
    a.ring(
        60,
        60,
        11 + 37 * (1 - (1 - f) ** 2),
        (255, 239, 187, round(64 * (1 - f))),
        white,
        2.4,
    )
    return a.done(2)


@lru_cache(None)
def title(label, room):
    a = Art(620, 236)
    if not room:
        a.t(16, 35, "楼 层 选 择", 23, "cn", ivory, 2)
        a.line((175, 35, 241, 35), gold, 2)
        a.t(10, 116, label, min(88, 450 // len(label)), "song", white, 4)
        a.box((18, 189, 35, 217), 9, None, white, 2)
        a.line((26, 194, 26, 201), white, 2)
        a.t(54, 204, "滑动选层，点击进入", 22, "cn", white, 1)
    else:
        a.t(18, 44, f"{room:02d}", 21, "en", gold, 1.5)
        a.line((61, 44, 112, 44), gold, 2)
        a.t(129, 45, "空间导览", 19, "cn", white, 4)
        a.t(12, 112, label, min(66, 480 // len(label)), "song", white, 4)
    return a.done(4)


@lru_cache(None)
def menu(number, count, first):
    a = Art(250, 277)
    a.t(24, 60, f"{number}F", 62, "num", white)
    for j in [-1, 1]:
        y = 55 + 18 * j
        a.box((197, y - 14, 227, y + 14), 7, (255, 255, 255, 36))
        a.line((205, y - 3 * j, 212, y + 3 * j, 219, y - 3 * j), white, 2)
    a.line((23, 108, 227, 108), (246, 248, 252, 130), 1)
    a.t(23, 139, "起点", 20, "cn", ivory)
    a.t(227, 139, first, 22, "cn", white, 1, "rm")
    a.t(23, 176, "导览", 20, "cn", ivory)
    a.t(227, 176, f"{count} 个空间", 22, "cn", white, 0, "rm")
    a.box((21, 205, 229, 258), 12, ivory)
    a.t(58, 231, "进入看房", 23, "cn", ink, 1)
    a.arrow(173, 231, 23, ink)
    return a.done()


@lru_cache(None)
def onward(tab, hot):
    a = Art(248, 78)
    a.box(
        (8, 10, 239, 68),
        29,
        ivory if hot else (16, 35, 42, 192),
        (255, 249, 233, 226),
        1.3,
    )
    c = ink if hot else white
    a.ring(34, 39, 4.8, (175, 112, 28, 255) if hot else gold)
    a.t(121, 39, "前往" + tab if tab else "返回选层", 21, "cn", c, 1, "mm")
    a.arrow(196, 39, 21, c)
    return a.done(2)


def point(pic, x, y, age=-1):
    if 0 <= age < 14:
        place(pic, pulse(age), x - 60, y - 60, 1 - age / 14.0)
    place(pic, mouse(), x - 12, y - 10)
