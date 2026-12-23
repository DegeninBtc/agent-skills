"""读取 build/events.json(构件真实落位时刻)合成音轨 → build/film.wav。先跑 film.py ... events。"""
import json
import spec as S
from synth import *
M = Mix(S.T_TOTAL); ev = json.load(open("build/events.json"))
M.bed(0, S.T_TOTAL, 80, 500, .03, .4, .8)
for t, kind, n in ev: M.hit(t, kind, n)
for t, f in ((0, 146.8), (S.T_LAMP, 293.7), (S.T_LAMP + .25, 370), (S.T_LAMP + .5, 440), (S.T_LAMP + .75, 587.3)): M.put(pluck(f), t, .2, 0, .5)
M.write("build/film.wav"); M.sync([(k, t) for t, k, _ in ev if k in ("stone", "tile")], S.FPS)
