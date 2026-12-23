"""和样片比画面指标。用法: measure.py 样片帧... -- 自己的帧..."""
import sys
import numpy as np
from PIL import Image
def m(p):
    a = np.asarray(Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS), float) / 255; L = a @ [.2126, .7152, .0722]; w = a[..., 0] - a[..., 2]
    return [*(np.percentile(L, [2, 50, 98]) * 100), (a.max(2) - a.min(2)).mean() * 100, np.abs(np.diff(L, axis=1)).mean() * 100, (w > .08).mean() * 100, (w < -.05).mean() * 100]
k = sys.argv.index("--"); print(" " * 10, *(f"{h:>5}" for h in ("暗部", "中间", "亮部", "彩度", "细节", "暖%", "冷%")))
for name, fs in (("样片", sys.argv[1:k]), ("自己", sys.argv[k + 1:])):
    r = [m(f) for f in fs]
    for f, x in zip(fs, r): print(f"{f.split('/')[-1][:10]:10}", *(f"{v:7.1f}" for v in x))
    print(f"{name}均值  ", *(f"{v:7.1f}" for v in np.mean(r, 0)))
