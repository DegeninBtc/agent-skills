"""用 numpy 合成《漏刻》音轨。时间全部来自 tower_spec 和 build/events.json（构件实际落位时刻）。"""
import json, math, wave
import numpy as np
import tower_spec as S

SR = 48000; N = int(S.T_TOTAL * SR); R = np.random.default_rng(36); dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
tm = lambda d: np.arange(int(d * SR)) / SR


def put(x, t, g=1.0, pan=0.0, rev=.35):
    i = int(round(t * SR)); x = x[:max(0, N - i)] * g; s = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1)
    dry[i:i + len(x)] += s; wet[i:i + len(x)] += s * rev


def band(n, lo, hi):
    f = np.fft.rfftfreq(n, 1 / SR); X = np.fft.rfft(R.standard_normal(n)); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(X, n); return x / np.abs(x).max()


def modal(fs, ds, amps, dur, noise=.3, nd=.006):
    t = tm(dur); x = sum(a * np.exp(-t / d) * np.sin(2 * math.pi * f * t + R.uniform(0, .4)) for f, d, a in zip(fs, ds, amps)); return x + noise * band(len(t), 400, 5000) * np.exp(-t / nd)


def drip(f=900):
    t = tm(.22); ph = 2 * math.pi * np.cumsum(f * (1 + 1.1 * np.minimum(t / .05, 1))) / SR; return np.sin(ph) * np.exp(-t / .035) * np.minimum(t / .002, 1)


def pluck(f, dur=3.2, soft=.45):
    """Karplus-Strong 拨弦；分数延迟由线性插值补足。"""
    p = SR / f - .5; k = int(p); fr = p - k; n = int(dur * SR); b = band(k + 2, 60, 2500 + 2500 * (1 - soft)); out = np.zeros(n + k + 2); out[:k + 2] = b; blk = max(1, k - 1); i = k + 2; g = .9965
    while i < len(out):
        m = min(blk, len(out) - i); a = out[i - k - 1:i - k - 1 + m]; c = out[i - k:i - k + m]; e = out[i - k - 2:i - k - 2 + m]; out[i:i + m] = g * (.5 * ((1 - fr) * c + fr * a) + .5 * ((1 - fr) * a + fr * e)); i += m
    return out[k + 2:] * np.minimum(tm(dur + 1)[:n] / .001, 1)


HIT = dict(stone=lambda: modal([95, 210, 430], [.10, .05, .02], [1, .5, .3], .4, .6), wood=lambda: modal([R.uniform(240, 300), 610, 1180], [.05, .03, .012], [1, .5, .25], .25, .4), peg=lambda: modal([R.uniform(760, 980), 1750], [.022, .012], [1, .4], .12, .25, .003),
           tile=lambda: modal([R.uniform(1350, 1700), 2900, 4300], [.03, .02, .01], [.8, .5, .2], .15, .3, .003), bronze=lambda: modal([392, 1046, 1760, 2650], [.5, .3, .2, .12], [.7, .5, .3, .2], 1.4, .2))
GAIN = dict(stone=.34, wood=.22, peg=.12, tile=.10, bronze=.13)
ev = {}
for t, k, n in json.load(open("build/film_events.json")): ev[t, k] = n
for (t, k), n in ev.items(): put(HIT[k](), t, GAIN[k] * min(2.2, n ** .35), R.uniform(-.6, .6), .3)

def bed(x, a, b, g, fi=.5, fo=.5):
    t = np.arange(len(x)) / SR; put(x * np.clip(t / fi, 0, 1) * np.clip((b - a - t) / fo, 0, 1), a, g, R.uniform(-.2, .2), .15)
# 展卷：纸声随展开速度起伏，轴杆滚动，镇纸落下
x = tm(2.1); v = np.sin(math.pi * np.clip(x / 2.0, 0, 1)) ** .7; fl = np.clip(1 + .6 * band(len(x), 6, 30), 0, 2); put(band(len(x), 900, 6500) * v * fl, .28, .085, 0, .25); put(band(len(x), 70, 320) * v, .28, .16, 0, .3)
for i in range(26): put(band(int(.02 * SR), 1500, 7000) * np.exp(-tm(.02) / .004), .35 + 1.8 * R.random(), .05 * R.random(), R.uniform(-.8, .8), .2)
for i, t in enumerate((2.30, 2.52)): put(modal([130, 270, 640, 1480], [.10, .07, .12, .08], [1, .6, .3, .2], .6, .5), t, .30, [-.5, .4][i], .4)
# 金线升起：微光与上行音
x = tm(2.7); put(sum(np.sin(2 * math.pi * f_ * x * (1 + .0006 * j)) * np.clip((x - .22 * j) / .5, 0, 1) for j, f_ in enumerate((587.3, 880, 1174.7, 1760, 2349.3))) * np.sin(math.pi * x / 2.7) ** .8, 3.0, .016, 0, .9)
for i in range(60): u = R.random() ** .8; put(modal([R.choice([2349, 2637, 2960, 3520, 3951])], [.12], [1], .4, 0), 3.05 + 2.5 * u, .010 + .012 * u, R.uniform(-.9, .9), .8)
f = band(int(11.3 * SR), 500, 5200); m = 1 + .35 * band(len(f), .4, 7); bed(f[:int(3 * SR)] * m[:int(3 * SR)], 13, 16, .13, .08, .1); lap_ = band(int(10.8 * SR), 180, 1500); q_ = np.arange(len(lap_)) / SR; bed(lap_ * (.45 + .55 * np.sin(2 * math.pi * .27 * q_ + .8 * np.sin(q_ * .7)) ** 2), 16.2, 27, .050, 1.0, 1.2)
bed(band(int(8 * SR), 60, 480), 0, 8, .035, 1.5, 2); bed(band(int(11 * SR), 80, 520), 16, 27, .05, 1.0, 1.4)

# 旋律：D 宫五声。装配完成前稀疏
NOTE = {n: 293.66 * 2 ** (s / 12) for n, s in dict(d=-12, e=-10, a=-5, b=-3, D=0, E=2, F=4, A=7, B=9, H=12, J=14).items()}
for i, q in enumerate("daDEFABHJ"): put(pluck(NOTE[q] * 2), 3.1 + .27 * i, .085, -.4 + .1 * i, .7)
for t, n, g in ((.25, "d", .20), (3.0, "d", .30), (4.5, "a", .22), (6.0, "D", .28), (7.5, "E", .20), (9.0, "A", .26), (10.5, "F", .20), (11.5, "B", .20), (12.5, "H", .24), (13.0, "d", .34), (13.5, "A", .18), (13.75, "B", .16), (14.25, "F", .18), (14.75, "E", .18), (15.0, "A", .18), (15.5, "D", .2), (15.75, "E", .18),
                (16.0, "d", .32), (16.0, "A", .2), (16.5, "B", .18), (17.0, "H", .22), (17.5, "J", .2), (18.0, "H", .2), (18.5, "A", .2), (18.75, "B", .16), (19.25, "F", .2), (19.75, "E", .18), (20.25, "D", .22), (22.5, "a", .26), (23.0, "D", .22), (23.5, "F", .22), (24.0, "A", .26), (24.0, "d", .3), (24.75, "B", .2), (25.25, "A", .22), (25.75, "D", .28)):
    put(pluck(NOTE[n]), t, g, R.uniform(-.25, .25), .5)
t = tm(4.6); pad = sum(np.sin(2 * math.pi * f_ * t * (1 + d)) for f_ in (146.83, 220, 369.99) for d in (-.0012, .0012)) * np.sin(math.pi * np.clip(t / 4.6, 0, 1)) ** 1.5; put(pad, 15.7, .022, 0, .8)

for t in S.STEP_TIMES:  # 枢轮进格：起步轻响，落位重击在转动结束时刻
    put(modal([520, 1300], [.03, .015], [1, .4], .15, .3), t, .12, -.2); put(modal([88, 176, 330, 720], [.16, .10, .06, .03], [1, .7, .5, .3], .7, .7, .01), t + S.STEP_MOVE, .52, -.1, .4)
x = tm(.6); put(np.sign(np.sin(2 * math.pi * np.cumsum(38 + 26 * x) / SR)) * band(len(x), 300, 1500) * np.sin(math.pi * x / .6), S.T_DOOR, .10, .1, .4)
t = tm(5.4); f0 = 168.0; bell = sum(a * np.exp(-t / d) * np.sin(2 * math.pi * f0 * q * t) for q, d, a in ((.5, 4.5, .55), (1, 3.4, 1), (1.004, 3.2, .7), (1.19, 2.2, .5), (1.5, 1.8, .4), (2.01, 1.5, .5), (2.74, .9, .35), (3.76, .5, .25), (5.2, .25, .2))) + .5 * band(len(t), 300, 4000) * np.exp(-t / .008); put(bell, S.T_STRIKE, .27, 0, .6)
for i, q in enumerate(S.LAMP_TIMES): x = tm(.5); put(band(len(x), 250, 1600) * np.minimum(x / .02, 1) * np.exp(-x / .09), q, .10, [-.3, .3, 0][i], .5)

ir = np.stack([band(int(2.4 * SR), 120, 4200) * np.exp(-tm(2.4) / .55) for _ in range(2)], 1); ir[:int(.012 * SR)] = 0; L = 1 << math.ceil(math.log2(N + len(ir)))
rv = np.fft.irfft(np.fft.rfft(wet, L, 0) * np.fft.rfft(ir, L, 0), L, 0)[:N]; mix = dry + rv * (.55 * np.abs(wet).max() / max(1e-9, np.abs(rv).max()))
mix[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.5; mix = np.tanh(mix * 1.25 / max(.6, np.abs(mix).max())) * .92
with wave.open("build/film.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())

# 核对：在成品波形里找撞击起点，与画面时刻比较
mono = mix.mean(1); hop = 96
def onset(t):
    a = int((t - .06) * SR); seg = np.array([np.abs(np.diff(mono[a + i:a + i + hop * 2])).mean() for i in range(0, int(.12 * SR), hop)]); return a / SR + (int(np.argmax(np.diff(seg))) + 1) * hop / SR + hop / SR
for n, q in [("进格落位", q + S.STEP_MOVE) for q in S.STEP_TIMES] + [("击钟", S.T_STRIKE)]: print(f"{n} 画面 {q:.3f}s 声音 {onset(q):.3f}s 差 {(onset(q) - q) * S.FPS:+.2f} 帧")
print("峰值", round(float(np.abs(mix).max()), 3), "RMS 分段", [round(float(np.sqrt((mono[int(a * SR):int((a + 3) * SR)] ** 2).mean())), 3) for a in range(0, 27, 3)])
