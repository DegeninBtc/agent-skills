"""示例短片：一座小亭落成、点灯。照此结构替换成自己的内容；每帧画面只由时间 t 决定，才能续渲和分段并行。"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import spec as S
from filmkit import *

OUT, FR, W, H, SMP, OPT = parse(); sc, cam = scene(W, H, SMP, S.FPS); A = Assembly()
stone = material("stone", (.42, .40, .36), .7, noise=.25, scale=5, bump=.3); red = material("lacquer", (.42, .03, .018), .28, coat=.5, noise=.12, scale=3); green = material("glaze", (.02, .17, .13), .22, coat=.6, noise=.35, scale=7); gold = material("gold", (.95, .60, .20), .3, 1.0, noise=.2, scale=12, bump=.15); wood = material("table", (.10, .045, .02), .5, noise=.5, scale=2.5, bump=.2); lamp = material("lamp", (1, .52, .18), .6, emit=1.0)
lampE = lamp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
ground = box("ground", (60, 60, .2), (0, 0, -.1), wood, 0); z0 = S.BASE[2]
base = A.add(box("base", S.BASE, (0, 0, z0 / 2), stone, .03), S.T_BASE, .3, (0, 0, 2.5), "stone")
cols = [A.add(lathe(f"col{i}", [(S.COL_R * 1.35, 0), (S.COL_R * 1.35, .08), (S.COL_R, .12), (S.COL_R, S.COL_H)], (x, y, z0 + .002), red), S.T_COL + .08 * i, .3, (0, 0, 1.8), "wood") for i, (x, y) in enumerate([(-S.COL_A, -S.COL_A), (S.COL_A, -S.COL_A), (S.COL_A, S.COL_A), (-S.COL_A, S.COL_A)])]
zb = z0 + S.COL_H + .004 + S.BEAM / 2; L = 2 * S.COL_A + .5
beams = [A.add(box(f"beam{i}", (L, .16, S.BEAM) if i < 2 else (.16, L - .75, S.BEAM), p, gold, .015), S.T_BEAM + .07 * i, .28, off, "wood") for i, (p, off) in enumerate([((0, -S.COL_A, zb), (0, -2, 0)), ((0, S.COL_A, zb), (0, 2, 0)), ((-S.COL_A, 0, zb), (-2, 0, 0)), ((S.COL_A, 0, zb), (2, 0, 0))])]
R, zr, N = S.ROOF_HALF, zb + S.BEAM / 2 + .004, 24; V = []; F_ = []                 # 四坡曲面屋顶，檐角起翘
for i in range(N + 1):
    for j in range(N + 1): x, y = (2 * i / N - 1), (2 * j / N - 1); u = 1 - max(abs(x), abs(y)); V.append((x * R, y * R, zr + S.ROOF_H * u ** 1.5 + .28 * (abs(x) * abs(y)) ** 4 + .10))
F_ = [(i * (N + 1) + j, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1, i * (N + 1) + j + 1) for i in range(N) for j in range(N)]
roof = mesh("roof", V, F_, green, True); sm_ = roof.modifiers.new("thick", "SOLIDIFY"); sm_.thickness = .07; A.add(roof, S.T_ROOF, .4, (0, 0, 2.2), "tile")
top = A.add(lathe("finial", [(.10, 0), (.13, .06), (.05, .14), (.11, .26), (.02, .42)], (0, 0, zr + S.ROOF_H + .11), gold), S.T_ROOF + .15, .4, (0, 0, 2.2), "bronze")
ball = A.add(lathe("lantern", [(.06, 0), (.17, .10), (.19, .20), (.17, .30), (.06, .40)], (0, 0, zb - .55), lamp), S.T_BEAM, .3, (0, 0, -.9))
key = area((-5, -5, 6), (0, 0, 1.2), 620, (1, .80, .58), 2.0); rim = area((4.5, 5, 4), (0, 0, 1.4), 520, (1, .55, .28), 1.5); fill = area((5, -6, 2.5), (0, 0, 1.2), 90, (.62, .74, 1), 4)
rim.data.specular_factor = .15; key.data.specular_factor = .5             # 大面积光在桌面上会留下发白的光斑
pl = bpy.data.lights.new("glow", "POINT"); pl.color = (1, .55, .22); pl.shadow_soft_size = .2; po = bpy.data.objects.new("glow", pl); po.location = (0, 0, zb - .75); sc.collection.objects.link(po)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .010, .012, 1)
PATH = Path([(0, (-5.2, -7.0, 1.7), (0, 0, .8), 38), (1.4, (-1.2, -8.2, 2.3), (0, 0, 1.5), 36), (S.T_TOTAL, (3.6, -9.6, 2.1), (1.35, 0, 1.7), 35)])


def state(t): A.state(t); on = ramp(t, S.T_LAMP, S.T_LAMP + .4); lampE.default_value = .15 + 2.6 * on; pl.energy = 160 * on


main(OUT, FR, OPT, S.FPS, S.FRAMES, cam, PATH, state, A.events([(S.T_LAMP, "lamp")]), fstop=4, ignore=[ground],
     pairs=[("屋顶 × 梁柱", [roof], beams + cols, [S.T_TOTAL]), ("灯笼 × 梁柱屋顶", [ball], beams + cols + [roof], [S.T_BEAM + .1, S.T_BEAM + .2, S.T_TOTAL])])
