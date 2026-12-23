"""numpy 音效与混音工具。所有声音现场合成，没有素材版权问题。"""
import math, wave
import numpy as np
SR = 48000; R = np.random.default_rng(36)
tm = lambda d: np.arange(int(d * SR)) / SR


def band(n, lo, hi):
    f = np.fft.rfftfreq(n, 1 / SR); X = np.fft.rfft(R.standard_normal(n)); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(X, n); return x / np.abs(x).max()


def modal(fs, ds, amps, dur, noise=.3, nd=.006):
    """敲击声：几个衰减的共振频率加一点噪声起音。"""
    t = tm(dur); return sum(a * np.exp(-t / d) * np.sin(2 * math.pi * f * t + R.uniform(0, .4)) for f, d, a in zip(fs, ds, amps)) + noise * band(len(t), 400, 5000) * np.exp(-t / nd)


def pluck(f, dur=3.2, soft=.45):
    """Karplus-Strong 拨弦。"""
    p = SR / f - .5; k = int(p); fr = p - k; n = int(dur * SR); out = np.zeros(n + k + 2); out[:k + 2] = band(k + 2, 60, 2500 + 2500 * (1 - soft)); blk = max(1, k - 1); i = k + 2
    while i < len(out): m = min(blk, len(out) - i); a, c, e = out[i - k - 1:i - k - 1 + m], out[i - k:i - k + m], out[i - k - 2:i - k - 2 + m]; out[i:i + m] = .9965 * .5 * ((1 - fr) * c + fr * a + (1 - fr) * a + fr * e); i += m
    return out[k + 2:] * np.minimum(np.arange(n) / SR / .001, 1)


def bell(f0=168.0, dur=5.4):
    t = tm(dur); return sum(a * np.exp(-t / d) * np.sin(2 * math.pi * f0 * q * t) for q, d, a in ((.5, 4.5, .55), (1, 3.4, 1), (1.004, 3.2, .7), (1.19, 2.2, .5), (1.5, 1.8, .4), (2.01, 1.5, .5), (2.74, .9, .35), (3.76, .5, .25))) + .5 * band(len(t), 300, 4000) * np.exp(-t / .008)


HIT = dict(stone=lambda: modal([95, 210, 430], [.10, .05, .02], [1, .5, .3], .4, .6), wood=lambda: modal([R.uniform(240, 300), 610, 1180], [.05, .03, .012], [1, .5, .25], .25, .4), peg=lambda: modal([R.uniform(760, 980), 1750], [.022, .012], [1, .4], .12, .25),
           tile=lambda: modal([R.uniform(1350, 1700), 2900, 4300], [.03, .02, .01], [.8, .5, .2], .15, .3, .003), bronze=lambda: modal([392, 1046, 1760, 2650], [.5, .3, .2, .12], [.7, .5, .3, .2], 1.4, .2),
           lamp=lambda: band(int(.5 * SR), 250, 1600) * np.minimum(tm(.5) / .004, 1) * np.exp(-tm(.5) / .09))
GAIN = dict(stone=.34, wood=.22, peg=.12, tile=.14, bronze=.13, lamp=.12)


class Mix:
    def __init__(self, total): self.n = int(total * SR); self.dry = np.zeros((self.n, 2)); self.wet = np.zeros((self.n, 2))
    def put(self, x, t, g=1.0, pan=0.0, rev=.35):
        i = int(round(t * SR)); x = x[:max(0, self.n - i)] * g; s = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1); self.dry[i:i + len(x)] += s; self.wet[i:i + len(x)] += s * rev
    def hit(self, t, kind, n=1): self.put(HIT[kind](), t, GAIN[kind] * min(2.2, n ** .35), R.uniform(-.5, .5), .3)
    def bed(self, a, b, lo, hi, g, fi=.5, fo=.5):
        """持续的底噪：风、水、室内空气。"""
        x = band(int((b - a) * SR), lo, hi); t = np.arange(len(x)) / SR; self.put(x * np.clip(t / fi, 0, 1) * np.clip((b - a - t) / fo, 0, 1), a, g, 0, .15)
    def write(self, path, tail=.6):
        ir = np.stack([band(int(2.4 * SR), 120, 4200) * np.exp(-tm(2.4) / .55) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0; L = 1 << math.ceil(math.log2(self.n + len(ir)))
        rv = np.fft.irfft(np.fft.rfft(self.wet, L, 0) * np.fft.rfft(ir, L, 0), L, 0)[:self.n]; m = self.dry + rv * (.55 * np.abs(self.wet).max() / max(1e-9, np.abs(rv).max())); k = int(tail * SR); m[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
        self.out = np.tanh(m * 1.25 / max(.6, np.abs(m).max())) * .92
        with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((self.out * 32767).astype("<i2").tobytes())
    def sync(self, marks, fps):
        """在成品波形里找每个撞击的起点，和画面时刻比较。marks 只放相互隔开 0.1 秒以上的明显撞击。"""
        mono = self.out.mean(1); hop = 96; worst = 0
        for name, q in marks:
            a = max(0, int((q - .06) * SR)); seg = np.array([np.abs(np.diff(mono[a + i:a + i + hop * 2])).mean() for i in range(0, int(.12 * SR), hop)]); t = a / SR + (int(np.argmax(np.diff(seg))) + 2) * hop / SR; d = (t - q) * fps; worst = max(worst, abs(d)); print(f"{name} 画面 {q:.3f}s 声音 {t:.3f}s 差 {d:+.2f} 帧")
        print(f"最大误差 {worst:.2f} 帧", "通过" if worst <= 1 else "超过 1 帧，需要修"); print("峰值", round(float(np.abs(mono).max()), 2))
