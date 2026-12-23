"""查闪烁和跳变。用法: flick.py 帧目录 [名称:起-止 ...]，例如 flick.py out/final 片尾:585-645"""
import glob, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
D = sys.argv[1]; FS = sorted(glob.glob(f"{D}/[0-9]*.png"))
def ld(p): return np.asarray(Image.open(p).convert("L").resize((240, 135), Image.BOX), np.float32)
if __name__ == "__main__":
    ids = [int(p.split("/")[-1][:4]) for p in FS]; miss = sorted(set(range(ids[-1] + 1)) - set(ids)); print("帧数", len(FS), "缺帧", miss[:10] or "无")
    with Pool(4) as p: a = np.stack(p.map(ld, FS, 16))
    n = len(a); d = np.r_[0, np.abs(np.diff(a, axis=0)).mean((1, 2))]; m = np.array([np.median(d[max(0, i - 5):i + 6]) for i in range(n)])
    print("跳变(计划内的切镜除外都要看):", [(ids[i], round(float(d[i]), 1)) for i in range(n) if d[i] > 2.5 * m[i] + 1] or "无")
    b = a.mean((1, 2)); j = np.r_[0, np.abs(b[1:-1] - (b[2:] + b[:-2]) / 2), 0]; print("整帧亮度抖动最大:", [(ids[i], round(float(j[i]), 2)) for i in np.argsort(-j)[:6]], "超过约 3 就打开那几帧看")
    f = np.r_[0, np.clip(np.abs(a[1:-1] - (a[2:] + a[:-2]) / 2) - np.abs(a[2:] - a[:-2]) / 2, 0, None).mean((1, 2)), 0]
    for q in sys.argv[2:]: k, r = q.split(":"); x, y = map(int, r.split("-")); print(f"{k} 单帧闪烁 均值 {f[x:y].mean():.2f} 最大 {f[x:y].max():.2f}（0-255；镜头静止段应低于约 0.3）")
