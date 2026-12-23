"""《漏刻》新美术层：复用 scene.py 的几何、装配件与传动，补细节、换材质、搭三个场景。
blender -b --factory-startup -P art.py -- scroll|build|sunset 输出.png [宽 高 采样]"""
import math, os, sys, time
MODE, OUTP, *wh = sys.argv[sys.argv.index("--") + 1:]; WD, HT, SMP = (list(map(int, wh)) + [960, 540, 32][len(wh):])[:3]
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, "build", "tex")
sys.argv = ["x", "--", "--frames", "", "--out", os.path.join(HERE, "build", "none"), "--samples", str(SMP)]
src = open(os.path.join(HERE, "scene.py")).read(); q0 = "q.box(cx, -cy, bz + h / 2, lx, ly, h - 2, 0, 12)"; assert q0 in src
__file__ = os.path.join(HERE, "scene.py"); OFF = {}; q1 = "    events.append((round(t1, 4), sound, stage)); "; assert q1 in src
exec(compile(src.replace(q0, q0.replace("12)", "20)")).replace(q1, "    OFF[o.name] = (tuple(off), stage, order, sound)\n" + q1), __file__, "exec"))
import numpy as np
D = bpy.data.objects; T1 = time.time(); R = random.Random(7)
sc.frame_set({"scroll": 310, "build": 310, "sunset": 612, "film": 310}[MODE])
for o in list(D):
    if o.name.startswith(("valley", "mist", "slab", "carve", "wire", "ripple", "drop", "AX_hinge")) or (o.type == "LIGHT" and not o.name.startswith(("glow", "lan"))): D.remove(o)
for o in D:                                                                     # 定格在装配完成的状态
    if o.type != "LIGHT": o.animation_data_clear(); o.hide_render = False
cd.animation_data_clear(); cd.dof.use_dof = False
for o, sx in doors: o.rotation_euler[2] = -o.rotation_euler[2]                   # 门改为内开，避开新加的栏杆
if MODE in ("scroll", "build"): D.remove(D["stream"])


# ================= 材质 =================
def tex(n, name, vec, ext="REPEAT"): return n("TexImage", dict(image=bpy.data.images.load(os.path.join(TEX, name), check_existing=True), extension=ext, interpolation="Cubic"), Vector=vec).outputs[0]
def P_(n, **k): return n("BsdfPrincipled", **k).outputs[0]
def worn(n, c, amt=.5, sc_=5.0):
    """积灰与磨损：低频色差 + 高频斑驳。"""
    p = n("TexCoord").outputs["Object"]; a = n.noise(p, sc_, 7.0); c = n.mix(n.ramp(a, [(.34, amt), (.60, 0.0)]), c, (.018, .011, .008)); return n.mix(n.ramp(n.noise(p, 38.0, 4.0), [(.60, 0.0), (.78, .28)]), c, (.30, .20, .13)), a
def lacquer(name, base, rough=.30, coat=.35):
    n = mat(name); c, a = worn(n, base); b = n("Bump", Strength=.14, Distance=.003, Height=n.noise(n("TexCoord").outputs["Object"], 30.0, 5.0)).outputs[0]
    M[name] = n.end(P_(n, Base_Color=c, Roughness=n.math("ADD", rough - .08, n.math("MULTIPLY", a, .28)), Coat_Weight=coat, Coat_Roughness=.15, Normal=b)); return M[name]
def metal(name, col, rough=.28, dark=.55):
    n = mat(name); p = n("TexCoord").outputs["Object"]; a = n.noise(p, 11.0, 7.0); c = n.mix(n.ramp(a, [(.36, dark), (.62, 0.0)]), col, tuple(v * .22 for v in col))
    M[name] = n.end(P_(n, Base_Color=c, Metallic=1.0, Roughness=n.math("ADD", rough - .1, n.math("MULTIPLY", a, .3)), Normal=n("Bump", Strength=.2, Distance=.003, Height=n.noise(p, 60.0)).outputs[0])); return M[name]
RED = lacquer("red", (.34, .018, .010)); RED2 = lacquer("red2", (.20, .012, .008)); BLUE = lacquer("blue", (.012, .060, .19), .45, .1); GREEN = lacquer("green", (.010, .135, .080), .45, .1); GOLD = metal("gold", (.95, .56, .17)); BRZ = metal("brz", (.60, .33, .13), .34, .75)
for nm, c0, c1, r0 in (("glaze", (.004, .050, .056), (.012, .150, .128), .10), ("glazeY", (.36, .13, .012), (.72, .33, .045), .14)):
    n = mat(nm); p = n("NewGeometry").outputs["Position"]; a = n.noise(p, 7.0, 6.0); v = n("TexVoronoi", Vector=p, Scale=4.6).outputs["Color"]; v = n("SeparateColor", i0=v).outputs[0]
    c = n.mix(n.math("ADD", n.math("MULTIPLY", a, .6), n.math("MULTIPLY", v, .4)), c0, c1); c = n.mix(n.ramp(n.noise(p, 2.2, 8.0), [(.50, 0.0), (.72, .45)]), c, (.05, .045, .032))
    M[nm] = n.end(P_(n, Base_Color=c, Roughness=n.math("ADD", r0, n.math("MULTIPLY", a, .35)), Coat_Weight=.7, Coat_Roughness=.08))
for nm in ("beam_a", "beam_b"):
    n = mat(nm); c, a = worn(n, tex(n, nm + ".png", n("UVMap").outputs[0]), .55); M[nm] = n.end(P_(n, Base_Color=n.mix(1.0, c, (.62, .62, .62), "MULTIPLY"), Roughness=.48))
def stone2(name, lo, hi, brick=False):
    n = mat(name); p = n("NewGeometry").outputs["Position"]; a, b = n.noise(p, 1.3, 8.0), n.noise(p, 24.0, 7.0); c = n.mix(b, n.ramp(a, [(.3, lo), (.7, hi)]), hi); streak = n.noise(n("VectorMath", {"operation": "MULTIPLY"}, i0=p, i1=(5.0, 5.0, .7)).outputs[0], 1.0, 6.0); c = n.mix(n.ramp(streak, [(.48, 0.0), (.72, .55)]), c, tuple(v * .28 for v in lo))
    M[name] = n.end(P_(n, Base_Color=c, Roughness=n.math("ADD", .50, n.math("MULTIPLY", b, .35)), Normal=n("Bump", Strength=.45, Distance=.012, Height=n.math("ADD", a, n.math("MULTIPLY", b, .6))).outputs[0])); return M[name]
MARB = stone2("marble", (.30, .27, .225), (.56, .51, .43)); STONE = stone2("stoneW", (.17, .15, .125), (.34, .30, .25))
for k, s in enumerate(S.STOREYS):                                               # 朱漆柱，柱头彩画与金箍
    n = mat(f"col{k}"); x, y, z = n("SeparateXYZ", i0=attr(n, "grain")["Vector"]).outputs; top = s["col"] * K; h = n.math("SUBTRACT", top, x); c, a = worn(n, (.36, .019, .010), .55, 3.0); g = 0.0
    for lo, hi, cc in ((.29, .40, (.010, .135, .080)), (.41, .52, (.014, .070, .22))): c = n.mix(n.math("MULTIPLY", n.math("GREATER_THAN", h, lo), n.math("LESS_THAN", h, hi)), c, cc)
    for lo, hi in ((.282, .295), (.398, .412), (.518, .534), (top - .20, top - .175), (top - .11, top - .02)): g = n.math("MAXIMUM", g, n.math("MULTIPLY", n.math("GREATER_THAN", h, lo), n.math("LESS_THAN", h, hi)))
    c = n.mix(g, c, (.92, .54, .16)); M[f"col{k}"] = n.end(P_(n, Base_Color=c, Metallic=g, Roughness=n.math("ADD", .20, n.math("MULTIPLY", a, .28)), Coat_Weight=.4, Coat_Roughness=.12))


# ================= 换材质 =================
def slots(o, *ms):
    me = o.data
    while len(me.materials) < len(ms): me.materials.append(None)
    for i, m_ in enumerate(ms): o.material_slots[i].link = "OBJECT"; o.material_slots[i].material = m_
def gild(me):
    """把木构件的倒角面设为第 2 材质（贴金线）。"""
    if me.get("gild"): return
    me["gild"] = 1; me.materials.append(M["gold"]); N_ = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", N_); me.polygons.foreach_set("material_index", (np.abs(N_.reshape(-1, 3)).max(1) < .98).astype(np.int32))
def boxuv(me, reps=1.0):
    v = np.array([q.co[:] for q in me.vertices]); lo, ex = v.min(0), np.ptp(v, 0); uv = me.uv_layers.new(name="uv").data
    for p in me.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i])); vv = 1 if a == 2 else 2
        for li in p.loop_indices: c = (v[me.loops[li].vertex_index] - lo) / ex; uv[li].uv = (c[0] * reps, c[vv]) if a else (.02, c[2])
for o in list(D):
    if o.type != "MESH": continue
    nm = o.name; m_ = None
    if nm.startswith("col"): m_ = M["col" + nm[3]]
    elif nm.startswith("foot"): m_ = MARB
    elif nm.startswith("base"): m_ = STONE
    elif nm.startswith("step"): m_ = STONE
    elif nm.startswith("beam"): boxuv(o.data); m_ = M["beam_a" if int(nm[-1]) % 2 else "beam_b"]
    elif nm.startswith("plate"): boxuv(o.data, max(1, round(o.dimensions.x / 1.5))); m_ = M["beam_a"]
    elif nm.startswith("dg"): _, i, j = nm.split("_"); gild(o.data); slots(o, (BLUE, GREEN)[(int(i) + int(j)) % 2], GOLD); continue
    elif nm.startswith(("screen", "door", "terrace", "bellframe")): gild(o.data); slots(o, RED2 if nm[0] in "sd" else RED, GOLD); continue
    elif nm.startswith("floor"): m_ = M["wood"]
    elif nm.startswith("tile"): m_ = M["glazeY" if nm[6] == "0" else "glaze"]
    elif nm.startswith(("ridge", "arm_")): m_ = GOLD
    elif nm.startswith("deck"): slots(o, RED2, M["glaze"]); continue
    elif nm.startswith(("crown", "gear", "pinion", "pin2", "pin3", "bell", "scoop", "tank", "axle", "天", "中")): m_ = BRZ
    if m_: slots(o, m_)

# ================= 补细节 =================
EXTRA = {}                                                                      # 名称 -> (层, 种类)
def put(name, q, m_, lev, kind, smooth=False, gold_edge=False, sd=0):
    o = obj(name, q.mesh(name, m_, smooth)); EXTRA[o.name] = (lev, kind, sd)
    if gold_edge: gild(o.data)
    return o
RZ = lambda sd: Matrix.Rotation(math.radians(90 * sd), 3, "Z")
def rail(q, g, half, z0, h, sd, gaps=(), post=70, bay=560, lotus=False):
    """栏杆：望柱、寻杖、蜀柱；g 为贴金件。gaps 为沿边方向留空区间。"""
    m = RZ(sd); n = max(2, round(2 * half / bay)); xs = [-half + 2 * half * i / n for i in range(n + 1)]
    ok = lambda x: not any(a < x < b for a, b in gaps)
    for a, b in gaps: xs += [a, b]
    xs = sorted(set(xs)); xs = [x for x in xs if ok(x)]
    for x in xs:
        if x < half - 1 or False: q.box(*(m @ Vector((x, -half, z0 + h * .55))), post, post, h * 1.1, 90 * sd, 8)
        p = m @ Vector((x, -half, z0 + h * 1.1))
        if x < half - 1: g.lathe([(post * .42, 0), (post * .62, post * .3), (post * .45, post * .6), (post * .62, post * 1.0), (post * .5, post * 1.4), (6, post * 1.9)], 12, p)
    for x0, x1 in zip(xs, xs[1:]):
        if not ok((x0 + x1) / 2): continue
        c, L = (x0 + x1) / 2, x1 - x0 - post
        for z, t in ((.92, .10), (.60, .07), (.10, .10)): q.box(*(m @ Vector((c, -half, z0 + h * z))), L, post * .6, h * t, 90 * sd, 4)
        q.box(*(m @ Vector((c, -half, z0 + h * .34))), L, post * .28, h * .36, 90 * sd, 3)
        for u in (-.25, .25): g.lathe([(post * .16, 0), (post * .3, h * .1), (post * .16, h * .2), (post * .34, h * .27)], 8, m @ Vector((c + u * L, -half, z0 + h * .63)))
q, g = Acc(), Acc()
for sd in range(4): rail(q, g, B - 130, H, 560, sd, ((-1010, 1010),) if sd == 0 else (), 120, 760)
put("mrail", q, "marble", 0, "base"); put("mcap", g, "marble", 0, "base", True); q = Acc()   # 须弥座线脚
for sd in range(4):
    m = RZ(sd)
    for z, out, t in ((H - 60, 70, 120), (H - 170, 30, 60), (90, 90, 180), (230, 40, 70)):
        for c, L in ([(0, 2 * B + 2 * out)] if sd else [(-(B + out + 910) / 2, B + out - 910), ((B + out + 910) / 2, B + out - 910)]): q.box(*(m @ Vector((c, -B - out / 2 + 6, z))), L, out + 12, t, 90 * sd, 10)
    for i in range(14):
        x = -B + 2 * B * (i + .5) / 14
        if sd or abs(x) > 1000: q.lathe([(120, -8), (120, 6), (92, 14), (84, 6), (40, 22), (6, 26)], 16, m @ Vector((x, -B, H * .52)), "Y") if sd % 2 == 0 else None
put("sumeru", q, "marble", 0, "base")
for k, s in enumerate(S.STOREYS):
    a, b, r_, f = s["a"], s["b"], s["r"], s["floor"]; top = f + s["col"] - S.BEAM_H; gx = (-a, -b, b, a)
    if k:
        q, g = Acc(), Acc()
        for sd in range(4): rail(q, g, a + 205, f, 400, sd, (), 62, 520)
        put(f"rail{k}", q, "red", k, "rail"); put(f"railcap{k}", g, "gold", k, "rail", True)
    for sd in range(4):                                                         # 雀替与挂落
        m = RZ(sd); q, g = Acc(), Acc()
        for x0, x1 in zip(gx, gx[1:]):
            if k == 0:
                L = x1 - x0 - 2 * r_ - 20; c = (x0 + x1) / 2; z0 = top - 250
                for z, t in ((top - 22, 34), (z0, 34)): q.box(*(m @ Vector((c, -a, z))), L, 44, t, 90 * sd, 5)
                n_ = max(3, round(L / 125))
                for i in range(n_ + 1): q.box(*(m @ Vector((c - L / 2 + L * i / n_, -a, top - 135))), 24, 34, 200, 90 * sd, 4)
                for i in range(n_): q.box(*(m @ Vector((c - L / 2 + L * (i + .5) / n_, -a, top - (95 if i % 2 else 175)))), L / n_, 28, 22, 90 * sd, 4)
            for x, sg in ((x0, 1), (x1, -1)):
                w, hh = (430, 330) if k == 0 else (300, 210); z1 = top - (262 if k == 0 else 6); pf = [(0, 0), (w, 0), (w * .96, -.16 * hh), (w * .74, -.24 * hh), (w * .66, -.46 * hh), (w * .42, -.50 * hh), (w * .34, -.76 * hh), (w * .12, -.80 * hh), (0, -hh)]
                V = [m @ Vector((x + sg * (r_ * .9 + u), -a + e - (78 if k else 0), z1 + v)) for e in (-26, 26) for u, v in pf]; n_ = len(pf); g.add(V, [tuple(range(n_)), tuple(range(n_, 2 * n_))] + [(i, (i + 1) % n_, n_ + (i + 1) % n_, n_ + i) for i in range(n_)])
        if q.V: put(f"gualuo{k}{sd}", q, "green", k, "trim", gold_edge=True, sd=sd)
        put(f"queti{k}{sd}", g, "gold", k, "trim", sd=sd)
for k, r in enumerate(S.ROOFS):
    hi, ho = r["half_in"], r["half_out"]
    for sd in range(4):
        m = RZ(sd); e, g, t_ = Acc(), Acc(), Acc(); nx = 40
        for dz0, dz1, ou, A2 in ((-108, -58, 10, e), (-58, -50, 14, g), (-116, -108, 14, g)):     # 连檐与金线
            V = [rp(r, sd, (ho + o_) * (2 * i / nx - 1), ho, dz) + m @ Vector((0, -o_, 0)) for i in range(nx + 1) for o_, dz in ((0, dz0), (ou, dz0), (ou, dz1), (0, dz1))]
            A2.add(V, [(4 * i + c, 4 * i + (c + 1) % 4, 4 * i + 4 + (c + 1) % 4, 4 * i + 4 + c) for i in range(nx) for c in range(4)])
        for i in range(-int(ho // 230), int(ho // 230) + 1):                     # 椽头贴金
            if ho - abs(i * 230) - 60 > 250: g.rod(rp(r, sd, i * 230, ho - 42, -145), rp(r, sd, i * 230, ho - 30, -145), 41, 12)
        n_ = int(ho // S.TILE_PITCH)
        for i in range(-n_, n_):                                                # 滴水
            x = (i + .5) * S.TILE_PITCH; c = rp(r, sd, x, ho, -62); V = [c + m @ Vector((u, -v, z)) for v in (20, 32) for u, z in ((-62, 18), (62, 18), (58, -30), (30, -66), (0, -92), (-30, -66), (-58, -30))]
            t_.add(V, [tuple(range(7)), tuple(range(7, 14))] + [(j, (j + 1) % 7, 7 + (j + 1) % 7, 7 + j) for j in range(7)])
        for j in range(6):                                                      # 戗脊走兽
            h = ho - 260 - j * 175; p = rp(r, sd, -h, h, 105); z = .82 if j else 1.1; y = m @ Vector((-1, -1, 0)).normalized()
            g.lathe([(52 * z, -20), (50 * z, 30 * z), (30 * z, 95 * z), (24 * z, 120 * z)], 10, p).lathe([(8, 0), (36 * z, 22 * z), (38 * z, 48 * z), (12 * z, 78 * z)], 10, p + Vector((0, 0, 108 * z)) + y * 16 * z).rod(p + Vector((0, 0, 20)) - y * 40 * z, p + Vector((0, 0, 135 * z)) - y * 66 * z, 11 * z, 6).rod(p + Vector((0, 0, 150 * z)) + y * 30 * z, p + Vector((0, 0, 138 * z)) + y * 74 * z, 15 * z, 6)
        tip = [rp(r, sd, -ho, ho, 40) + (m @ Vector((-1, -1, 0)).normalized()) * d_ + Vector((0, 0, z)) for d_, z in ((-60, 0), (90, 45), (200, 120), (265, 235), (270, 350), (225, 430))]
        for (p0, p1), w in zip(zip(tip, tip[1:]), (82, 68, 50, 33, 18)): g.rod(p0, p1, w, 10)
        put(f"fascia{k}{sd}", e, "red", k + .5, "eave", sd=sd); put(f"gilt{k}{sd}", g, "gold", k + .5, "eave", sd=sd); put(f"drip{k}{sd}", t_, "glazeY", k + .5, "eave", sd=sd)
        p = rp(r, sd, 0, ho * .985, 0) * K
n = mat("plaque"); M["plaque"] = n.end(P_(n, Base_Color=tex(n, "plaque.png", n("UVMap").outputs[0]), Roughness=.35, Coat_Weight=.4)); s = S.STOREYS[1]; z = (s["floor"] + s["col"] + 60) * K; y = -(s["a"] + 520) * K; tl = math.radians(-14)
me = mesh("plq", [(-.60, 0, -.375), (.60, 0, -.375), (.60, 0, .375), (-.60, 0, .375)], [(0, 1, 2, 3)], "plaque"); uv = me.uv_layers.new(name="uv").data
for p in me.polygons:
    for li in p.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (c.x / 1.2 + .5, c.z / .75 + .5)
o = obj("plaque", me, (0, y - .035, z), (-tl if 0 else tl * -1, 0, 0)); EXTRA["plaque"] = (1.4, "plaque", 0); fr_ = Acc()
for sx in (-1, 1): fr_.box(sx * 630, 14, 0, 70, 70, 890, 0, 14); fr_.box(0, 14, sx * 410, 1330, 70, 70, 0, 14)
o2 = put("plaqueframe", fr_.box(0, 24, 0, 1210, 30, 760), "gold", 1.4, "plaque"); o2.location = o.location; o2.rotation_euler = o.rotation_euler
bpy.context.view_layer.update(); print("DETAIL", sum(len(o.data.polygons) for o in D if o.type == "MESH"), "faces", round(time.time() - T1, 1), "s", flush=True)


# ================= 工具：灯光、相机、金线 =================
def area(loc, tgt, e, col, size): return light("L", "AREA", loc, col, [(0, e)], size, tgt)
def look(loc, tgt, lens, fst=None, focus=None):
    cam.location = loc; cam.rotation_quaternion = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y"); cd.lens = lens
    if fst: cd.dof.use_dof = True; cd.dof.aperture_fstop = fst; cd.dof.focus_distance = (Vector(focus or tgt) - Vector(loc)).length
def hot(name, strength):
    n = mat(name); return n.end(n("AddShader", i0=P_(n, Base_Color=(.95, .56, .17), Metallic=1.0, Roughness=.3), i1=n("Emission", Color=(1.0, .40, .09), Strength=strength).outputs[0]).outputs[0])


def gold_wire(objs, lines=(), px=1.0):
    """真实模型的轮廓棱线 -> 屏幕等宽的发光细线。倒角先合并，避免双线。"""
    cache, A_, B_, G_ = {}, [], [], []; cp = np.array(cam.location); foc = cd.lens / 36 * WD
    for pts, g0 in lines:
        q_ = np.array(pts, float) * K; A_.append(q_[:-1]); B_.append(q_[1:]); G_.append(np.full(len(q_) - 1, g0))
    for o in objs:
        if o.name.startswith(("tile", "drip", "gilt", "deck", "fascia", "railcap", "ridge")): continue
        me = o.data; key = me.name; ang = 40 if o.name.startswith(("ridge", "gilt", "arm_base")) else 32; dim_ = .34 if o.name.startswith(("dg", "screen", "door", "rail", "gear", "floor", "queti", "gualuo")) else .9; big_ = o.name.startswith(("screen", "door", "rail", "terrace", "queti"))
        if key not in cache:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.075 if big_ else .034 if not o.name.startswith(("arm", "gear", "pin")) else .008); E_ = []
            for e in bm.edges:
                if e.calc_length() < (.09 if o.name.startswith(("dg", "ridge", "railcap")) else .03): continue
                if len(e.link_faces) != 2 or e.calc_face_angle(0) > math.radians(ang): E_.append((e.verts[0].co[:], e.verts[1].co[:]))
            bm.free(); cache[key] = np.array(E_, float).reshape(-1, 2, 3)
        E_ = cache[key]
        if not len(E_): continue
        m = np.array(o.matrix_world); W_ = E_ @ m[:3, :3].T + m[:3, 3]; A_.append(W_[:, 0]); B_.append(W_[:, 1]); G_.append(np.full(len(W_), dim_))
    a, b, g = np.concatenate(A_), np.concatenate(B_), np.concatenate(G_); n_ = len(a); d = b - a; d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, np.where(np.abs(d[:, 2:]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]])); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(d, u)
    V = np.empty((n_, 6, 3)); wd_ = (.55 + .45 * g)[:, None]
    for i in range(3):
        o_ = u * math.cos(2.0944 * i) + w * math.sin(2.0944 * i)
        for j, p in enumerate((a, b)): V[:, 3 * j + i] = p + o_ * (np.linalg.norm(p - cp, axis=1)[:, None] * px / foc / 1.7 * wd_)
    base = (np.arange(n_) * 6)[:, None, None]; F_ = (np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])[None] + base).reshape(-1)
    me = bpy.data.meshes.new("gwire"); me.vertices.add(n_ * 6); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(F_)); me.loops.foreach_set("vertex_index", F_.astype(np.int32)); me.polygons.add(n_ * 3); me.polygons.foreach_set("loop_start", np.arange(n_ * 3, dtype=np.int32) * 4); me.update(calc_edges=True)
    me.attributes.new("b", "FLOAT", "POINT").data.foreach_set("value", np.repeat(g, 6).astype(np.float32)); n = mat("gwire"); M["gwire"] = n.end(n("Emission", Color=(1.0, .40, .085), Strength=n.math("MULTIPLY", attr(n, "b")["Fac"], 1.55)).outputs[0]); me.materials.append(M["gwire"]); o = obj("gwire", me); o.visible_shadow = False; print("WIRE", n_, "edges", flush=True); return o


# ================= 案上古卷 =================
def desk_set():
    n = mat("desk"); p = n("NewGeometry").outputs["Position"]; st = n("VectorMath", {"operation": "MULTIPLY"}, i0=p, i1=(.055, .85, 1.0)).outputs[0]; f = n.noise(st, 1.5, 10.0, .9); fi = n.noise(n("VectorMath", {"operation": "MULTIPLY"}, i0=p, i1=(.25, 9.0, 1.0)).outputs[0], 1.6, 6.0); y = n("SeparateXYZ", i0=p).outputs[1]
    c = n.ramp(n.math("ADD", n.math("MULTIPLY", f, .75), n.math("MULTIPLY", fi, .25)), [(.36, (.010, .0035, .0015)), (.52, (.045, .015, .006)), (.66, (.115, .042, .015))]); gap = n.math("LESS_THAN", n.math("FRACT", n.math("DIVIDE", n.math("ADD", y, 4.3), 13.0)), .006); c = n.mix(gap, c, (.002, .001, .001))
    M["desk"] = n.end(P_(n, Base_Color=c, Roughness=n.math("ADD", .22, n.math("MULTIPLY", fi, .28)), Coat_Weight=.25, Coat_Roughness=.2, Normal=n("Bump", Strength=.35, Distance=.05, Height=n.math("ADD", f, fi)).outputs[0])); obj("desk", Acc().box(0, 0, -130, 160000, 160000, 100).mesh("desk", "desk"))
    X0, X1, Y0, Y1 = -18.6, 15.4, -8.4, 8.6; hz = lambda x, y: .035 * noise.noise(Vector((x * .16, y * .16, 3))) + .10 * max(0, abs(y - .1) / 8.5 - .86) ** 1.0 * (1 + noise.noise(Vector((x * .35, y, 9)))) - .045
    def sheet(name, x0, x1, y0, y1, mt, uv0, nx, ny, dz=0):
        V = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0) for j in range(ny + 1) for i in range(nx + 1)]; V = [(x, y, hz(x, y) + dz) for x, y, _ in V]; me = mesh(name, V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], mt, True); uv = me.uv_layers.new(name="uv").data
        for l in me.loops: c = V[l.vertex_index]; uv[l.index].uv = uv0(c[0], c[1])
        return obj(name, me)
    n = mat("scroll"); c = tex(n, "scroll.png", n("UVMap").outputs[0], "EXTEND"); g = n.noise(n("NewGeometry").outputs["Position"], 26.0, 6.0); M["scroll"] = n.end(P_(n, Base_Color=n.mix(1.0, c, (.80, .74, .66), "MULTIPLY"), Roughness=.88, Normal=n("Bump", Strength=.22, Distance=.02, Height=g).outputs[0]))
    sheet("scroll", X0, X1, Y0, Y1, "scroll", lambda x, y: ((x - X0) / (X1 - X0), (y - Y0) / (Y1 - Y0)), 200, 110, .004)
    n = mat("silk"); u = n("UVMap").outputs[0]; c = tex(n, "silk.png", u); th = n("TexWave", Vector=u, Scale=60.0).outputs[1]; M["silk"] = n.end(P_(n, Base_Color=n.mix(1.0, c, (.55, .55, .55), "MULTIPLY"), Roughness=.42, Sheen_Weight=.5, Normal=n("Bump", Strength=.15, Distance=.006, Height=th).outputs[0])); uvs = lambda x, y: (x / 2.6, y / 2.6)
    for i, (x0, x1) in enumerate(((X0 - 2.2, X0 + .02), (X1 - .02, X1 + 2.2))): sheet(f"silkS{i}", x0, x1, Y0 - .55, Y1 + .55, "silk", uvs, 14, 110)
    for i, (y0, y1) in enumerate(((Y0 - .55, Y0 + .02), (Y1 - .02, Y1 + .55))): sheet(f"silkT{i}", X0, X1, y0, y1, "silk", uvs, 200, 4)
    rosew = lacquer("rosew", (.075, .016, .008), .25, .6)
    for i, x in enumerate((X0 - 2.45, X1 + 2.45)):                                # 轴杆与余卷
        L = Y1 - Y0 + 1.1; q = Acc().lathe([(520, 0), (530, 40), (530, L * 1000 - 40), (520, L * 1000)], 64, (x * 1000, (Y0 - .55) * 1000, 480), "Y"); me = q.mesh("roll", "silk", True); uv = me.uv_layers.new(name="uv").data
        for l in me.loops: c = me.vertices[l.vertex_index].co; uv[l.index].uv = (math.atan2(c.z - .48, c.x - x) * .53 / 2.6, c.y / 2.6)
        obj(f"roll{i}", me)
        for y, sg in ((Y0 - .55, -1), (Y1 + .55, 1)):
            pr_ = [(330, 0), (330, 180), (250, 230), (300, 330), (390, 470), (400, 640), (330, 800), (120, 870)]; obj("knob", Acc().lathe([(a, sg * b) for a, b in pr_], 40, (x * 1000, y * 1000, 480), "Y").mesh("knob", "rosew", True)); obj("kring", Acc().lathe([(345, sg * 150), (360, sg * 185), (345, sg * 220)], 40, (x * 1000, y * 1000, 480), "Y").mesh("kring", "gold", True))


def show(names):
    for o in list(D):
        if o.type == "MESH" and not o.name.startswith(names): o.hide_render = True


wd = bpy.data.worlds.new("w2"); sc.world = wd; WN = N(world=wd)
if MODE in ("scroll", "build"):
    e = WN("TexCoord").outputs["Generated"]; z = WN("SeparateXYZ", i0=e).outputs[2]; lp = WN("LightPath").outputs[0]                    # 相机见黑，反射见暖灯箱
    env = WN.mix(WN("MapRange", Value=z, From_Min=-.1, From_Max=.9).outputs[0], (.05, .022, .010), (.34, .20, .11)); WN("OutputWorld", Surface=WN("Background", Color=WN.mix(lp, env, (.0015, .001, .0008)), Strength=.55).outputs[0]); desk_set()
if MODE == "scroll":
    KEEP = ("desk", "scroll", "silk", "roll", "knob", "kring"); show(KEEP)
    ink_ = lacquer("inkst", (.012, .011, .012), .30, .3); brass = metal("brass", (.72, .42, .15), .3, .8); hair = mat("hair"); M["hair"] = hair.end(P_(hair, Base_Color=(.02, .014, .010), Roughness=.6)); n = mat("ink"); M["inkw"] = n.end(P_(n, Base_Color=(.002, .002, .003), Roughness=.03)); lacquer("bamboo", (.30, .15, .050), .35, .3)
    q = Acc().box(0, 0, 330, 4300, 3000, 660, 0, 90); o = obj("inkstone", q.mesh("inkstone", "inkst"), (14.2, 11.9, 0), (0, 0, math.radians(-12))); q = Acc()
    for x, y, sx, sy in ((0, 1300, 4000, 260), (0, -1300, 4000, 260), (-1900, 0, 260, 2500), (1900, 0, 260, 2500)): q.box(x, y, 760, sx, sy, 240, 0, 60)
    obj("inkrim", q.mesh("inkrim", "inkst"), parent=o); obj("inkpool", Acc().box(-900, 0, 672, 1500, 2300, 20).mesh("inkpool", "inkw"), parent=o)
    b = empty("AX_brush", (-2.6, -10.55, .34)); b.rotation_euler = (0, math.radians(90), math.radians(4)); obj("brush", Acc().lathe([(150, 0), (155, 100), (150, 6900), (170, 7000), (165, 7300)], 28).mesh("brush", "bamboo", True), parent=b); obj("ferrule", Acc().lathe([(172, 6800), (190, 6850), (190, 7250), (172, 7300)], 28).mesh("ferrule", "brass", True), parent=b); obj("tuft", Acc().lathe([(160, 7290), (215, 7600), (190, 8100), (90, 8600), (8, 8950)], 28).mesh("tuft", "hair", True), parent=b); obj("bcap", Acc().lathe([(158, -160), (170, -60), (168, 60), (150, 80)], 28).mesh("bcap", "brass", True), parent=b)
    for i, (x, y, rz) in enumerate(((-9.6, -8.05, 1.5), (6.2, 8.25, -1.0))):       # 铜镇纸
        q = Acc().box(0, 0, 230, 5200, 620, 420, 0, 70); o = obj(f"weight{i}", q.mesh("weight", "brass"), (x, y, .0), (0, 0, math.radians(rz))); g = Acc()
        for u in (-1700, -900, 900, 1700): g.lathe([(190, 430), (180, 480), (90, 500), (60, 470)], 24, (u, 0, 0))
        g.lathe([(330, 430), (320, 520), (190, 600), (230, 700), (120, 820), (10, 850)], 28); obj(f"wdeco{i}", g.mesh("wdeco", "brass", True), parent=o)
    area((-19, 13, 21), (-3, 0, 0), 13500, (1, .78, .52), 3.5); area((17, 10, 13), (6, 1, 0), 4200, (1, .66, .38), 2.5); area((0, -24, 9), (0, 0, 0), 900, (1, .62, .36), 8)
    look((-1.6, -9.2, 31.5), (-1.6, -.55, 0), 27.5, .9, (-1.6, 0, 0))
elif MODE == "build":
    desk_names = ("desk", "scroll", "silk", "roll", "knob", "kring"); hotm = hot("hot", .30); warmm = hot("warm", .07); wires_, fly = [], {}
    def lev(o):
        nm = o.name
        if nm in EXTRA: return EXTRA[nm]
        for p, l in (("col", 0), ("beam", .1), ("plate", .1), ("dg", .2), ("deck", .5), ("tile", .6), ("ridge", .7), ("lantern", .8)):
            if nm.startswith(p): return (int(nm[len(p)]) + l, p, int(nm[len(p) + 1]) if p in ("deck", "tile", "ridge", "lantern") else 0)
        if nm.startswith("floor"): return (int(nm[5]) + 0, "floor", 0)
        if nm.startswith("screen"): return (int(nm[6]) + .3, "screen", int(nm[7]))
        if nm.startswith(("door", "bell")): return (1.35, "door", 0)
        if nm.startswith("fig_") or nm.startswith("mallet"): return (1.35, "door", 0)
        if nm.startswith(("terrace", "arm_")): return (3, "arm", 0)
        if nm in ("gear2", "gear3", "pin2", "pin3", "中间轴", "天轮轴"): return (2.2, "gear", 0)
        return (0, "mach", 0)
    def offs(o, v, m_=None):
        o.matrix_world = Matrix.Translation(v) @ o.matrix_world
        if m_:
            for sl in o.material_slots: sl.link = "OBJECT"; sl.material = m_
    top_ = [o for o in D if o.type == "MESH" and o.parent is None or (o.type == "MESH" and o.parent.name.startswith("AX_"))]
    for o in top_:
        if o.name.startswith(desk_names): continue
        l, kd, sd = lev(o); nm = o.name; kids = [c for c in o.children_recursive if c.type == "MESH"]; solid = l < 1.15
        if kd == "beam" and 1 < l < 2: j = int(nm.split("_")[1][0]) * 3 + int(nm[-1]); solid = j not in (3, 4, 5, 1); fly[nm] = j
        if kd == "tile" and l < 1:                                               # 前、右两坡的上部瓦垄正在落下
            c = int(nm[6]); f_ = {(0, 3): .22, (0, 4): .62, (0, 5): 1.1, (1, 4): .34, (1, 5): .8}.get((sd, c))
            if f_: offs(o, (0, 0, f_ * .62), hotm if f_ > .3 else warmm)
        if kd == "ridge" and l < 1 and sd in (0, 1): offs(o, (0, 0, 1.25 + .2 * sd), hotm)
        if kd == "dg" and 1 < l < 2:
            i, j = map(int, nm.split("_")[1:]); solid = i in (7, 8, 9, 10, 14, 15) and j < 2 or i in (12, 13)
        if solid: continue
        if kd == "beam" and fly.get(nm) in (4, 1): m = RZ(int(nm.split("_")[1][0])); offs(o, m @ Vector((0, -.75 if fly[nm] == 4 else -.42, 0))); continue
        if nm in ("screen112", "screen110"): offs(o, RZ(1) @ Vector((0, -.8 if nm[-1] == "2" else -.45, 0))); continue
        if kd == "lantern" and l > 1: o.hide_render = True; [setattr(c, "hide_render", True) for c in kids]; continue
        wires_ += [o] + kids; o.hide_render = True
        for c in kids: c.hide_render = True
    look((9.9, -18.4, 6.7), (.1, 0, 5.95), 28.3, 2.0, (1.2, -2.6, 4.5)); bpy.context.view_layer.update(); L_ = []
    for k in (1, 2):
        r_ = S.ROOFS[k]; hi, ho = r_["half_in"], r_["half_out"]; hs_ = [hi + (ho - hi) * i / 10 for i in range(11)]
        for sd in range(4):
            for dz, g0 in ((-52, 1), (-112, .5)): L_.append(([rp(r_, sd, ho * (i / 20 - 1), ho, dz) for i in range(41)], g0))
            for dz, g0 in ((110, 1), (-40, .5)): L_.append(([rp(r_, sd, -h, h, dz) for h in hs_], g0))
            L_.append(([rp(r_, sd, hi * (i / 5 - 1), hi, 60) for i in range(11)], .9)); m_n = int(ho // S.TILE_PITCH)
            for i in range(-m_n, m_n + 1):
                x = i * S.TILE_PITCH; h0 = max(hi, abs(x) + 25)
                if ho - h0 > 60: L_.append(([rp(r_, sd, x, h0 + (ho - h0) * j / 6, 10) for j in range(7)], .42)); c_ = rp(r_, sd, x, ho + 30, -38); m_ = RZ(sd); L_.append(([c_ + m_ @ Vector((66 * math.cos(u * math.pi / 4), 0, 66 * math.sin(u * math.pi / 4))) for u in range(9)], .7))
            for h in hs_[2:-1:2]: L_.append(([rp(r_, sd, h * (i / 12 - 1), h, 10) for i in range(25)], .22))
            y_ = (RZ(sd) @ Vector((-1, -1, 0))).normalized(); L_.append(([rp(r_, sd, -ho, ho, 40) + y_ * a_ + Vector((0, 0, z_)) for a_, z_ in ((-60, 40), (90, 90), (200, 170), (265, 270), (270, 350), (225, 430))], 1))
    gold_wire([o for o in wires_ if o.data.polygons and o.name not in ("paper", "dp", "foot")], L_)
    V = Acc()                                                                    # 金屑
    for _ in range(420): a_, r_, z_ = R.uniform(0, 6.283), R.gauss(4.3, .9), R.uniform(3.6, 12.5); q_ = R.uniform(5, 13); V.lathe([(.5, -q_), (q_, 0), (.5, q_)], 4, (r_ * 1000 * math.cos(a_), r_ * 1000 * math.sin(a_), z_ * 1000))
    obj("spark", V.mesh("spark", hot("sparkm", 9.0))).visible_shadow = False
    area((-9, -13, 11), (0, 0, 4), 3000, (1, .75, .48), 2.2); area((12, 5, 9), (0, 0, 4), 2100, (1, .52, .23), 1.6); area((7, -15, 6), (0, 0, 3), 520, (1, .80, .60), 5); area((-10, 9, 10), (0, 0, 5), 900, (.75, .72, 1.0), 2.0); light("in", "POINT", (.4, -1.5, 3.3), (1, .62, .32), [(0, 210)], .3); area((2.6, -9.5, 1.6), (0, 0, 3.1), 420, (1, .74, .48), 2.0); light("in2", "POINT", (-.8, 1.7, 2.6), (1, .58, .28), [(0, 120)], .3)
    sp = area((-3, 3, 19), (1, -1, 0), 1900, (1, .72, .45), 3.0)

exec(compile(open(os.path.join(HERE, "art_lake.py")).read(), "art_lake.py", "exec")) if MODE == "sunset" else None
sc.view_settings.look = "AgX - Medium High Contrast"; ev.taa_render_samples = SMP; ev.shadow_pool_size = "1024"
sc.render.resolution_x, sc.render.resolution_y = WD, HT; sc.render.filepath = os.path.abspath(OUTP); sc.render.image_settings.color_depth = "8"; t = time.time(); bpy.ops.render.render(write_still=True); print("ART_OK", MODE, round(time.time() - t, 1), "s render", flush=True)
