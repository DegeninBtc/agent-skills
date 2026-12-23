"""贴图：古画卷轴、彩画枋心、织锦、匾额。尺寸全部来自 tower_spec，图形全部程序绘制。"""
import glob, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import tower_spec as S, views
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "tex"); os.makedirs(OUT, exist_ok=True); RNG = np.random.default_rng(36)
def font(name, idx, size): return ImageFont.truetype(glob.glob(f"/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{name}.ttc")[0], size, index=idx)
XING, LI, KAI = ("Xingkai", 1), ("Libian", 1), ("Kaiti", 4)
PX, X0, X1, Y0, Y1 = 220, -18.6, 15.4, -8.4, 8.6          # 每米像素；画心范围（米），塔的平面图在原点
W, H = round((X1 - X0) * PX), round((Y1 - Y0) * PX)


def fbm(w, h, base, octs, gain=.55):
    a = np.zeros((h, w), np.float32); amp = tot = 0; amp = 1.0
    for o in range(octs):
        n = base * 2 ** o; g = RNG.random((max(2, round(n * h / w)) + 2, n + 2)).astype(np.float32); a += amp * np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC)); tot += amp; amp *= gain
    a /= tot; return (a - a.min()) / (a.max() - a.min())


def zh(mm):
    """毫米折宋尺（1 尺 = 312 mm），取到寸。"""
    d = "零一二三四五六七八九"; c = round(mm / 31.2)
    return "".join(d[n] + u for n, u in ((c // 100, "丈"), (c // 10 % 10, "尺"), (c % 10, "寸")) if n)


# ---------- 画心 ----------
ink, wash = Image.new("L", (W, H), 0), Image.new("RGB", (W, H), "white"); D, Q = ImageDraw.Draw(ink), ImageDraw.Draw(wash)
def place(cx, cy, s=1.0): return lambda p: ((cx + p[0] * .001 * s - X0) * PX, (Y1 - cy - p[1] * .001 * s) * PX)
WID = dict(CUT=8, WOOD=5, STONE=6, ROOF=6, THIN=3, MECH=4, WATER=4, CENTER=0, HIDDEN=3, HATCH=2)
def draw(v, f, k=1.0, val=235):
    for l, p, c in v:
        w = round(WID.get(l, 4) * k)
        if w: q = [f(a) for a in (p + p[:1] if c else p)]; D.line(q, fill=val if l not in ("THIN", "HIDDEN", "HATCH") else 165, width=w, joint="curve")
def text(x, y, s, f, size, vertical=False, gap=1.06, val=240, anchor="mm"):
    F = font(*f, round(size * PX)); px, py = (x - X0) * PX, (Y1 - y) * PX
    if not vertical: D.text((px, py), s, font=F, fill=val, anchor=anchor); return
    for i, ch in enumerate(s): D.text((px, py + i * size * PX * gap), ch, font=F, fill=val, anchor="mm")

fe = place(-12.2, -6.1); R0 = lambda f, a, b, col: Q.rectangle([min(f(a)[0], f(b)[0]), min(f(a)[1], f(b)[1]), max(f(a)[0], f(b)[0]), max(f(a)[1], f(b)[1])], fill=col)
RED, TEAL, OCH, GREY = (206, 112, 84), (120, 158, 142), (222, 186, 120), (196, 190, 176)
R0(fe, (-S.BASE_HALF, 0), (S.BASE_HALF, S.BASE_H), GREY)
for k, (s, r) in enumerate(zip(S.STOREYS, S.ROOFS)):
    f, a, q = s["floor"], s["a"], s["r"]; top = f + s["col"]
    if k: R0(fe, (-a, f), (a, top), (232, 210, 170))
    for x in (-a, -s["b"], s["b"], a): R0(fe, (x - q, f), (x + q, top), RED)
    R0(fe, (-a, top - S.BEAM_H), (a, top), TEAL); R0(fe, (-a - 200, top + S.PLATE_H), (a + 200, top + s["dg"]), (170, 178, 140)); n = 40
    e = [fe((r["half_out"] * (2 * i / n - 1), S.roof_z(r, r["half_out"], 2 * i / n - 1) - 90)) for i in range(n + 1)]; Q.polygon(e + [fe((r["half_out"], S.roof_z(r, r["half_out"], 1)))] + [fe((r["half_in"], r["z_in"])), fe((-r["half_in"], r["z_in"]))], fill=TEAL)
Q.ellipse([*fe((-700, S.ARMILLARY["z"] + 700)), *fe((700, S.ARMILLARY["z"] - 700))], fill=OCH)
draw(views.front(False), fe)
fp = place(0, 0); R0(fp, (-S.BASE_HALF, -S.BASE_HALF), (S.BASE_HALF, S.BASE_HALF), (214, 200, 172)); pv = views.plan(0); draw(pv, fp)
for x, y in S.columns(S.STOREYS[0]): q = S.STOREYS[0]["r"]; Q.ellipse([*fp((x - q, y + q)), *fp((x + q, y - q))], fill=RED)
fw = place(7.9, .1, .92); w = S.WHEEL; Q.ellipse([*fw((-w["r"], w["z"] + w["r"])), *fw((w["r"], w["z"] - w["r"]))], fill=(226, 196, 144)); t = S.TROUGH; R0(fw, (-t["half_x"], t["z"]), (t["half_x"], t["z"] + t["h"]), (150, 180, 180)); t = S.TANK; R0(fw, (t["x"] - t["w"] / 2, t["z"]), (t["x"] + t["w"] / 2, t["z"] + t["h"]), (150, 180, 180)); draw(views.drive_front(), fw)
fg = place(7.7, -5.0, 1.0); g = views.View(); views.gears(g); draw(g, fg, .8)
# 尺寸线与题字
def dim(x0, y0, x1, y1, s, off=.32):
    a, b = ((x0 - X0) * PX, (Y1 - y0) * PX), ((x1 - X0) * PX, (Y1 - y1) * PX); D.line([a, b], fill=170, width=4)
    for p in (a, b): D.ellipse([p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9], fill=210)
    if y0 == y1: text((x0 + x1) / 2, y0 - off, s, KAI, .40)
    else: text(x0 - off, (y0 + y1) / 2 + len(s) * .21, s, KAI, .40, True)
dim(-12.2 - 3.5, -6.55, -12.2 + 3.5, -6.55, "臺基面闊 " + zh(2 * S.BASE_HALF)); dim(-17.15, -6.1, -17.15, -6.1 + S.TOTAL_H * .001, "通高 " + zh(S.TOTAL_H), -.42)
dim(-3.9, 4.45, 3.9, 4.45, "簷廣 " + zh(2 * S.ROOFS[0]["half_out"]), -.36)
text(-7.05, 5.6, "正視圖", LI, .62, True); text(4.65, 3.1, "平面圖", LI, .56, True); text(10.65, 3.9, "樞輪水法", LI, .50, True); text(10.65, -3.7, "天輪諸齒", LI, .50, True)
for i, s in enumerate(("樞輪徑" + zh(2 * w["r"]), "水斗三十六", "一晝夜百轉", "天輪一晝夜一轉")): text(7.9 if 0 else 6.0 + i * 0, -.45 - i * .52, s, KAI, .36, anchor="lm")
text(13.35, 6.2, "漏刻", XING, 2.5, True, 1.0); text(11.75, 7.2, "水力天文鐘樓之圖", LI, .56, True, 1.12); text(14.7, 7.2, "虛構建築概念圖 非現存或歷史建築", KAI, .33, True, 1.1, 190)
bx, by = 11.3, -7.6
for i in range(4): p = [((bx + i * .78 - X0) * PX, (Y1 - by) * PX), ((bx + i * .78 + .78 - X0) * PX, (Y1 - by) * PX + 26)]; D.rectangle(p, outline=220, width=4, fill=220 if i % 2 == 0 else 0)
text(bx + 1.56, by + .32, "一丈", KAI, .34)
for y in (Y1 - .32, Y0 + .32, Y1 - .42, Y0 + .42): D.line([((X0 + .32 - X0) * PX, (Y1 - y) * PX), ((X1 - .32 - X0) * PX, (Y1 - y) * PX)], fill=150, width=4)
for x in (X0 + .32, X1 - .32): D.line([((x - X0) * PX, .32 * PX), ((x - X0) * PX, H - .32 * PX)], fill=150, width=4)
print("尺寸", zh(7000), zh(12450), zh(7800), zh(3400), W, H)

big, fine = fbm(W // 4, H // 4, 3, 7), fbm(W // 2, H // 2, 60, 5, .7); up = lambda a: np.asarray(Image.fromarray(a).resize((W, H), Image.BICUBIC)); big, fine = up(big), up(fine)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); edge = np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / PX; age = np.clip(1.0 - edge / (1.2 + 1.8 * big), 0, 1) ** 1.6
t = np.clip(.18 + .9 * big, 0, 1)[..., None]; pap = np.array([.80, .64, .42]) * (1 - t) + np.array([.93, .83, .64]) * t; pap *= (.93 + .14 * fine)[..., None]; pap = pap * (1 - .55 * age[..., None]) + np.array([.40, .24, .11]) * .55 * age[..., None]
fib = np.asarray(Image.fromarray(RNG.random((H // 2, W // 24)).astype(np.float32)).resize((W, H), Image.BICUBIC)); pap *= (.975 + .05 * fib)[..., None]
for _ in range(6):                                                                 # 水渍
    cx, cy, r = RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(.8, 2.2) * PX; d = np.hypot(xx - cx, yy - cy) / r + (big - .5) * .5; pap *= (1 - .10 * np.exp(-((d - 1) / .035) ** 2) - .035 * (d < 1))[..., None]
for i in range(1, 9): x = W * i / 9 + RNG.uniform(-20, 20); pap *= (1 - .10 * np.exp(-((xx - x) / 5) ** 2) + .05 * np.exp(-((xx - x - 11) / 6) ** 2))[..., None]   # 折痕
ws = np.asarray(wash.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; ws = 1 - (1 - ws) * np.clip(.42 + .75 * fine * big * 2, 0, .95)[..., None]
ik = np.asarray(ink.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255 * np.clip(.72 + .5 * fine, 0, 1); img = pap * ws; img = img * (1 - ik[..., None]) + np.array([.085, .045, .025]) * ik[..., None]
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
def seal(cx, cy, size, chars, white):
    n = round(size * PX); s = Image.new("L", (n, n), 255 if white else 0); d = ImageDraw.Draw(s); F = font("Libian", 1, round(n * .43))
    if not white: d.rectangle([4, 4, n - 5, n - 5], outline=255, width=max(6, n // 26))
    for i, c in enumerate(chars): d.text((n * (.73 if i < 2 else .27), n * (.28 if i % 2 == 0 else .73)), c, font=F, fill=0 if white else 255, anchor="mm")
    g = np.asarray(Image.fromarray(RNG.random((n // 4, n // 4)).astype(np.float32)).resize((n, n), Image.BICUBIC)); s = Image.fromarray((np.asarray(s) * np.clip((g - .10) * 6, .15, .92)).astype(np.uint8)); im.paste(Image.new("RGB", (n, n), (168, 30, 20)), (round((cx - X0) * PX), round((Y1 - cy) * PX)), s)
seal(12.75, .35, 1.15, "水運璣衡", True); seal(-17.9, 7.9, .95, "漏刻圖記", False)
im.save(os.path.join(OUT, "scroll.png")); im.resize((1980, round(1980 * H / W))).save(os.path.join(OUT, "scroll_small.jpg"), quality=90)

# ---------- 彩画：找头旋花、枋心云纹，青绿叠晕、沥粉贴金 ----------
def spiral(d, x, y, r, col, w, turn=1.5, a0=0, sg=1):
    d.line([(x + r * (1 - u) * math.cos(a0 + sg * u * turn * 2 * math.pi), y + r * (1 - u) * math.sin(a0 + sg * u * turn * 2 * math.pi)) for u in [i / 40 for i in range(41)]], fill=col, width=w, joint="curve")
def beam(path, A_, B_):
    w, h = 4096, 512; im = Image.new("RGB", (w, h), A_[1]); d = ImageDraw.Draw(im); G = (214, 150, 48); WHT = (226, 226, 206)
    d.rectangle([0, 0, w, h], fill=B_[1])
    for sx in (0, 1):
        X = lambda x: w - x if sx else x; rec = lambda x0, x1, c, y0=0, y1=h: d.rectangle([min(X(x0), X(x1)), y0, max(X(x0), X(x1)), y1], fill=c)
        for x0, x1, c in ((0, 150, A_), (170, 330, B_), (350, 500, A_)): rec(x0, x1, c[0]); rec(x0 + 16, x1 - 16, c[1]); rec(x0 + 40, x1 - 40, c[2])
        for x in (150, 330, 500): rec(x, x + 20, G)
        for cy in (0, h // 2, h):                                             # 旋花
            cx = X(860)
            for r, c in ((250, WHT), (236, A_[2]), (205, A_[1]), (160, G), (150, B_[2]), (118, B_[1]), (66, G), (54, (170, 40, 26))): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
            for i in range(12): a = 2 * math.pi * i / 12; q = 183; d.ellipse([cx + q * math.cos(a) - 26, cy + q * math.sin(a) - 26, cx + q * math.cos(a) + 26, cy + q * math.sin(a) + 26], fill=A_[0], outline=WHT, width=5)
        for k, c in enumerate((G, WHT, A_[2], A_[1], A_[0])): o = k * 24; d.polygon([(X(1150 + o), h / 2), (X(1330 + o), 0), (X(1130), 0) if 0 else (X(1360 + o), 0), (X(w / 2), 0), (X(w / 2), h), (X(1360 + o), h), (X(1330 + o), h)], fill=c)
    d.rectangle([1500, 40, w - 1500, h - 40], outline=G, width=10)
    for i in range(5):
        x = 1660 + i * 194
        for sg in (-1, 1): spiral(d, x + sg * 46, h / 2 + sg * 40 * (-1) ** i, 92, G, 13, 1.6, 0 if sg > 0 else math.pi, sg); spiral(d, x + 97, h / 2 - sg * 120, 44, G, 9, 1.2, sg, sg)
    d.rectangle([0, 0, w, 20], fill=G); d.rectangle([0, h - 20, w, h], fill=G); d.rectangle([0, 20, w, 32], fill=WHT); d.rectangle([0, h - 32, w, h - 20], fill=WHT)
    im.resize((2048, 256), Image.LANCZOS).save(os.path.join(OUT, path))
BL, GR = ((14, 38, 92), (28, 78, 150), (96, 148, 196)), ((10, 66, 48), (28, 118, 84), (118, 178, 138)); beam("beam_a.png", BL, GR); beam("beam_b.png", GR, BL)
# ---------- 织锦、匾额 ----------
n = 1024; im = Image.new("RGB", (n, n), (26, 58, 62)); d = ImageDraw.Draw(im)
for j in range(5):
    for i in range(5):
        x, y = (i + .5 * (j % 2)) * 256, j * 256
        for a in range(4): spiral(d, x + 46 * math.cos(a * math.pi / 2), y + 46 * math.sin(a * math.pi / 2), 40, (190, 142, 62), 8, 1.3, a * math.pi / 2)
        d.ellipse([x - 100, y - 100, x + 100, y + 100], outline=(150, 108, 46), width=6)
im.save(os.path.join(OUT, "silk.png"))
im = Image.new("RGB", (1024, 640), (12, 26, 58)); d = ImageDraw.Draw(im); d.rectangle([22, 22, 1001, 617], outline=(222, 160, 58), width=14); d.rectangle([48, 48, 975, 591], outline=(222, 160, 58), width=4)
for i, c in enumerate("刻漏"): d.text((290 + i * 444, 322), c, font=font("Xingkai", 0, 430), fill=(236, 176, 70), anchor="mm")
im.save(os.path.join(OUT, "plaque.png"))
