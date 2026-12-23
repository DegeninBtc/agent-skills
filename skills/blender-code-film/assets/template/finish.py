"""后期合成：辉光、暗角、片名浮现、收尾淡出，按帧号编码。用法: film_finish.py 帧目录 输出.mp4 [crf]"""
import glob, json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
C = json.load(open("film.json")); FPS, N = C["fps"], C["frames"]; TT = N / FPS; T0 = C.get("title_at", TT - 3); PX, PY = C.get("title_pos", (.795, .235)); SZ = C.get("title_size", .215)
SRC, OUTF = sys.argv[1:3]; CRF = sys.argv[3] if len(sys.argv) > 3 else "16"
def blur(x, r):
    h, w = x.shape[:2]; s = max(1, int(r // 4)); g = r / s; n = int(g * 3) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / g) ** 2).astype(np.float32); k /= k.sum(); out = []
    for c in range(3):
        q = np.asarray(Image.fromarray(x[..., c]).resize((w // s, h // s), Image.BOX))
        for ax in (0, 1): p = np.pad(q, [(n, n) if i == ax else (0, 0) for i in (0, 1)], "edge"); q = sum(kk * (p[i:i + q.shape[0]] if ax == 0 else p[:, i:i + q.shape[1]]) for i, kk in enumerate(k))
        out.append(np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.BICUBIC)))
    return np.maximum(np.stack(out, -1), 0)
def font(px, key, mac):
    """film.json 里可用 title_font / subtitle_font 指定字体文件；否则用 macOS 行楷/隶变，再退到宋体、黑体。"""
    c = [(C[key], C.get(key + "_index", 0))] if C.get(key) else []; c += [(p, mac[1]) for p in glob.glob(f"/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{mac[0]}.ttc")]; c += [("/System/Library/Fonts/Supplemental/Songti.ttc", 0), ("/System/Library/Fonts/STHeiti Medium.ttc", 0)] + [(p, 0) for p in glob.glob("/usr/share/fonts/**/*CJK*.tt[cf]", recursive=True)]
    for p, i in c:
        if os.path.exists(p): return ImageFont.truetype(p, round(px), index=i)
    sys.exit("找不到中文字体，请在 film.json 里写 title_font")
def setup():
    global T, VIG, X, Y; w, h = Image.open(f"{SRC}/0000.png").size; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X /= w; Y /= h; VIG = (1 - .42 * np.clip((np.hypot((X - .5) * 1.05, Y - .5) - .33) / .42, 0, 1) ** 1.6)[..., None]
    m = Image.new("L", (w, h)); D = ImageDraw.Draw(m); cx = w * PX; k = h / 1080
    D.text((cx, h * PY), C["title"], font=font(h * SZ, "title_font", ("Xingkai", 0)), fill=255, anchor="mm"); D.text((cx, h * (PY + SZ * .70)), C.get("subtitle", ""), font=font(h * .036, "subtitle_font", ("Libian", 1)), fill=255, anchor="mm"); yy = h * (PY + SZ * .90); lw = w * .085
    for a, b in ((cx - lw, cx - 14 * k), (cx + 14 * k, cx + lw)): D.line([(a, yy), (b, yy)], fill=230, width=max(1, round(2 * k)))
    D.polygon([(cx, yy - 7 * k), (cx + 7 * k, yy), (cx, yy + 7 * k), (cx - 7 * k, yy)], fill=255)
    f = lambda r: np.asarray(m.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255; em = f(3 * k); gy, gx = np.gradient(em); T = (np.asarray(m, np.float32) / 255, f(h / 110), np.clip((-gx - gy) * 7 * k, -1, 1))
def one(i):
    if "T" not in globals(): setup()
    t = i / FPS; a = np.asarray(Image.open(f"{SRC}/{i:04d}.png").convert("RGB"), np.float32) / 255; h, w = a.shape[:2]; L = a ** 2.2; hi = L * np.clip((L.max(-1, keepdims=True) - .45) / .4, 0, 1); L = (L + .16 * blur(hi, w / 260) + .11 * blur(hi, w / 60) * np.array([1.05, .92, .75], np.float32)) * VIG; o = np.clip(L, 0, 1) ** (1 / 2.2)
    if C.get("title") and t > T0:                                                                 # 片名自右向左、随金光浮现
        u = (t - T0) / 1.3; M, sh, bev = T; rv = np.clip((u * 1.5 - (X - PX + .135) / .27) / .5, 0, 1); rv = rv * rv * (3 - 2 * rv); M = (M * rv)[..., None]; o = o * (1 - .62 * np.clip(sh * 1.4, 0, 1) * rv)[..., None]
        v = np.clip((Y - PY + SZ * .49) / (SZ * 1.4), 0, 1)[..., None]; g = np.array([1.0, .84, .47]) * (1 - v) + np.array([.80, .47, .13]) * v; sw = np.exp(-(((X - PX + .135) / .27 - (t - T0 - 1.0) / 1.0 - (Y - PY) * .6) / .10) ** 2)[..., None]; g = g + sw * .55 + bev[..., None] * np.array([.24, .22, .18]); sub = np.clip((Y - PY - SZ * .51) / .01, 0, 1)[..., None]; g = np.clip(g * (1 - sub) + np.array([1.0, .90, .68]) * sub, 0, 1); o = o * (1 - M) + g * M
    o = o + np.random.default_rng(i).normal(0, .0045, (h, w, 1)); f = min(1, t / .35) * min(1, max(0, (TT - 1 / FPS - t) / .5)); return (np.clip(o * f, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
if __name__ == "__main__":
    miss = [i for i in range(N) if not os.path.exists(f"{SRC}/{i:04d}.png")]
    if miss: sys.exit(f"缺 {len(miss)} 帧，例如 {miss[:8]}")
    w, h = Image.open(f"{SRC}/0000.png").size; p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", *(["-i", "build/film.wav"] if os.path.exists("build/film.wav") else []), "-c:v", "libx264", "-crf", CRF, "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-t", str(TT), OUTF], stdin=subprocess.PIPE)
    with Pool(5) as pool:
        for b in pool.imap(one, range(N), 4): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
