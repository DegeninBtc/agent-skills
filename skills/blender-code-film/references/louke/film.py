"""《漏刻》全片：一镜到底。每帧状态只由时间 t 算出，可断点续渲、可多进程分段。
blender -b --factory-startup -P film.py -- 输出目录 帧范围 宽 高 采样 [check]"""
import math, os, sys, time, json
OUT, FR, WD, HT, SMP, *opt = sys.argv[sys.argv.index("--") + 1:]; WD, HT, SMP = int(WD), int(HT), int(SMP); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.abspath(OUT)
sys.argv = ["x", "--", "film", "none", str(WD), str(HT), str(SMP)]; __file__ = os.path.join(HERE, "art.py"); asrc = open(__file__).read(); cut_ = asrc.index('wd = bpy.data.worlds.new("w2")')
exec(compile(asrc[:cut_], __file__, "exec"))
lsrc = asrc[asrc.index("    def lev(o):"):asrc.index("    def offs(o")]; exec("\n".join(l[4:] for l in lsrc.split("\n")))
sm = S.smooth; ramp_ = lambda t, a, b: sm((t - a) / (b - a)); lerp = lambda a, b, u: a + (b - a) * u
bpy.context.scene.render.engine = "BLENDER_EEVEE"

# ================= 装配表：自下而上逐层 =================
WIN = {  # (层, 种类) -> 起, 止, 声音；层内按原装配次序排开
    "base": (5.35, 5.95, "stone"), "mrail": (5.75, 6.15, "stone"),
    "col0": (5.95, 6.55, "wood"), "beam0": (6.40, 6.95, "wood"), "plate0": (6.75, 7.05, "wood"), "dg0": (6.85, 7.45, "peg"), "mach": (6.95, 8.00, "bronze"), "trim0": (7.5, 7.85, "peg"), "deck0": (7.85, 8.15, "wood"), "tile0": (8.0, 8.75, "tile"), "ridge0": (8.6, 8.95, "tile"), "eave0": (8.45, 8.85, "peg"), "lantern0": (8.8, 9.1, "peg"),
    "floor1": (8.85, 9.15, "wood"), "col1": (9.05, 9.5, "wood"), "beam1": (9.35, 9.8, "wood"), "plate1": (9.65, 9.85, "wood"), "dg1": (9.7, 10.15, "peg"), "door1": (9.8, 10.2, "bronze"), "screen1": (9.75, 10.2, "wood"), "trim1": (10.0, 10.25, "peg"), "rail1": (10.1, 10.35, "wood"), "deck1": (10.25, 10.5, "wood"), "tile1": (10.35, 10.95, "tile"), "ridge1": (10.85, 11.1, "tile"), "eave1": (10.75, 11.05, "peg"), "plaque1": (10.9, 11.2, "wood"), "lantern1": (11.0, 11.2, "peg"),
    "floor2": (10.95, 11.2, "wood"), "col2": (11.1, 11.4, "wood"), "gear2": (11.25, 11.65, "bronze"), "beam2": (11.3, 11.6, "wood"), "plate2": (11.5, 11.7, "wood"), "dg2": (11.55, 11.9, "peg"), "screen2": (11.6, 11.9, "wood"), "trim2": (11.75, 11.95, "peg"), "rail2": (11.8, 12.0, "wood"), "deck2": (11.9, 12.1, "wood"), "tile2": (12.0, 12.45, "tile"), "ridge2": (12.35, 12.55, "tile"), "eave2": (12.3, 12.5, "peg"), "lantern2": (12.45, 12.6, "peg"), "arm": (12.4, 13.0, "bronze")}
def key(o):
    l, kd, sd = lev(o); k = int(l)
    if o.name in ("mrail", "mcap", "sumeru"): return "mrail"
    if o.name.startswith(("base", "step")): return "base"
    if kd in ("mach", "arm"): return kd
    if kd == "gear": return "gear2"
    return f"{kd}{k}"
DESK, groups, PIECE = [], {}, []
for o in D:
    if o.type != "MESH" or o.name == "stream" or not (o.parent is None or o.parent.name.startswith("AX_")): continue
    groups.setdefault(key(o), []).append(o)
events_ = {}
for g, L in groups.items():
    a, b, snd = WIN[g]; L.sort(key=lambda o: (OFF[o.name][2] if o.name in OFF else .5, o.name)); dur = min(.36, (b - a) * .8)
    if g.startswith("tile"): L.sort(key=lambda o: (int(o.name[6]), int(o.name[5])))
    for i, o in enumerate(L):
        t1 = a + dur + (b - a - dur) * (i / max(1, len(L) - 1)); kd = g.rstrip("012"); off = OFF[o.name][0] if o.name in OFF else {"rail": (0, 0, .7), "eave": (0, 0, .9), "plaque": (0, -1.4, .2), "mrail": (0, 0, .8), "trim": (0, 0, -.5)}.get(kd, (0, 0, .7))
        if kd == "beam": off = tuple(v * .8 for v in off)
        kids = [c for c in o.children_recursive if c.type == "MESH"]; PIECE.append((o, kids, t1 - dur, t1, Vector(off), o.location.copy())); q = round(t1 * 24) / 24; events_[q, snd] = events_.get((q, snd), 0) + 1
if FR == "events" or "check" in opt: json.dump([(t, k, n_) for (t, k), n_ in sorted(events_.items())], open(os.path.join(HERE, "build", "film_events.json"), "w"))
TOWER = [m_ for o, kids, *_ in PIECE for m_ in [o] + kids]; TS = {m_.name: p[3] for p in PIECE for m_ in [p[0]] + p[1]}
for m_ in {sl.material for o in TOWER for sl in o.material_slots if sl.material}:                       # 刚落位的构件带金色余温
    t_ = m_.node_tree; p = next((q for q in t_.nodes if q.type == "BSDF_PRINCIPLED"), None)
    if p: i_ = t_.nodes.new("ShaderNodeObjectInfo"); t_.links.new(i_.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.0
    if p and next((l for l in p.inputs["Alpha"].links), None) is None and next(k for k, v in M.items() if v == m_) in ("red2", "glaze", "glazeY", "stoneW", "marble", "wood"): t_.links.new(i_.outputs["Alpha"], p.inputs["Alpha"])

# ================= 金线：真实模型棱线，逐帧等宽 =================
def wire_data():
    cache, A_, B_, G_, T_ = {}, [], [], [], []
    def add(a, b, g, t): A_.append(a); B_.append(b); G_.append(np.full(len(a), g)); T_.append(np.full(len(a), t))
    for k in range(3):
        r_ = S.ROOFS[k]; hi, ho = r_["half_in"], r_["half_out"]; hs_ = [hi + (ho - hi) * i / 10 for i in range(11)]; tt = WIN[f"tile{k}"]; te = WIN[f"eave{k}"][1]
        for sd in range(4):
            Ls = [([rp(r_, sd, ho * (i / 20 - 1), ho, dz) for i in range(41)], g0, te) for dz, g0 in ((-52, 1), (-112, .5))] + [([rp(r_, sd, -h, h, dz) for h in hs_], g0, WIN[f"ridge{k}"][1]) for dz, g0 in ((110, 1), (-40, .5))] + [([rp(r_, sd, hi * (i / 5 - 1), hi, 60) for i in range(11)], .9, WIN[f"ridge{k}"][1])]
            for i in range(-int(ho // S.TILE_PITCH), int(ho // S.TILE_PITCH) + 1):
                x = i * S.TILE_PITCH; h0 = max(hi, abs(x) + 25)
                if ho - h0 > 60: Ls.append(([rp(r_, sd, x, h0 + (ho - h0) * j / 6, 10) for j in range(7)], .42, tt[1])); c_ = rp(r_, sd, x, ho + 30, -38); m_ = RZ(sd); Ls.append(([c_ + m_ @ Vector((66 * math.cos(u * math.pi / 4), 0, 66 * math.sin(u * math.pi / 4))) for u in range(9)], .7, tt[0] + .3))
            for h in hs_[2:-1:2]: Ls.append(([rp(r_, sd, h * (i / 12 - 1), h, 10) for i in range(25)], .20, tt[1]))
            y_ = (RZ(sd) @ Vector((-1, -1, 0))).normalized(); Ls.append(([rp(r_, sd, -ho, ho, 40) + y_ * a_ + Vector((0, 0, z_)) for a_, z_ in ((-60, 40), (90, 90), (200, 170), (265, 270), (270, 350), (225, 430))], 1, te))
            for pts, g0, t0 in Ls: q_ = np.array(pts, float) * K; add(q_[:-1], q_[1:], g0, t0)
    for o in TOWER:
        nm = o.name
        if nm.startswith(("tile", "drip", "gilt", "deck", "fascia", "railcap", "mcap", "ridge", "paper", "dp", "foot", "lantern", "lb", "tw", "tkw", "scoop", "fig_", "mallet")): continue
        fine_ = nm.startswith(("dg", "screen", "door", "rail", "gear", "floor", "queti", "gualuo", "mrail", "sumeru", "crown", "pin")); big_ = nm.startswith(("screen", "door", "rail", "terrace", "queti", "mrail", "sumeru")); me = o.data
        if me.name not in cache:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.075 if big_ else .034 if not nm.startswith(("arm", "gear", "pin", "crown")) else .008)
            cache[me.name] = np.array([(e.verts[0].co[:], e.verts[1].co[:]) for e in bm.edges if e.calc_length() > (.09 if nm.startswith("dg") else .03) and (len(e.link_faces) != 2 or e.calc_face_angle(0) > math.radians(40 if nm == "arm_base" else 32))], float).reshape(-1, 2, 3); bm.free()
        E_ = cache[me.name]
        if len(E_): m = np.array(o.matrix_world); W_ = E_ @ m[:3, :3].T + m[:3, 3]; add(W_[:, 0], W_[:, 1], .32 if fine_ else .95, TS[nm])
    return map(np.concatenate, (A_, B_, G_, T_))
bpy.context.view_layer.update(); wa, wb, wg, wt = wire_data(); wn = len(wa); print("WIRE", wn, flush=True)
def wire_mesh():
    base = (np.arange(wn) * 6)[:, None, None]; F_ = (np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])[None] + base).reshape(-1); me = bpy.data.meshes.new("gwire"); me.vertices.add(wn * 6); me.loops.add(len(F_)); me.loops.foreach_set("vertex_index", F_.astype(np.int32)); me.polygons.add(wn * 3); me.polygons.foreach_set("loop_start", np.arange(wn * 3, dtype=np.int32) * 4); me.update(calc_edges=True); me.attributes.new("b", "FLOAT", "POINT")
    n = mat("gwire"); M["gwire"] = n.end(n("Emission", Color=(1.0, .40, .085), Strength=n.math("MULTIPLY", attr(n, "b")["Fac"], 1.55)).outputs[0]); me.materials.append(M["gwire"]); o = obj("gwire", me); o.visible_shadow = False; return o
WIRE = wire_mesh(); wrnd = np.random.default_rng(3).random(wn)
def wire_update(t):
    front = .035 + 12.75 * ramp_(t, 3.05, 5.55); live = (t < wt) & (t > 2.75); WIRE.hide_render = not live.any()
    if WIRE.hide_render: return
    a, b = wa.copy(), wb.copy(); hid = np.minimum(a[:, 2], b[:, 2]); a[:, 2] = np.minimum(a[:, 2], front); b[:, 2] = np.minimum(b[:, 2], front); d = b - a; L = np.linalg.norm(d, axis=1); live &= L > .004; d /= np.maximum(L, 1e-6)[:, None]
    u = np.cross(d, np.where(np.abs(d[:, 2:]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]])); u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; w = np.cross(d, u); cp = np.array(cam.location); foc = cd.lens / 36 * WD; px = max(.62, WD / 1920)
    glow = np.exp(-((np.maximum(a[:, 2], b[:, 2]) - front) / .35) ** 2) * (1 - ramp_(t, 5.3, 5.8)); fl = hid > front; br = wg * (.80 + .35 * wrnd) * lerp(.55, 1, ramp_(t, 2.75, 3.15)) * np.where(fl, .75, 1 + .8 * glow); br *= 1 + .9 * np.exp(-((wt - t) / .16) ** 2); wd_ = ((.55 + .45 * wg) * np.where(live, 1, 0) * ramp_(t, 2.72, 3.1))[:, None]; V = np.empty((wn, 6, 3), np.float32)
    for i in range(3):
        o_ = u * math.cos(2.0944 * i) + w * math.sin(2.0944 * i)
        for j, p in enumerate((a, b)): V[:, 3 * j + i] = p + o_ * (np.linalg.norm(p - cp, axis=1)[:, None] * px / foc / 1.7 * wd_)
    V[~live] = (0, 0, -40); me = WIRE.data; me.vertices.foreach_set("co", V.ravel()); me.attributes["b"].data.foreach_set("value", np.repeat(br, 6).astype(np.float32)); me.update()

# ================= 两个环境 =================
seen = set(o.name for o in D); wA = bpy.data.worlds.new("wA"); WN = N(world=wA); LA = []                      # A：案头
e = WN("TexCoord").outputs["Generated"]; z = WN("SeparateXYZ", i0=e).outputs[2]; lp = WN("LightPath").outputs[0]; envA = WN("Value").outputs[0]; envA.default_value = .55
env = WN.mix(WN("MapRange", Value=z, From_Min=-.1, From_Max=.9).outputs[0], (.05, .022, .010), (.34, .20, .11)); WN("OutputWorld", Surface=WN("Background", Color=WN.mix(lp, env, (.0015, .001, .0008)), Strength=envA).outputs[0])
p0 = asrc.index("    ink_ = lacquer("); p1 = asrc.index("    area((-19, 13, 21)"); desk_set(); exec("\n".join(l[4:] for l in asrc[p0:p1].split("\n")))
def la(loc, tgt, e, col, size, grp): o = area(loc, tgt, e, col, size); LA.append((o, e, grp)); return o
la((-19, 13, 21), (-3, 0, 0), 13500, (1, .78, .52), 3.5, 0); la((17, 10, 13), (6, 1, 0), 4200, (1, .66, .38), 2.5, 0); la((0, -24, 9), (0, 0, 0), 900, (1, .62, .36), 8, 0)
for q_ in (((-9, -13, 11), (0, 0, 4), 3000, (1, .75, .48), 2.2), ((12, 5, 9), (0, 0, 4), 2100, (1, .52, .23), 1.6), ((7, -15, 6), (0, 0, 3), 520, (1, .80, .60), 5), ((-10, 9, 10), (0, 0, 5), 900, (.75, .72, 1.0), 2.0), ((2.6, -9.5, 1.6), (0, 0, 3.1), 420, (1, .74, .48), 2.0), ((-3, 3, 19), (1, -1, 0), 1900, (1, .72, .45), 3.0)): la(*q_, 1)
for o, _, grp in LA:
    if grp == 0: o.data.specular_factor = .12
for q_ in (((-1.5, -2.2, 4.0), (-1.2, 0, 2.9), 75, (1, .84, .64), .7), ((1.7, -2.3, 3.6), (.2, .2, 2.7), 90, (1, .70, .42), .8), ((-2.0, 2.2, 3.4), (-.6, 0, 2.9), 110, (1, .55, .26), .9)): la(*q_, 2)
la((-2.6, -1.9, 2.0), (-1.7, -.2, 2.2), 70, (.86, .93, 1), .5, 2)
for nm, loc, e_ in (("in", (.4, -1.5, 3.3), 210), ("in2", (-.8, 1.7, 2.6), 120)): LA.append((light(nm, "POINT", loc, (1, .62, .32), [(0, e_)], .3), e_, 1))
R = random.Random(7); q = Acc()                                                                                  # 金屑
for _ in range(420): a_, r_, z_ = R.uniform(0, 6.283), R.gauss(4.6, .9), R.uniform(1.5, 12.5); s_ = R.uniform(5, 13); q.lathe([(.5, -s_), (s_, 0), (.5, s_)], 4, (r_ * 1000 * math.cos(a_), r_ * 1000 * math.sin(a_), z_ * 1000))
n = mat("sparkm"); spk = n("Value").outputs[0]; M["sparkm"] = n.end(n("Emission", Color=(1.0, .42, .10), Strength=spk).outputs[0]); SPARK = obj("spark", q.mesh("spark", "sparkm")); SPARK.visible_shadow = False
OBA = [o for o in D if o.name not in seen and o.type == "MESH"]; seen = set(o.name for o in D)
wB = bpy.data.worlds.new("wB"); WN = N(world=wB); exec(compile(open(os.path.join(HERE, "art_lake.py")).read(), "art_lake.py", "exec")); OBB = [o for o in D if o.name not in seen and o.type == "MESH"]; OBB_L = {"S1", "S2", "S3"}
OBB.append(D["ocean"]) if D["ocean"] not in OBB else None
for o in D:
    if o.type == "LIGHT": o.data.animation_data_clear()
    if o.type == "MESH": o.color = (0, 0, 0, 1)
for q_ in (cam, cd): q_.animation_data_clear()
GLOW = [(o, (60 if o.name == "glow0" else 150) if o.name.startswith("glow") else 34, int(o.name.lstrip("glowan")[0])) for o in D if o.type == "LIGHT" and o.name.startswith(("glow", "lan"))] + [(D["bl"], 45, 1)]; D["bl"].parent = BOAT; D["bl"].matrix_parent_inverse = BOAT.matrix_world.inverted()
# 卷轴展开
SX0, SX1 = -18.6, 15.4; XC = (SX0 + SX1) / 2; SHEETS = [(o, np.array([v.co[:] for v in o.data.vertices], np.float32)) for o in D if o.name.startswith(("scroll", "silkS", "silkT"))]
ROLLS = [[o for o in D if o.type == "MESH" and (o.name == f"roll{i}" or (o.name.startswith(("knob", "kring")) and (np.mean([v.co.x for v in o.data.vertices]) > XC) == bool(i)))] for i in (0, 1)]; ROLL0 = (SX0 - 2.45, SX1 + 2.45); WEI = [D["weight0"], D["weight1"]]; WEI0 = [o.location.copy() for o in WEI]
def unroll(t):
    u = sm(sm((t - .30) / 1.95) * .45 + .55 * min(1, max(0, (t - .30) / 1.95))); lo = lerp(XC - .75, ROLL0[0], u); hi = lerp(XC + .75, ROLL0[1], u); thick = 1 + .55 * (1 - u)
    for o, V in SHEETS:
        P = V.copy(); P[:, 0] = np.clip(P[:, 0], lo, hi)
        if o.get("u") != round(u, 5): o.data.vertices.foreach_set("co", P.ravel()); o.data.update(); o["u"] = round(u, 5)
    for i, x in enumerate((lo, hi)):
        an = (x - ROLL0[i]) / .53
        for o in ROLLS[i]:
            s_ = thick if o.name.startswith("roll") else 1.0; mz = .48 * (1 + (thick - 1) * .9); o.matrix_world = Matrix.Translation((x, 0, mz)) @ Matrix.Rotation(an, 4, "Y") @ Matrix.Diagonal((s_, 1, s_, 1)) @ Matrix.Translation((-ROLL0[i], 0, -.48))
    for i, o in enumerate(WEI): t0 = 2.30 + .22 * i; k_ = 1 - min(1, max(0, (t - t0 + .3) / .3)) ** 2; o.location = WEI0[i] + Vector((0, 0, 3.2 * k_)); vis_ = t > t0 - .3; [setattr(q, "hide_render", not vis_) for q in [o] + list(o.children_recursive)]

# ================= 摄影机 =================
CAM = [(0, (-1.6, -5.0, 19.0), (-1.6, -.2, 0), 28), (.9, (-1.6, -6.4, 23.5), (-1.6, -.3, 0), 28), (2.35, (-1.6, -9.2, 31.5), (-1.6, -.55, 0), 27.5), (2.95, (-1.5, -9.7, 31.3), (-1.5, -.5, 0), 27.5), (4.1, (-3.8, -18.5, 21.5), (-.5, -.4, 1.8), 28), (5.2, (-8.2, -18.2, 9.4), (0, 0, 4.6), 28.5), (6.2, (-8.6, -12.6, 4.6), (0, -.2, 2.4), 29), (7.3, (-2.6, -12.6, 3.8), (0, 0, 3.1), 30), (8.3, (5.6, -14.6, 5.2), (0, 0, 4.3), 29), (9.4, (9.9, -18.0, 6.8), (.1, 0, 5.9), 28.6), (10.7, (11.6, -15.0, 9.4), (0, 0, 7.4), 29), (11.8, (9.6, -12.4, 11.6), (0, 0, 9.2), 30), (12.85, (4.2, -9.8, 12.6), (0, 0, 10.9), 31),
       (13.5, (1.3, -10.6, 8.2), (0, -.6, 5.2), 28), (14.2, (.05, -5.4, 2.85), (-.2, 0, 2.85), 25), (14.75, (-.12, -2.75, 2.48), (-.85, 0, 2.88), 23), (15.4, (-.30, -2.25, 2.46), (-1.05, 0, 2.92), 22.5), (16.05, (-.05, -5.2, 2.75), (-.1, 0, 3.4), 25), (16.6, (1.8, -13.5, 5.6), (0, 0, 6.4), 28), (17.35, (5.8, -13.6, 9.6), (0, 0, 9.3), 29), (18.3, (5.9, -7.0, 11.35), (0, 0, 11.55), 31), (19.2, (4.7, -5.0, 10.95), (0, 0, 11.7), 32),
       (20.3, (2.5, -7.9, 7.9), (0, -1.3, 6.6), 35), (21.2, (1.05, -7.0, 6.45), (-.05, -1.5, 5.95), 38), (21.75, (1.1, -7.2, 6.4), (0, -1.5, 5.95), 37.5), (22.8, (4.8, -16.2, 4.7), (1.1, 0, 5.6), 31), (24.0, (7.8, -24.2, 2.5), (2.15, 0, 5.25), 29), (27.1, (8.5, -25.6, 2.6), (2.4, 0, 5.3), 29)]
cd.clip_end = 3000; BF = area((1.5, -5.0, 6.6), (-.2, -1.7, 5.8), 100, (1, .72, .46), .9); BF.data.animation_data_clear()
def camera(t):
    p, q_, l = spline(CAM, t); cam.location = p; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (q_ - p).to_track_quat("-Z", "Y"); cd.lens = l; f_ = 2.0 if t < 13 else lerp(2.0, 4.5, ramp_(t, 13, 14)); cd.dof.use_dof = t < 16.1 and t > 2.6 or 17.9 < t < 21.9; cd.dof.aperture_fstop = f_ if t < 16.1 else 5.6; cd.dof.focus_distance = max(1.2, (q_ - p).length)
def setv(k, v):
    for s_ in DRV[k]: s_.default_value = v
for o, sx in doors: DOORP = next(p for p in PIECE if p[0] == o); DOORP[5].x -= sx * .035; o.scale.x = .952
M["robe"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.09, .20, .30, 1)
n = mat("flow"); p = n("NewGeometry").outputs["Position"]; fz = n("Value").outputs[0]; ns = n.noise(n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("CombineXYZ", i0=0.0, i1=0.0, i2=fz).outputs[0]).outputs[0], 16.0, 3.0); M["flow"] = n.end(n("BsdfPrincipled", Base_Color=n.ramp(ns, [(.35, (.42, .62, .70)), (.62, (.95, .97, 1.0))]), Roughness=.08, Emission_Color=(.70, .86, .95), Emission_Strength=.22, Normal=n("Bump", Strength=.6, Distance=.02, Height=ns).outputs[0]).outputs[0])
D.remove(D["stream"]); tk = S.TANK; x0_, z0_ = tk["x"] + tk["w"] / 2 + 130, tk["z"] + 108; q = Acc(); seg_ = 12; V = []
for i in range(15): u = i / 14; w_ = 50 * (1 - .35 * u); V += [(x0_ + 100 * u, w_ * math.cos(2 * math.pi * k / seg_), z0_ - 350 * u * u + .42 * w_ * math.sin(2 * math.pi * k / seg_)) for k in range(seg_)]
q.add(V, [(i * seg_ + k, i * seg_ + (k + 1) % seg_, (i + 1) * seg_ + (k + 1) % seg_, (i + 1) * seg_ + k) for i in range(14) for k in range(seg_)]); 
for y_, x1_, w0, sd_ in ((-292, 88, 26, 1), (-305, 30, 15, 2), (-286, 138, 13, 3), (-318, 64, 10, 4)):                       # 溢水：越过出水口前沿，沿轮外落入退水槽
    V = []; NZ = 26
    for i in range(NZ + 1): u = i / NZ; w_ = w0 * (1.25 - .75 * u ** .5) * (1 + .35 * noise.noise(Vector((u * 9, sd_, 0)))); cx_ = x0_ + x1_ * min(1, u * 5) ** .6 + 14 * noise.noise(Vector((u * 4, 7, sd_))); cy_ = y_ * min(1, .25 + u * 9); V += [(cx_ + w_ * 1.5 * math.cos(2 * math.pi * k / seg_), cy_ + w_ * math.sin(2 * math.pi * k / seg_), z0_ - 8 - (z0_ - 1080) * u) for k in range(seg_)]
    q.add(V, [(i * seg_ + k, i * seg_ + (k + 1) % seg_, (i + 1) * seg_ + (k + 1) % seg_, (i + 1) * seg_ + k) for i in range(NZ) for k in range(seg_)])
STREAM = obj("stream", q.mesh("stream", "flow", True))
TIP = Vector((x0_ + 100, 0, z0_ - 350)) * K; rd_ = np.random.default_rng(5); DN = 190; low_ = np.arange(DN) % 2 == 1; dv = np.c_[rd_.normal(0, .16, DN), rd_.normal(-.10, .12, DN), np.where(low_, rd_.uniform(.7, 1.7, DN), rd_.uniform(0, .5, DN))]; dp_ = rd_.random(DN); ds_ = rd_.uniform(.0045, .012, DN); SRC_ = np.where(low_[:, None], [[(x0_ + 80) * K, -.292, 1.16]], [[(x0_ + 60) * K, -.292, z0_ * K - .05]]); LIFE = np.where(low_, .30, .60); q = Acc()
for i in range(DN): q.lathe([(.01, -1000), (800, -550), (1000, 0), (800, 550), (.01, 1000)], 8)
DROPS = obj("drops", q.mesh("drops", "flow", True)); DR0 = np.array([v.co[:] for v in DROPS.data.vertices]).reshape(DN, -1, 3)
SHAFT = (("AX_wheel", 1, -1, "wheel"), ("AX_V1", 2, 1, "V1"), ("AX_V2", 2, 1, "V2"), ("AX_V3", 2, 1, "V3"), ("AX_spin", 2, 1, "V3")); SWAP = 16.1

def state(t):
    camera(t); A_env = t < SWAP; sc.world = wA if A_env else wB
    for o in OBA: o.hide_render = not A_env
    for o in OBB: o.hide_render = A_env
    unroll(t) if t < 3.2 else (unroll(3.2) if A_env else None); wire_update(t)
    for o, kids, t0, t1, off, end in PIECE:
        v = t >= t0; u = min(1, max(0, (t - t0) / (t1 - t0))); o.location = end + off * (1 - u) ** 1.7
        h_ = 0.0 if not v else .20 * (1 - u) + .12 * math.exp(-max(0, t - t1) / .13) if t < t1 + .8 else 0.0
        for q in [o] + kids: q.hide_render = not v; q.color = (h_, h_ * .42, h_ * .10, min(1, .12 + u / .4))
    dA = (1 - ramp_(t, 15.6, 16.08)); w1 = ramp_(t, 3.1, 5.0); w2 = ramp_(t, 13.2, 13.9); envA.default_value = .55 * dA + .004
    for o, e_, grp in LA: o.data.energy = (e_ * dA * (lerp(1, .0, w1), w1 * lerp(1, .55, w2), w2)[grp]) if A_env else 0; o.hide_render = not A_env
    spk.default_value = 6.0 * ramp_(t, 4.6, 5.6) * (1 - ramp_(t, 12.6, 13.2)); SPARK.hide_render = not (4.6 < t < 13.2); SPARK.location.z = .16 * (t - 9); SPARK.rotation_euler[2] = .05 * (t - 9)
    g = S.shaft_angles(t)
    for nm, ax, sg, k in SHAFT: D[nm].rotation_euler[ax] = sg * math.radians(g[k])
    STREAM.hide_render = DROPS.hide_render = not 13.1 < t < SWAP; fz.default_value = 1.6 * t
    if not DROPS.hide_render: a_ = (t / LIFE + dp_) % 1.0 * LIFE; ps = SRC_ + dv * a_[:, None] - np.c_[0 * a_, 0 * a_, 4.9 * a_ ** 2]; DROPS.data.vertices.foreach_set("co", (DR0 * (ds_ * np.minimum(1, (LIFE - a_) / .06))[:, None, None] + ps[:, None]).astype(np.float32).ravel()); DROPS.data.update()
    d = S.smooth((t - S.T_DOOR) / .65); sw = t - S.T_STRIKE
    for o, sx in doors: o.rotation_euler[2] = -sx * math.radians(92) * d
    fig.location = (-.625, lerp(-1.0, -1.40, ramp_(t, 20.95, 21.4)), fig.location.z); back = S.smooth((sw + .55) / .35) * (1 - (min(1, max(0, (sw + .2) / .2)) ** 2)); rest = .35 * S.smooth(sw / .5); arm.rotation_euler[1] = -math.radians(62 * back + 20 * rest); bell.rotation_euler[1] = 0 if sw < 0 else -math.radians(2.6) * math.sin(sw * 7) * math.exp(-sw * .9)
    BF.data.energy = 170 * ramp_(t, 19.9, 21.0) * (1 - ramp_(t, 21.7, 22.8)); lamp = lambda i: ramp_(t, S.LAMP_TIMES[i], S.LAMP_TIMES[i] + .35)
    for o, e_, i in GLOW: o.data.energy = e_ * lamp(i)
    # 湖上：八小时压进四秒，日影西斜
    u = sm(min(1, max(0, (t - 16.3) / 3.6))); day = 1 - ramp_(u, .45, 1.0); lk = ramp_(t, SWAP, 16.9); el = lerp(56, 6.58, u); az = math.degrees(math.atan2(.71, -.70)); az = lerp(az - 62, az, u); sd_ = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    for k, v in zip(("sx", "sy", "sz"), sd_): setv(k, v)
    lap = lerp(0, 1, min(1, max(0, (t - 16.1) / 3.9))); slow = max(0, t - 20); ct = -1.9 * (1 - lap) + .010 * slow; setv("cx", ct); setv("cy", ct * .35); setv("cz", .30 * (1 - lap)); setv("day", day); setv("lk", lk); tw = 9 * lap + slow; setv("wx", .10 * tw); setv("wz", .42 * tw)
    if not A_env: OCEAN.time = 3.2 + .85 * tw
    for o in (LS1, LS2, LS3): o.hide_render = A_env
    LS1.rotation_euler = (-sd_).to_track_quat("-Z", "Y").to_euler(); LS1.data.energy = lerp(8.5, 4.6, day) * lk; LS1.data.color = tuple(lerp(a_, b_, day) for a_, b_ in zip((1, .44, .15), (1, .93, .82))); LS2.data.energy = 2.3 * lk; LS2.data.color = tuple(lerp(a_, b_, day) for a_, b_ in zip((1, .64, .40), (.86, .92, 1))); LS3.data.energy = .75 * lk
    BOAT.location = (13.2 - .10 * slow, 6.0 - .04 * slow, WZ - .02 + .05 * math.sin(tw * 1.5)); BOAT.rotation_euler = (math.radians(2.2) * math.sin(tw * 1.2), math.radians(1.3) * math.sin(tw * .9 + 1), math.radians(-158))
    B_ = BIRD0.copy(); ph = np.arange(len(B_)) * 1.7; fl_ = np.sin(t * 9 + ph); B_[:, [3, 5], 2] = B_[:, [0, 0], 2] + .75 * (.10 + .55 * fl_)[:, None]; B_[:, [4, 6], 2] = B_[:, [0, 0], 2] + .75 * (.10 + .30 * fl_)[:, None]; B_[:, :, 0] += (t - 24) * 1.15; B_[:, :, 2] += .12 * np.sin(t * 1.3 + ph)[:, None]; BIRDS.data.vertices.foreach_set("co", B_.astype(np.float32).ravel()); BIRDS.data.update()

ev.taa_render_samples = SMP; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .28; ev.motion_blur_steps = 1; ev.shadow_pool_size = "1024"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.render.resolution_x, sc.render.resolution_y = WD, HT; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.image_settings.color_depth = "8"
print("FILM", len(PIECE), "pieces", sum(len(o.data.polygons) for o in D if o.type == "MESH"), "faces", flush=True); os.makedirs(OUT, exist_ok=True)
if "check" in opt: exec(compile(open(os.path.join(HERE, "film_check.py")).read(), "film_check.py", "exec"))
fl = []
for part in [p for p in FR.split(",") if p and p[0].isdigit()]:
    rg, _, st_ = part.partition(":"); a, _, b = rg.partition("-"); fl += list(range(int(a), int(b or a) + 1, int(st_ or 1)))
for i in fl:
    p = os.path.join(OUT, f"{i:04d}.png")
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    t = time.time(); cam.animation_data_clear(); cd.animation_data_clear()
    for j in (i - 1, i + 1, i):
        camera(max(0, j / F)); qn = cam.rotation_quaternion.copy()
        if j != i - 1 and qp.dot(qn) < 0: qn.negate(); cam.rotation_quaternion = qn
        qp = qn; cam.keyframe_insert("location", frame=j); cam.keyframe_insert("rotation_quaternion", frame=j); cd.keyframe_insert("lens", frame=j)
    sc.frame_set(i); state(i / F); cam.rotation_quaternion = qp; sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("FRAME", i, round(time.time() - t, 2), flush=True)
