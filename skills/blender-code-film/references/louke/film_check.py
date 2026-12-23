# 由 film.py 执行：镜头净空 + 新构件静态/扫掠穿模
from mathutils.bvhtree import BVHTree
def tree(o): m = o.matrix_world; return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
sc.frame_set(560); state(23.4); bpy.context.view_layer.update(); skip = ("gwire", "spark", "ocean", "lakefar", "fog", "rid", "birds", "stream", "tw", "tkw", "scroll", "silk", "desk"); OB = [o for o in D if o.type == "MESH" and not o.name.startswith(skip) and len(o.data.polygons)]
TR = {o.name: tree(o) for o in OB}; ctr = {o.name: (o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8), max((o.matrix_world.to_3x3() @ (Vector(o.bound_box[6]) - Vector(o.bound_box[0]))).length, .01) / 2) for o in OB}; inA, inB = {o.name for o in OBA}, {o.name for o in OBB}; low = {}
for i in range(0, 648):
    t = i / F; camera(t); c = cam.location
    for nm, tr_ in TR.items():
        if (nm in inA and t >= SWAP) or (nm in inB and t < SWAP) or t < TS.get(nm, 0) - .36: continue
        if (c - ctr[nm][0]).length - ctr[nm][1] > .5: continue
        h_ = tr_.find_nearest(c, .5)
        if h_[0] is not None and h_[3] < low.get(nm, (9,))[0]: low[nm] = (round(h_[3], 2), i)
print("CHECK 镜头 0.5 m 内的构件:", sorted(((v, k) for k, v in low.items()))[:8] or "无")
new = [n_ for n_ in TR if n_ in EXTRA]; hits = {}
def test(a, b):
    h_ = TR[a].overlap(TR[b])
    if h_: hits[f"{a} × {b}"] = len(h_)
MECH = [n_ for n_ in TR if n_.startswith(("sector", "scoop", "axle", "crown", "gear", "pin", "bearing", "tank", "trough", "天", "中", "bell", "door", "dp", "fig_", "mallet", "arm_", "screen"))]
for a in new:
    for b in MECH: test(a, b)
print("CHECK 新构件 × 机件/门/木人/槅扇:", hits or "无"); hits.clear()
for a in [n_ for n_ in TR if n_.startswith(("pine", "needles", "rk", "boat", "awning"))]:
    for b in list(TS) + ([n_ for n_ in TR if n_.startswith("rk")] if a.startswith(("boat", "awning")) else []):
        if b in TR and a != b: test(a, b)
print("CHECK 松石舟 × 楼体:", hits or "无"); hits.clear()
fx = [n_ for n_ in TR if n_.startswith(("bellframe", "col1", "screen1", "rail1", "queti1", "trough", "bearing", "col0", "queti0", "gualuo", "tank"))]
for k in range(0, 12):                                                          # 门、木槌、枢轮扫掠
    t = 20.5 + k * .12; state(t); S_ang = k * 30 / 12; D["AX_wheel"].rotation_euler[1] = -math.radians(S_ang); bpy.context.view_layer.update()
    for o in [D[n_] for n_ in TR if n_.startswith(("door", "fig_", "mallet", "sector", "scoop"))]:
        TR[o.name] = tree(o)
        for b in fx: test(o.name, b)
    for a in ("door-1", "door1"):
        for b in ("fig_body", "fig_arm", "mallet", "bell"): test(a, b)
print("CHECK 运动扫掠:", hits or "无"); state(21.5); bpy.context.view_layer.update(); print("CHECK 击钟时木槌到钟面 mm:", round(min(TR_[3] for TR_ in [tree(D["bell"]).find_nearest(D["mallet"].matrix_world @ v.co) for v in D["mallet"].data.vertices]) * 1000, 1), flush=True)
