"""《漏刻》场景、装配动画与渲染。所有尺寸、时间、传动角度来自 tower_spec。

blender -b --factory-startup -P scene.py -- --out out/frames --frames 0-575 --width 960 --height 540
"""
import argparse, json, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Matrix, Vector, noise
import tower_spec as S, views

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="out/frames"); ap.add_argument("--frames", default="0"); ap.add_argument("--step", type=int, default=1)
ap.add_argument("--width", type=int, default=960); ap.add_argument("--height", type=int, default=540); ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--engine", default="BLENDER_EEVEE"); ap.add_argument("--save", default=""); ap.add_argument("--check", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
T0 = time.time(); K = .001; R = random.Random(36); sc = bpy.context.scene; F = S.FPS
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
events, pieces, starts = [], [], {}
fr = lambda t: t * F


# ---------- 材质 ----------
class N:
    def __init__(self, mat=None, world=None):
        self.o = mat or world; self.o.use_nodes = True; self.t = self.o.node_tree; self.t.nodes.clear()
    def __call__(self, kind, props=None, **inp):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inp.items(): self.put(n.inputs[int(k[1:]) if k[0] == "i" and k[1:].isdigit() else k.replace("_", " ")], v)
        return n
    def put(self, s, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, s)
        else: s.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and s.type == "RGBA" else v
    def ramp(self, f, stops):
        n = self("ValToRGB", i0=f); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        return n.outputs[0]
    def mix(self, f, a, b, mode="MIX"):
        n = self("Mix", {"data_type": "RGBA", "blend_type": mode}); self.put(n.inputs[0], f); self.put(n.inputs[6], a); self.put(n.inputs[7], b); return n.outputs[2]
    def math(self, op, a, b=0.0, c=0.0): return self("Math", {"operation": op}, i0=a, i1=b, i2=c).outputs[0]
    def noise(self, v, s, d=4.0, dist=0.0): return self("TexNoise", Vector=v, Scale=s, Detail=d, Distortion=dist).outputs[0]
    def value(self, keys):
        n = self("Value"); s = n.outputs[0]
        for t, v in (keys if isinstance(keys, list) else [(0, keys)]): s.default_value = v; s.keyframe_insert("default_value", frame=fr(t))
        return s
    def end(self, surf): self("OutputMaterial", Surface=surf); return self.o


def mat(name): return N(mat=bpy.data.materials.new(name))
def attr(n, name): return n("Attribute", {"attribute_name": name}).outputs


def wood(name, dark, light, rough=.62):
    """木纹：以构件长轴为髓心的三维年轮，端面自然出现同心环，侧面出现顺纹。"""
    n = mat(name); g = attr(n, "grain")["Vector"]; rnd = n("ObjectInfo").outputs["Random"]
    x, y, z = n("SeparateXYZ", i0=g).outputs
    off = n.math("MULTIPLY", rnd, .16); warp = n.noise(n("CombineXYZ", i0=n.math("MULTIPLY", x, .5), i1=y, i2=z).outputs[0], 5.0, 3.0)
    d = n.math("SQRT", n.math("ADD", n.math("POWER", n.math("ADD", y, off), 2.0), n.math("POWER", n.math("ADD", z, .03), 2.0)))
    ring = n.math("SINE", n.math("ADD", n.math("MULTIPLY", d, 330.0), n.math("MULTIPLY", warp, 16.0)))
    fib = n.noise(n("CombineXYZ", i0=n.math("MULTIPLY", x, .06), i1=y, i2=z).outputs[0], 95.0, 3.0)
    f = n.math("ADD", n.math("MULTIPLY", ring, .16), n.math("ADD", n.math("MULTIPLY", fib, .75), n.math("MULTIPLY", rnd, .22)))
    c = n.ramp(f, [(.15, dark), (.85, light)]); wear = n.noise(g, 3.0, 6.0)
    c = n.mix(n.ramp(wear, [(.5, 0.0), (.75, .5)]), c, (.17, .15, .125))
    b = n("Bump", Strength=.35, Distance=.004, Height=f).outputs[0]
    return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=n.math("ADD", n.math("MULTIPLY", wear, .3), rough - .1), Normal=b).outputs[0])


def bronze():
    n = mat("bronze"); p = n("TexCoord").outputs["Object"]; k = attr(n, "contact")["Fac"]; w = n.noise(p, 7.0, 7.0)
    c = n.mix(n.ramp(w, [(.45, 0.0), (.72, .75)]), (.105, .062, .032), (.05, .085, .07)); c = n.mix(k, c, (.62, .40, .19))
    m = n.math("SUBTRACT", 1.0, n.ramp(w, [(.5, 0.0), (.8, .5)])); r = n.math("SUBTRACT", n.math("ADD", .38, n.math("MULTIPLY", w, .3)), n.math("MULTIPLY", k, .27))
    return n.end(n("BsdfPrincipled", Base_Color=c, Metallic=m, Roughness=r, Normal=n("Bump", Strength=.25, Distance=.004, Height=n.noise(p, 45.0)).outputs[0]).outputs[0])


def stone(name, slab=False):
    n = mat(name); p = n("NewGeometry").outputs["Position"]; a, b = n.noise(p, 1.1, 8.0), n.noise(p, 26.0, 7.0)
    c = n.mix(b, n.ramp(a, [(.3, (.055, .066, .074)), (.7, (.125, .14, .148))]), (.17, .18, .18)); h = n.math("ADD", n.math("MULTIPLY", b, .6), a); rough = n.math("ADD", .42, n.math("MULTIPLY", b, .4))
    if slab:
        br = n("TexBrick", {"offset": .5}, Vector=p, Scale=1.0, Mortar_Size=.012, Brick_Width=2.4, Row_Height=1.2, Color1=(.8, .8, .8), Color2=(1.0, 1.0, 1.0), Mortar=(.12, .12, .12)).outputs[0]
        c = n.mix(1.0, c, br, "MULTIPLY"); h = n.math("ADD", h, n.math("MULTIPLY", n("RGBToBW", i0=br).outputs[0], 1.6))
        d = n("VectorMath", {"operation": "DISTANCE"}, i0=p, i1=(0, S.WHEEL["z"] * K, 0)).outputs["Value"]      # 水滴落点外的湿痕
        wet = n.math("SUBTRACT", 1.0, n("MapRange", Value=n.math("ADD", d, n.math("MULTIPLY", a, 1.4)), From_Min=n.value([(0, 0), (S.T_DROP, 0), (3, 3.2), (6, 3.6)]), From_Max=n.value([(0, .01), (S.T_DROP, .3), (3, 4.5)])).outputs[0])
        rough = n.math("SUBTRACT", rough, n.math("MULTIPLY", wet, .33)); c = n.mix(n.math("MULTIPLY", wet, .5), c, (.018, .023, .028))
    return n.end(n("BsdfPrincipled", Base_Color=c, Roughness=rough, Normal=n("Bump", Strength=.5, Distance=.012, Height=h).outputs[0]).outputs[0])


def glow_line(name, col, strength, thresh=None, alpha=None, gloss=True):
    """水线：按与落点的距离 d 逐步显现；alpha 控制整体淡出。"""
    n = mat(name); n.o.surface_render_method = "BLENDED"; f = 1.0
    if thresh: f = n("MapRange", Value=n.math("SUBTRACT", n.value(thresh), attr(n, "d")["Fac"]), From_Min=0.0, From_Max=.35).outputs[0]
    if alpha: f = n.math("MULTIPLY", f, n.value(alpha))
    e = n("AddShader", i0=n("Emission", Color=col, Strength=strength).outputs[0], i1=n("BsdfGlossy", Color=(.5, .7, .8) if gloss else (0, 0, 0), Roughness=.08).outputs[0]).outputs[0]
    return n.end(n("MixShader", i0=f, i1=n("BsdfTransparent").outputs[0], i2=e).outputs[0])


def emit(name, col, keys):
    n = mat(name); return n.end(n("Emission", Color=col, Strength=n.value(keys)).outputs[0])


lamp_keys = lambda i, hi, lo=0.0: [(0, lo), (S.LAMP_TIMES[i], lo), (S.LAMP_TIMES[i] + .12, hi * 1.25), (S.LAMP_TIMES[i] + .3, hi * .85), (S.LAMP_TIMES[i] + .55, hi)]
WARM = (1.0, .46, .16)
M = dict(wood=wood("wood", (.045, .024, .013), (.20, .115, .062)), dark=wood("dark", (.022, .013, .009), (.095, .052, .03)), bronze=bronze(), stone=stone("stone"), slab=stone("slab", True))
n = mat("tile"); p = n("NewGeometry").outputs["Position"]; a = n.noise(p, 9.0, 6.0)
M["tile"] = n.end(n("BsdfPrincipled", Base_Color=n.ramp(a, [(.3, (.028, .036, .042)), (.7, (.085, .10, .105))]), Roughness=n.math("ADD", .3, n.math("MULTIPLY", a, .4))).outputs[0])
n = mat("water"); p = n("NewGeometry").outputs["Position"]; mv = n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("CombineXYZ", i0=0.0, i1=0.0, i2=n.value([(0, 0), (27, 40)])).outputs[0]).outputs[0]
M["water"] = n.end(n("BsdfPrincipled", Base_Color=(.34, .52, .58), Roughness=.05, Alpha=.82, Normal=n("Bump", Strength=.6, Distance=.02, Height=n.noise(mv, 14.0, 2.0)).outputs[0]).outputs[0])
for i in range(3):
    n = mat(f"paper{i}"); f = n.noise(n("NewGeometry").outputs["Position"], 3.0)
    M[f"paper{i}"] = n.end(n("AddShader", i0=n("BsdfPrincipled", Base_Color=(.42, .39, .33), Roughness=.9).outputs[0], i1=n("Emission", Color=WARM, Strength=n.math("MULTIPLY", n.value(lamp_keys(i, 1.9)), n.math("ADD", f, .35))).outputs[0]).outputs[0])
    M[f"lamp{i}"] = emit(f"lamp{i}", WARM, lamp_keys(i, 14, .02))


# ---------- 网格 ----------
def mesh(name, V, Fc, mt, smooth=False, axis=None, contact=None, grain=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], Fc); me.materials.append(M[mt] if isinstance(mt, str) else mt)
    if smooth: me.shade_smooth()
    if axis is None: ext = [max(v[i] for v in V) - min(v[i] for v in V) for i in range(3)]; axis = ext.index(max(ext))
    o = [axis, (axis + 1) % 3, (axis + 2) % 3]; me.attributes.new("grain", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", grain or [v[i] for v in V for i in o])
    if contact: me.attributes.new("contact", "FLOAT", "POINT").data.foreach_set("value", contact)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return me


def obj(name, me, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=1):
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent; o.scale = (scale,) * 3; return o


class Acc:
    """把多个简单体合成一个网格。输入为 mm。"""
    def __init__(s): s.V, s.F, s.C, s.G = [], [], [], []
    def add(s, V, F, c=0.0, g=None):
        """g: 局部坐标，x 沿木纹；缺省取包围盒长轴。"""
        if g is None:
            ex = [max(v[i] for v in V) - min(v[i] for v in V) for i in range(3)]; x = ex.index(max(ex)); g = [(v[x], v[(x + 1) % 3], v[(x + 2) % 3]) for v in V]
        s.G += [q * K for v in g for q in v]; b = len(s.V); s.V += [Vector(v) * K for v in V]; s.F += [tuple(b + i for i in f) for f in F]; s.C += c if isinstance(c, list) else [c] * len(V); return s
    def box(s, cx, cy, cz, sx, sy, sz, rot=0, bev=9, tilt=None, c=0.0):
        """带小倒角的长方体；倒角让棱边受光。"""
        h = (sx / 2, sy / 2, sz / 2); b = min(bev, min(h) * .3); V, idx = [], {}
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    for ax in range(3):
                        q = [x * (h[0] - b), y * (h[1] - b), z * (h[2] - b)]; q[ax] = (x, y, z)[ax] * h[ax]; idx[x, y, z, ax] = len(V); V.append(Vector(q))
        Fc = []
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            for sg in (-1, 1):
                q = []
                for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[ax], k[u], k[w] = sg, p, r; q.append(idx[(*k, ax)])
                Fc.append(q)
                for r in (-1, 1): k1 = [0, 0, 0]; k1[ax], k1[u], k1[w] = sg, r, -1; k2 = list(k1); k2[w] = 1; Fc.append([idx[(*k1, ax)], idx[(*k2, ax)], idx[(*k2, u)], idx[(*k1, u)]])
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1): Fc.append([idx[x, y, z, a] for a in range(3)])
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ (tilt or Matrix()); ax = [sx, sy, sz].index(max(sx, sy, sz)); return s.add([m @ v for v in V], Fc, c, [(v[ax], v[(ax + 1) % 3], v[(ax + 2) % 3]) for v in V])
    def lathe(s, prof, seg=32, at=(0, 0, 0), ax="Z", c=0.0):
        """旋转体；prof 为 (半径, 高度)。ax='Y' 时轴沿 y。"""
        V = []
        for r, z in prof:
            for i in range(seg):
                a = 2 * math.pi * i / seg; x, y = r * math.cos(a), r * math.sin(a); V.append((at[0] + x, at[1] + y, at[2] + z) if ax == "Z" else (at[0] + x, at[1] + z, at[2] + y))
        n = len(prof); Fc = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)]
        return s.add(V, Fc + [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))], c)
    def rod(s, a, b, r, seg=10, c=0.0):
        a, b = Vector(a), Vector(b); q = (b - a).to_track_quat("Z", "Y"); L = (b - a).length
        V = [a + q @ Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z)) for z in (0, L) for i in range(seg)]
        return s.add(V, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg)), tuple(range(seg, 2 * seg))], c, [(z, r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for z in (0, L) for i in range(seg)])
    def ring(s, r, w, t, seg=96, m=Matrix(), c=0.0):
        """矩形截面圆环：半径 r（外），径向宽 w，厚 t，默认在 xy 平面。"""
        V = [m @ Vector((q * math.cos(2 * math.pi * i / seg), q * math.sin(2 * math.pi * i / seg), z)) for q, z in ((r, -t / 2), (r, t / 2), (r - w, t / 2), (r - w, -t / 2)) for i in range(seg)]
        return s.add(V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) % 4 * seg + (i + 1) % seg, (j + 1) % 4 * seg + i) for j in range(4) for i in range(seg)], c)
    def gear(s, z, m, t, inner, phase=0.0):
        v = views.View(); views.gear(v, "", 0, 0, z, m, phase); P = v[0][1]; n = len(P); V, C = [], []
        for zz in (-t / 2, t / 2):
            V += [(x, y, zz) for x, y in P]; C += [1.0 if i % 4 in (1, 2) else .25 for i in range(n)]
            for x, y in P: q = inner / math.hypot(x, y); V.append((x * q, y * q, zz)); C.append(0.0)
        Fc = []
        for i in range(n):
            j = (i + 1) % n; Fc += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
        return s.add(V, Fc, C)
    def mesh(s, name, mt, smooth=False, axis=None): return mesh(name, s.V, s.F, mt, smooth, axis, s.C, s.G)


def piece(o, stage, order, off, sound="wood", dur=.3):
    """装配构件：order 0..1 决定在本阶段内的先后，off 是插入前相对终点的位移（m）。"""
    a, b = next((a, b) for n, a, b in S.BUILD if n == stage); t1 = round((a + dur + (b - a - dur) * order) / S.BEAT) * S.BEAT; t0 = t1 - dur; end = o.location.copy(); off = Vector(off)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=0); o.hide_render = False; o.keyframe_insert("hide_render", frame=math.floor(fr(t0)))
    for u, k in ((0, 1), (.35, .72), (.65, .34), (.85, .1), (1, 0)): o.location = end + off * k; o.keyframe_insert("location", frame=fr(t0 + dur * u))
    events.append((round(t1, 4), sound, stage)); pieces.append((o, stage)); starts[o.name] = t0; return o


UP = lambda h: (0, 0, h)
# ---------- 台基 ----------
B, H = S.BASE_HALF, S.BASE_H
for i in range(3):
    h = H / 3; a = Acc(); q = B - (40 if i < 2 else 0)
    if i < 2:
        for sd in range(4):
            for j in range(6): L = 2 * q / 6; a.box(*(Matrix.Rotation(math.radians(90 * sd), 3, "Z") @ Vector((-q + L * (j + .5), -q + 170, 0))), L - 6, 340, h - 5, 90 * sd, 14)
        a.box(0, 0, 0, 2 * q - 600, 2 * q - 600, h)
    else:
        for x in range(7):
            for y in range(7): L = 2 * q / 7; a.box(-q + L * (x + .5), -q + L * (y + .5), 0, L - 5, L - 5, h, 0, 12)
    piece(obj(f"base{i}", a.mesh("base", "stone"), (0, 0, h * (i + .5) * K)), "base", i / 3, UP(1.6), "stone")
for i in range(S.STEP_N):
    h = H / S.STEP_N; L = S.STEP_RUN * (S.STEP_N - i); a = Acc().box(0, 0, 0, S.STEP_W, L, h - 4, 0, 12)
    piece(obj(f"step{i}", a.mesh("step", "stone"), (0, (-B - L / 2) * K, h * (i + .5) * K)), "base", .5 + i / 10, (0, -1.4, 0), "stone")

# ---------- 三层木构 ----------
for k, s in enumerate(S.STOREYS):
    f, a, b, r = s["floor"], s["a"], s["b"], s["r"]; top = f + s["col"]; q0 = k / 3
    cm = Acc().lathe([(r * 1.0, 0), (r * 1.02, s["col"] * .3), (r * .97, s["col"] * .7), (r * .84, s["col"] - 20), (r * .8, s["col"])], 28).mesh("col", "wood", True, 2); fm = Acc().lathe([(r * 1.5, -5), (r * 1.55, 45), (r * 1.2, 90)], 28).mesh("foot", "stone", True)
    cols = sorted(S.columns(s), key=lambda p: (p[1], p[0]))
    for i, (x, y) in enumerate(cols):
        c = piece(obj(f"col{k}_{i}", cm, (x * K, y * K, f * K)), "column", q0 + i / 12 / 3.1, UP(2.4)); obj("foot", fm, parent=c)
    for sd in range(4):  # 阑额逐间沿柱轴方向推入榫口，普拍枋自上压下
        m = Matrix.Rotation(math.radians(90 * sd), 3, "Z"); g = (-a, -b, b, a)
        for j in range(3):
            L = g[j + 1] - g[j]; c = m @ Vector(((g[j] + g[j + 1]) / 2, -a, top - S.BEAM_H / 2))
            piece(obj(f"beam{k}_{sd}{j}", Acc().box(0, 0, 0, L - 1.55 * r, S.BEAM_W, S.BEAM_H).mesh("beam", "wood"), c * K, (0, 0, math.radians(90 * sd))), "beam", q0 + (sd + j / 4) / 4 / 4, m @ Vector((0, -1.3, 0)))
        L = 2 * a + 400 if sd % 2 == 0 else 2 * a - S.PLATE_W; c = m @ Vector((0, -a, top + S.PLATE_H / 2))
        piece(obj(f"plate{k}_{sd}", Acc().box(0, 0, 0, L, S.PLATE_W, S.PLATE_H).mesh("plate", "wood"), c * K, (0, 0, math.radians(90 * sd))), "beam", q0 + .26 + sd / 100, UP(1.0))
    e = (s["dg"] - S.PLATE_H) / S.DOUGONG_H; tiers = sorted({d[3] for d in S.DOUGONG}); meshes = []
    for z in tiers:
        q = Acc()
        for _, cx, cy, bz, lx, ly, h in S.DOUGONG:
            if bz == z: q.box(cx, -cy, bz + h / 2, lx, ly, h - 2, 0, 12)
        meshes.append(q.mesh("dg", "wood" if len(meshes) % 2 else "dark"))
    for i, (x, y, deg) in enumerate(S.dougong_sites(s)):
        for j, me in enumerate(meshes): piece(obj(f"dg{k}_{i}_{j}", me, (x * K, y * K, (top + S.PLATE_H) * K), (0, 0, math.radians(deg + 90)), scale=e), "dougong", min(1, q0 * .8 + i / 24 * .18 + j * .06), UP(.55 + .1 * j), "peg", .22)
    if k:  # 楼板分块，天柱处留洞
        n = 11; W = 2 * a + 500; hx, hy = S.V1; hole = S.SHAFTS["天柱"][3] + 25
        for side, (ya, yb) in enumerate(((-W / 2, hy), (hy, W / 2))):   # 沿天柱中线分前后两半，各开半个孔
            q = Acc()
            for i in range(n):
                x0, x1 = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; cut_ = hole if x0 < hx + hole and x1 > hx - hole else 0
                y0, y1 = (ya, yb - cut_) if side == 0 else (ya + cut_, yb); q.box((x0 + x1) / 2, (y0 + y1) / 2, 0, x1 - x0 - 4, y1 - y0 - 2, S.FLOOR_T, 0, 6)
            piece(obj(f"floor{k}{side}", q.mesh("floor", "wood"), (0, 0, (f - S.FLOOR_T / 2) * K)), "floor", (k - 1) * .8, (0, (-3.0, 3.0)[side], 0), dur=.4)
    if k:  # 槅扇
        for sd in range(4):
            for j, (x0, x1) in enumerate(((-a, -b), (-b, b), (b, a))):
                if sd == 0 and (j == 1 or k == 2): continue
                w, h = x1 - x0 - 2 * r - 10, s["col"] - S.BEAM_H - 10; q = Acc(); P = Acc().box(0, 14, h * .62, w - 90, 6, h * .7, bev=1); m = Matrix.Rotation(math.radians(90 * sd), 3, "Z")
                for x in (-w / 2 + 30, w / 2 - 30): q.box(x, 0, h / 2, 60, 60, h)
                for z in (30, h * .27, h - 30): q.box(0, 0, z, w - 120, 56, 60)
                q.box(0, 0, h * .14, w - 120, 26, h * .24 - 30); nx = max(3, round(w / 130))
                for i in range(1, nx): q.box(-w / 2 + 30 + (w - 60) * i / nx, 0, h * .62, 18, 30, h * .7, bev=3)
                for i in range(1, 9): q.box(0, 0, h * .27 + h * .7 * i / 9, w - 100, 24, 18, bev=3)
                o = piece(obj(f"screen{k}{sd}{j}", q.mesh("screen", "dark"), (m @ Vector(((x0 + x1) / 2, -a, f + 5))) * K, (0, 0, math.radians(90 * sd))), "frame", .1 + .35 * k + sd * .03, UP(-.0) if False else m @ Vector((0, -1.5, 0))); obj("paper", P.mesh("paper", f"paper{k}"), parent=o)


def rp(r, sd, x, h, dz=0):
    m = Matrix.Rotation(math.radians(90 * sd), 3, "Z"); return m @ Vector((x, -h, S.roof_z(r, h, x / h if h else 0) + dz))


for k, r in enumerate(S.ROOFS):
    hi, ho = r["half_in"], r["half_out"]; hs = [hi + (ho - hi) * i / 12 for i in range(13)]
    for sd in range(4):
        q = Acc(); nx = 28; V = [rp(r, sd, h * (2 * i / nx - 1), h, dz) for dz in (-55, -105) for h in hs for i in range(nx + 1)]; w = nx + 1; o = len(V) // 2
        Fc = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(12) for i in range(nx)]; Fc += [tuple(o + i for i in g) for g in Fc] + [(12 * w + i, 12 * w + i + 1, o + 12 * w + i + 1, o + 12 * w + i) for i in range(nx)]
        q.add(V, Fc); wh = 230
        for i in range(-int(ho // wh), int(ho // wh) + 1):  # 椽子
            x = i * wh; h0 = max(hi, abs(x) + 60)
            if ho - h0 < 250: continue
            P = [rp(r, sd, x, h0 + (ho - 40 - h0) * u / 4, -145) for u in range(5)]
            for p0, p1 in zip(P, P[1:]): q.rod(p0, p1, 38, 8)
        for a0, a1 in zip(hs, hs[1:]): q.rod(rp(r, sd, -a0, a0, -150), rp(r, sd, -a1, a1, -150), 62, 8)
        me = q.mesh("deck", "dark"); me.materials.append(M["tile"]); me.polygons.foreach_set("material_index", [int(i < 12 * nx) for i in range(len(me.polygons))]); piece(obj(f"deck{k}{sd}", me), "frame", k / 3 + sd * .05, UP(1.5))
        N_C = 6
        for c in range(N_C):  # 筒瓦自檐口向上逐层铺
            u1, u0 = 1 - c / N_C, 1 - (c + 1) / N_C; a0, a1 = hi + (ho - hi) * u0, hi + (ho - hi) * u1; q = Acc(); m = int(ho // S.TILE_PITCH)
            for i in range(-m, m + 1):
                x = i * S.TILE_PITCH; h0 = max(a0, abs(x) + 25)
                if a1 - h0 < 30: continue
                n = max(1, round((a1 - h0) / 140)); V, Fc = [], []; sg = 7
                for t in range(n):
                    for e, rad in ((0, .86), (1, 1.0)):
                        h = h0 + (a1 - h0) * (t + e) / n; cen = rp(r, sd, x, h, -52); m3 = Matrix.Rotation(math.radians(90 * sd), 3, "Z")
                        for g in range(sg): an = math.pi * g / (sg - 1); V.append(cen + m3 @ Vector((math.cos(an) * S.TILE_R * rad, 0, math.sin(an) * S.TILE_R * rad)))
                    b0 = t * 2 * sg; Fc += [(b0 + g, b0 + g + 1, b0 + sg + g + 1, b0 + sg + g) for g in range(sg - 1)]
                    Fc.append(tuple(b0 + sg + g for g in range(sg)))
                q.add(V, Fc)
                if c == 0: cn = rp(r, sd, x, ho + 6, -38); d = rp(r, sd, x, ho + 30, -38); q.rod(cn, d, S.TILE_R * 1.12, 14)  # 瓦当
            if q.V: piece(obj(f"tile{k}{sd}{c}", q.mesh("tile", "tile")), "tile", k * .2 + c * .1 + sd * .012, UP(.9), "tile", .25)
        q = Acc()
        for a0, a1 in zip(hs, hs[1:]): q.rod(rp(r, sd, -a0, a0, 25), rp(r, sd, -a1, a1, 25), 85, 12)
        q.rod(rp(r, sd, -hi, hi, 40), rp(r, sd, hi, hi, 40), 85, 12); tip = rp(r, sd, -ho, ho, 40); q.lathe([(95, -60), (100, 40), (60, 130), (15, 210)], 14, tip)
        piece(obj(f"ridge{k}{sd}", q.mesh("ridge", "tile", True)), "tile", .62 + k * .15 + sd * .02, UP(.8), "tile")

# ---------- 水轮与传动 ----------
W = S.WHEEL; st = S.STAGES; pr = S.pitch_r; G = S.GEAR_T; wz = W["z"] * K; hw = W["width"] / 2
def empty(name, loc, parent=None): o = obj(name, None, loc, parent=parent); o.empty_display_size = .2; return o
axW, ax1, ax2, ax3 = empty("AX_wheel", (0, 0, wz)), empty("AX_V1", (S.V1[0] * K, S.V1[1] * K, 0)), empty("AX_V2", (S.V2[0] * K, S.V2[1] * K, 0)), empty("AX_V3", (0, 0, 0))
for i, y in enumerate(S.BEARING_Y):
    q = Acc(); z = W["z"] - H; w = S.BEARING_W
    for sx in (-1, 1): q.rod((sx * 420, 0, 0), (sx * 70, 0, z - 60), 62, 4)
    q.box(0, 0, 90, 1100, w * .8, 150); q.box(0, 0, z - 105, 360, 170, 90); q.box(0, 0, z * .48, 560, 90, 90)
    for sx in (-1, 1): q.box(sx * 105, 0, z - 10, 80, 160, 150)
    piece(obj(f"bearing{i}", q.mesh("bearing", "wood", axis=2), (0, y * K, H * K)), "machine", .02 + i * .04, UP(1.2))
t = S.TROUGH; q = Acc()
for sy in (-1, 1): q.box(0, sy * (t["half_y"] - 30), t["h"] / 2, 2 * t["half_x"], 60, t["h"])
for sx in (-1, 1): q.box(sx * (t["half_x"] - 30), 0, t["h"] / 2, 60, 2 * t["half_y"] - 120, t["h"])
o = piece(obj("trough", q.mesh("trough", "wood"), (0, 0, H * K)), "machine", 0, (0, -2, 0)); obj("tw", Acc().box(0, 0, 170, 2 * t["half_x"] - 130, 2 * t["half_y"] - 130, 6, bev=1).mesh("tw", "water"), parent=o)
q = Acc().rod((0, S.AXLE_Y[0], 0), (0, S.AXLE_Y[1], 0), 58, 20)
for y in (-hw, hw): q.lathe([(150, -45), (155, 0), (150, 45)], 28, (0, y * .72, 0), "Y")
piece(obj("axle", q.mesh("axle", "bronze"), parent=axW), "machine", .14, (0, -2.2, 0), "bronze")
for i in range(12):  # 枢轮分十二瓣沿辐条方向插入轮毂
    q = Acc(); a0 = 2 * math.pi * i / 12; rim = W["rim"]; pt = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a))
    for y in (-hw * .72, hw * .72):
        q.rod(pt(130, a0, y), pt(rim - 40, a0, y), 34, 4); sg = 8; V = [pt(rr, a0 + (j / sg - .5) * 2 * math.pi / 12 * .992, yy) for rr, yy in ((rim, y - 35), (rim, y + 35), (rim - 75, y + 35), (rim - 75, y - 35)) for j in range(sg + 1)]
        w = sg + 1; q.add(V, [(c * w + j, c * w + j + 1, (c + 1) % 4 * w + j + 1, (c + 1) % 4 * w + j) for c in range(4) for j in range(sg)] + [(0, w, 2 * w, 3 * w), (sg, w + sg, 2 * w + sg, 3 * w + sg)])
    ob = piece(obj(f"sector{i}", q.mesh("sector", "wood", axis=0), parent=axW), "machine", .22 + i * .03, Vector(pt(1, a0, 0)) * .7); q = Acc()
    for j in (-1, 0, 1):
        a = a0 + j * 2 * math.pi / 36; L = lambda r, d, y: pt(r, a + d, y); T_ = 12 / W["r"]   # 水斗：底板、外板、两侧板，朝转动方向上方开口
        for y0, y1, quad in ((-hw, hw, [(rim, .05), (W["r"], .055), (W["r"], .055 - T_), (rim, .05 - T_)]), (-hw, hw, [(W["r"], .055), (W["r"], -.052), (W["r"] - 14, -.05), (W["r"] - 14, .055)]), (-hw, -hw + 14, [(rim, .05), (W["r"], .055), (W["r"], -.052), (rim, -.035)]), (hw - 14, hw, [(rim, .05), (W["r"], .055), (W["r"], -.052), (rim, -.035)])):
            q.add([L(r_, d, y) for y in (y0, y1) for r_, d in quad], [(0, 1, 2, 3), (4, 5, 6, 7)] + [(c, (c + 1) % 4, 4 + (c + 1) % 4, 4 + c) for c in range(4)], .12)
    obj("scoop", q.mesh("scoop", "bronze"), parent=ob)
roty = Matrix.Rotation(math.radians(90), 4, "X")
g = Acc().gear(st[0]["z1"], st[0]["m"], 60, 58, math.pi / 2).mesh("g1", "bronze"); g.transform(roty)
yp = S.V1[1] - pr(st[0], "z2"); piece(obj("pinion1", g, (0, yp * K, 0), parent=axW), "machine", .6, (0, -.9, 0), "bronze")
def wheel_gear(q, z, m, t, hub):
    r0 = z * m / 2 - 5.5 * m; q.gear(z, m, t, r0)
    for i in range(6): a = math.pi * i / 3; q.box(math.cos(a) * (r0 + hub) / 2, math.sin(a) * (r0 + hub) / 2, 0, r0 - hub + 20, 60, t * .55, math.degrees(a))
    return q.lathe([(hub, -t * .7), (hub * 1.06, 0), (hub, t * .7)], 28)
def shaft(name, ax): p, z0, z1, r = S.SHAFTS[name]; return obj(name, Acc().lathe([(r * .7, z0), (r, z0 + 40), (r, z1 - 40), (r * .7, z1)], 24).mesh(name, "bronze", True), parent=ax)
piece(shaft("天柱", ax1), "machine", .55, UP(3), "bronze")
q = Acc(); z2, m = st[0]["z2"], st[0]["m"]; rc = z2 * m / 2; q.ring(rc + 45, 120, 73, 96, Matrix.Translation((0, 0, 53)))
for i in range(6): a = math.pi * i / 3; q.box(math.cos(a) * rc * .5, math.sin(a) * rc * .5, 53, rc * .95, 60, 50, math.degrees(a))
q.lathe([(110, 5), (115, 50), (110, 100)], 28)
for i in range(z2): a = -math.pi / 2 + (i + .5) * 2 * math.pi / z2; q.box(rc * math.cos(a), rc * math.sin(a), 1.5, 60, m, 31, math.degrees(a), 4, c=.9)
piece(obj("crown", q.mesh("crown", "bronze"), (0, 0, S.CROWN_Z * K), parent=ax1), "machine", .68, UP(1.4), "bronze")
ang = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0]); a12, a23 = ang(S.V1, S.V2), ang(S.V2, S.V3)
piece(shaft("中间轴", ax2), "machine", .74, UP(1.6), "bronze"); piece(shaft("天轮轴", ax3), "machine", .78, UP(1.6), "bronze")
for i, (nm, ax, z, s_, inner, ph) in enumerate((("pin2", ax1, "z1", st[1], 58, a12), ("gear2", ax2, "z2", st[1], 0, a12 + math.pi * (1 + 1 / st[1]["z2"])), ("pin3", ax2, "z1", st[2], 48, a23), ("gear3", ax3, "z2", st[2], 0, a23 + math.pi * (1 + 1 / st[2]["z2"])))):
    q = Acc()
    if inner: q.gear(s_[z], s_["m"], G, inner, 0)
    else: wheel_gear(q, s_[z], s_["m"], G, 95)
    o = obj(nm, q.mesh(nm, "bronze"), (0, 0, s_["z"] * K), (0, 0, ph), parent=ax); piece(o, "machine", .84 + i * .05, UP(1.1), "bronze")
t = S.TANK; q = Acc()
for sx in (-1, 1): q.box(sx * (t["w"] / 2 - 25), 0, t["h"] / 2, 50, t["d"], t["h"])
for sy in (-1, 1): q.box(0, sy * (t["d"] / 2 - 25), t["h"] / 2, t["w"] - 100, 50, t["h"])
q.box(0, 0, 25, t["w"] - 100, t["d"] - 100, 50); q.box(t["w"] / 2 + 60, 0, 90, 150, 110, 22, c=.4)
for sy in (-1, 1): q.box(t["w"] / 2 + 60, sy * 55, 112, 150, 14, 60, c=.4); q.box(0, sy * 330, -(t["z"] - H) / 2, 110, 110, t["z"] - H)
o = piece(obj("tank", q.mesh("tank", "bronze"), (t["x"] * K, t["y"] * K, t["z"] * K)), "machine", .3, (-.0, -2, 0), "bronze"); obj("tkw", Acc().box(0, 0, t["h"] - 90, t["w"] - 110, t["d"] - 110, 6, bev=1).mesh("tkw", "water"), parent=o)
q = Acc(); x0, z0 = t["x"] + t["w"] / 2 + 135, t["z"] + 100; P = [(x0 + 95 * u, 0, z0 - 330 * u * u) for u in [i / 8 for i in range(9)]]
for p0, p1 in zip(P, P[1:]): q.rod(p0, p1, 34, 12)
o = obj("stream", q.mesh("stream", "water", True)); o.hide_render = True; o.keyframe_insert("hide_render", frame=0); o.hide_render = False; o.keyframe_insert("hide_render", frame=fr(S.T_RUN))

# ---------- 天台与浑仪 ----------
hb = S.ROOFS[2]["half_in"]; q = Acc().box(0, 0, 30, 2 * hb, 2 * hb, 60)
for sd in range(4):
    m = Matrix.Rotation(math.radians(90 * sd), 3, "Z")
    for i in range(6): p = m @ Vector((-hb + 40 + (2 * hb - 80) * i / 6, -hb + 40, 220)); q.box(*p, 52, 52, 320)
    for z in (180, 350): p = m @ Vector((0, -hb + 40, z)); q.box(*p, 2 * hb - 80, 38, 40, 90 * sd)
piece(obj("terrace", q.mesh("terrace", "wood"), (0, 0, S.TERRACE_Z * K)), "frame", 1, UP(1.2))
ar = S.ARMILLARY; r = ar["r"]; pz = ar["pedestal"]; q = Acc(); ZC = (ar["z"] - S.TERRACE_Z)
q.lathe([(330, 60), (300, 120), (235, 200), (230, pz)], 8); q.lathe([(60, pz), (50, ZC - r)], 16)
for i in range(4):
    a = math.pi * (i / 2 + .25); P = [(math.cos(a) * w, math.sin(a) * w, z) for w, z in ((225, pz - 10), (330, pz + 120), (400, pz + 260), (r * .74, ZC - r * .68), (r * .985, ZC - 25))]
    for p0, p1 in zip(P, P[1:]): q.rod(p0, p1, 24, 10)
piece(obj("arm_base", q.mesh("arm_base", "bronze", True), (0, 0, S.TERRACE_Z * K)), "armillary", 0, UP(1.5), "bronze")
C = (0, 0, ar["z"] * K); RX = lambda d, ax="X": Matrix.Rotation(math.radians(d), 4, ax)
piece(obj("arm_out", Acc().ring(r, 46, 70, 128, c=.25).ring(r, 46, 46, 128, RX(90), c=.25).ring(r - 1, 40, 40, 128, RX(90, "Y"), c=.2).mesh("arm_out", "bronze"), C), "armillary", .4, UP(1.2), "bronze")
polar = empty("AX_polar", C); polar.rotation_euler = (0, math.radians(90 - ar["latitude"]), 0); spin = empty("AX_spin", (0, 0, 0), polar); ri = r * .9; q = Acc()
for m, w in ((RX(90), 34), (RX(90, "Y"), 34), (Matrix(), 40), (RX(23.5), 52)): q.ring(ri, w, 34, 128, m, c=.35)
q.rod((0, 0, -ri - 40), (0, 0, ri + 40), 13, 12, c=.6); q.box(0, 0, 0, 40, 34, 2 * ri * .8, tilt=RX(38), c=.6); q.lathe([(5, -60), (52, -30), (60, 0), (52, 30), (5, 60)], 24, c=.8)
piece(obj("arm_in", q.mesh("arm_in", "bronze"), parent=spin), "armillary", 1, UP(1.2), "bronze")

# ---------- 二层：门、木人、铜钟，檐角灯 ----------
s = S.STOREYS[1]; f = s["floor"]; b = s["b"] - s["r"]; h = s["col"] - S.BEAM_H; doors = []
for sx in (-1, 1):
    q = Acc(); w = b - 8; c = -sx * w / 2
    for x in (-w / 2 + 35, w / 2 - 35): q.box(c + x, 0, h / 2, 70, 55, h - 10)
    for z in (40, h * .4, h - 45): q.box(c, 0, z, w - 140, 50, 70)
    q.box(c, 0, h * .21, w - 140, 24, h * .3)
    for i in range(1, 6): q.box(c - w / 2 + 35 + (w - 70) * i / 6, 0, h * .69, 16, 28, h * .54, bev=3)
    for i in range(1, 8): q.box(c, 0, h * .4 + h * .57 * i / 8, w - 120, 22, 16, bev=3)
    o = piece(obj(f"door{sx}", q.mesh("door", "dark", axis=2), (sx * b * K, -s["a"] * K, f * K)), "frame", .6, (0, -1.5, 0)); doors.append((o, sx)); obj("dp", Acc().box(c, 14, h * .69, w - 120, 6, h * .54, bev=1).mesh("dp", "paper1"), parent=o)
bl = S.BELL; h = bl["h"]; rb = bl["r"]; zt = bl["z"] + h / 2; q = Acc().lathe([(rb * .93, -h), (rb, -h + 25), (rb * .93, -h * .72), (rb * .86, -h * .4), (rb * .74, -h * .12), (rb * .45, -20), (30, 0)], 40)
for z in (-h * .3, -h * .55, -h * .78): q.lathe([(rb * .97, z - 9), (rb * .99, z), (rb * .97, z + 9)], 40)
bell = empty("AX_bell", (0, bl["y"] * K, zt * K)); piece(obj("bell", q.mesh("bell", "bronze", True), parent=bell), "frame", .75, UP(.8), "bronze")
q = Acc().box(0, 0, 45, 2000, 110, 110).rod((0, 0, 0), (0, 0, 60), 22)
for sx in (-1, 1): q.box(sx * 950, 0, -(zt - f) / 2, 90, 90, zt - f)
piece(obj("bellframe", q.mesh("bellframe", "dark"), (0, bl["y"] * K, zt * K + .03)), "frame", .7, (0, -1.5, 0))
n = mat("robe"); M["robe"] = n.end(n("BsdfPrincipled", Base_Color=(.045, .075, .11), Roughness=.8).outputs[0]); fig = empty("AX_fig", (-.655, -1.9, f * K)); parts = Acc().lathe([(170, 0), (165, 60), (120, 420), (135, 640), (150, 740), (70, 800)], 20)
obj("fig_body", parts.mesh("fig", "robe", True), parent=fig); obj("fig_head", Acc().lathe([(30, 790), (62, 830), (76, 890), (66, 950), (20, 985)], 20).mesh("head", "wood", True), parent=fig); obj("fig_hat", Acc().box(0, 0, 985, 150, 120, 60).box(0, 30, 1035, 110, 60, 70).box(0, 40, 985, 430, 14, 26).mesh("hat", "dark"), parent=fig)
arm = empty("AX_arm", (.10, .02, .70), fig); obj("fig_arm", Acc().rod((0, 0, 0), (230, 0, 0), 40, 12).mesh("arm", "robe", True), parent=arm); obj("mallet", Acc().rod((180, 0, -60), (180, 0, 230), 14, 10).rod((110, 0, 235), (262, 0, 235), 42, 14).mesh("mallet", "wood"), parent=arm)
for o in [q for q in bpy.data.objects if q.name.startswith(("fig_", "mallet"))]: o.hide_render = True; o.keyframe_insert("hide_render", frame=0); o.hide_render = False; o.keyframe_insert("hide_render", frame=fr(12.9))
for k, r in enumerate(S.ROOFS):
    for sd in range(4):
        p = rp(r, sd, -(r["half_out"] - 120), r["half_out"] - 120, -170) * K; q = Acc().rod((0, 0, 0), (0, 0, -150), 6, 6).lathe([(60, -150), (62, -165)], 12).lathe([(60, -385), (62, -400)], 12)
        o = piece(obj(f"lantern{k}{sd}", q.mesh("lc", "dark"), p), "tile", .9, UP(-.0) + (0,) if False else (0, 0, -.5), "peg"); obj("lb", Acc().lathe([(50, -385), (95, -330), (108, -275), (95, -220), (50, -165)], 20).mesh("lb", f"lamp{k}", True), parent=o)

vis = {o: math.floor(fr(starts[o.name])) for o, _ in pieces}
for o, f0 in vis.items():
    for c in o.children_recursive:
        if c not in vis: c.hide_render = True; c.keyframe_insert("hide_render", frame=0); c.hide_render = False; c.keyframe_insert("hide_render", frame=f0)

# ---------- 逐帧动画 ----------
def light(name, kind, loc, col, keys, size=1.0, target=None):
    d = bpy.data.lights.new(name, kind); d.color = col; o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    if kind == "AREA": d.size = size
    elif kind == "SUN": d.angle = math.radians(size)
    else: d.shadow_soft_size = size
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    for t, v in keys: d.energy = v; d.keyframe_insert("energy", frame=fr(t))
    return o


cut = 1 / F * .5
for i in range(int(S.T_TOTAL * F) + 1):
    t = i / F; g = S.shaft_angles(t)
    if S.T_RUN <= t <= S.T_BELL + .1 or i == 0:
        for o, ax, v in ((axW, 1, -g["wheel"]), (ax1, 2, g["V1"]), (ax2, 2, g["V2"]), (ax3, 2, g["V3"]), (spin, 2, g["V3"])): o.rotation_euler[ax] = math.radians(v); o.keyframe_insert("rotation_euler", index=ax, frame=i)
    if t >= S.T_BELL - .1 or i == 0:
        d = S.smooth((t - S.T_DOOR) / .65); sw = t - S.T_STRIKE
        for o, sx in doors: o.rotation_euler[2] = sx * math.radians(108) * d; o.keyframe_insert("rotation_euler", index=2, frame=i)
        fig.location.y = -1.62 + .12 * d; fig.keyframe_insert("location", index=1, frame=i)
        back = S.smooth((sw + .55) / .35) * (1 - (min(1, max(0, (sw + .2) / .2)) ** 2)); rest = .35 * S.smooth(sw / .5); arm.rotation_euler[1] = -math.radians(62 * back + 20 * rest); arm.keyframe_insert("rotation_euler", index=1, frame=i)
        bell.rotation_euler[1] = 0 if sw < 0 else -math.radians(2.6) * math.sin(sw * 7) * math.exp(-sw * .9); bell.keyframe_insert("rotation_euler", index=1, frame=i)

# 开场：水滴、涟漪、石面水线
c0 = Vector((0, S.WHEEL["z"] * K, 0)); d = obj("drop", Acc().lathe([(12 * math.sin(math.pi * i / 16) * (1 - .35 * i / 16) + .2, -14 + 40 * i / 16) for i in range(17)], 40).mesh("drop", "water", True), c0 + Vector((0, 0, 1.6)))
for t, z in ((0, .86), (.17, .81), (.29, .66), (.42, .40), (S.T_DROP, 0), (S.T_DROP + .02, -1)): d.location.z = z; d.keyframe_insert("location", frame=fr(t))
for j in range(3):
    q = obj(f"ripple{j}", Acc().ring(1000, 12 + 6 * j, 6, 96).mesh("ripple", glow_line(f"ripple{j}", (.5, .75, .85), .8, alpha=[(0, 0), (S.T_DROP + j * .13, 0), (S.T_DROP + j * .13 + .02, .8), (S.T_DROP + .9 + j * .13, 0)])), c0 + Vector((0, 0, .006)))
    for t, z in ((S.T_DROP + j * .13, .02), (S.T_DROP + .9 + j * .13, .75)): q.scale = (z, z, 1); q.keyframe_insert("scale", frame=fr(t))


def ribbon(name, lines, wid, mt, z=.004):
    V, Fc, D = [], [], []
    for pts in lines:
        P = []
        for p0, p1 in zip(pts, pts[1:]):
            m = max(1, int((Vector(p1) - Vector(p0)).length / .12)); P += [Vector(p0).lerp(Vector(p1), i / m) for i in range(m)]
        P.append(Vector(pts[-1]))
        for i, p in enumerate(P):
            tn = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); tn = tn.normalized() if tn.length > 1e-6 else Vector((1, 0)); nn = Vector((-tn.y, tn.x)) * wid / 2; b0 = len(V)
            for e in (-1, 1): q = p + nn * e; V.append((q.x, q.y, z)); D.append((p - c0.xy).length + .5 * noise.noise(Vector((p.x, p.y, 0)) * 1.7))
            if i: Fc.append((b0 - 2, b0 - 1, b0 + 1, b0))
    me = mesh(name, V, Fc, mt); me.attributes.new("d", "FLOAT", "POINT").data.foreach_set("value", D); return obj(name, me)


sect = [[(x * K, y * K) for x, y in (p + p[:1] if c else p)] for l, p, c in views.front(True) if l not in ("HATCH", "CENTER")]
ribbon("carve", sect, .034, M["slab"], .001)
ribbon("carved_water", sect, .02, glow_line("carved_water", (.30, .62, .78), 1.7, [(0, -1), (S.T_DROP, -.4), (2.9, 11.5)], [(0, 1), (3.2, 1), (5.0, .12), (7, 0)]), .005)

# 立起的水线结构：平躺时深度压缩为零，正好与剖面重合
hinge = empty("AX_hinge", (0, 0, .01)); wires = [[], [], []]
for k, (s, r) in enumerate(zip(S.STOREYS, S.ROOFS)):
    w = wires[k]; f, a, b, q = s["floor"], s["a"], s["b"], s["r"]; top = f + s["col"]
    for x, y in S.columns(s): w += [[(x - q, y, f), (x - q * .85, y, top)], [(x + q, y, f), (x + q * .85, y, top)], [(x, y - q, f), (x, y - q * .85, top)]]
    sq = lambda h, z: [(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z), (-h, -h, z)]
    w += [sq(a, top - S.BEAM_H), sq(a + 150, top), sq(a + 150, top + S.PLATE_H), sq(r["half_in"], r["z_in"])]
    if k: w += [sq(a + 250, f)]
    for sd in range(4):
        w += [[tuple(rp(r, sd, r["half_out"] * (i / 14 - 1), r["half_out"], dz)) for i in range(29)] for dz in (0, -90)] + [[tuple(rp(r, sd, -h, h)) for h in [r["half_in"] + (r["half_out"] - r["half_in"]) * i / 10 for i in range(11)]]]
        for i in range(-4, 5): x = i * r["half_out"] / 5; h0 = max(r["half_in"], abs(x)); w.append([tuple(rp(r, sd, x, h0 + (r["half_out"] - h0) * j / 6)) for j in range(7)])
circ = lambda c, r, ax, n=72: [tuple(Vector(c) + (Vector((math.cos(u), 0, math.sin(u))) if ax == "Y" else Vector((math.cos(u), math.sin(u), 0))) * r) for u in [2 * math.pi * i / n for i in range(n + 1)]]
wires[0] += [[(-B, -B, z), (B, -B, z), (B, B, z), (-B, B, z), (-B, -B, z)] for z in (0, H)] + [[(x, y, 0), (x, y, H)] for x in (-B, B) for y in (-B, B)]
wires[0] += [circ((0, y, W["z"]), r, "Y") for y in (-hw, hw) for r in (W["rim"], W["r"])] + [[(150 * math.cos(u), 0, W["z"] + 150 * math.sin(u)), (W["rim"] * math.cos(u), 0, W["z"] + W["rim"] * math.sin(u))] for u in [math.pi * i / 6 for i in range(12)]] + [circ((*S.V1, S.CROWN_Z), pr(st[0], "z2"), "Z"), [(*S.V1, 950), (*S.V1, 5000)]]
wires[1] += [[(*S.V1, 5000), (*S.V1, 8050)]]; wires[2] += [circ((*p, s_["z"]), pr(s_, z), "Z") for p, s_, z in ((S.V1, st[1], "z1"), (S.V2, st[1], "z2"), (S.V2, st[2], "z1"), (S.V3, st[2], "z2"))] + [circ((0, 0, ar["z"]), ar["r"], a) for a in "YZ"]
for k, w in enumerate(wires):
    cu = bpy.data.curves.new(f"wire{k}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .011; cu.bevel_resolution = 1
    for pts in w:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for a, p in zip(sp.points, pts): a.co = (p[0] * K, p[1] * K, p[2] * K, 1)
    cu.materials.append(glow_line(f"wire{k}", (.30, .62, .78), 1.5, alpha=[(0, 0), (2.95, 0), (3.2, .9), (6.4, .75), (8.0 + k * .4, .4), (11.2 + k * .4, 0)], gloss=False)); o = obj(f"wire{k}", cu, parent=hinge); o.visible_shadow = False
    for t in range(0, 11): u = t / 10; o.scale = (1, max(.002, S.smooth(u)), 1); o.keyframe_insert("scale", frame=fr(4.1 + k * .4 + u * 1.0))
    for t, v in ((0, True), (2.95, False), (12.1, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=fr(t))
for t in range(31): u = t / 30; hinge.rotation_euler[0] = math.radians(-90 * (1 - S.smooth(u))); hinge.keyframe_insert("rotation_euler", index=0, frame=fr(3.0 + 1.9 * u))

# ---------- 环境：石坪、山谷、云雾、天空 ----------
q = Acc().lathe([(17000, -900), (17000, -20), (16960, 0)], 96); obj("slab", q.mesh("slab", "slab"))
HAZE = [(0, (.012, .018, .024)), (5.9, (.02, .03, .038)), (7.5, (.21, .26, .29)), (15.9, (.24, .29, .32)), (16.0, (.21, .225, .28)), (17.6, (.05, .068, .11)), (20, (.020, .034, .058)), (27, (.022, .037, .062))]
ZEN = [(0, (.004, .006, .009)), (5.9, (.006, .009, .013)), (7.5, (.09, .13, .17)), (15.9, (.10, .145, .19)), (16.0, (.07, .10, .17)), (17.6, (.010, .018, .042)), (20, (.0025, .005, .013)), (27, (.0025, .005, .013))]
def rgbkeys(n, keys):
    q = n("RGB").outputs[0]
    for t, c in keys: q.default_value = (*c, 1); q.keyframe_insert("default_value", frame=fr(t))
    return q
def hazed(n, bsdf, far):
    f = n("MapRange", Value=n("CameraData").outputs["View Distance"], From_Min=25.0, From_Max=far).outputs[0]; f = n.math("POWER", f, .55)
    return n("MixShader", i0=f, i1=bsdf, i2=n("Emission", Color=rgbkeys(n, HAZE), Strength=1.0).outputs[0]).outputs[0]
n = mat("hill"); p = n("NewGeometry").outputs["Position"]; M["hill"] = n.end(hazed(n, n("BsdfPrincipled", Base_Color=n.ramp(n.noise(p, .12, 9.0), [(.35, (.018, .028, .024)), (.65, (.06, .072, .066))]), Roughness=1.0).outputs[0], 420.0))
V, Fc = [], []; NA, NR = 420, 190
for j in range(NR + 1):
    rr = 17.0 * (560 / 17.0) ** (j / NR)
    for i in range(NA):
        a = 2 * math.pi * i / NA; x, y = rr * math.cos(a), rr * math.sin(a); far = S.smooth((rr - 60) / 200); v = Vector((x, y, 0)) * .011
        ridge = sum((1 - abs(noise.noise(v * 2.0 ** o + Vector((3, 7, o * 5))))) ** 3 * .5 ** o for o in range(5)); front = .35 + .65 * S.smooth((math.sin(a) + .5) / 1.2)
        V.append((x, y, -1.0 - 26 * S.smooth((rr - 17) / 50) + far * (ridge * 78 - 40) * front + noise.noise(v * 30) * min(1.5, (rr - 17) * .15)))
for j in range(NR):
    for i in range(NA): Fc.append((j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i))
obj("valley", mesh("valley", V, Fc, "hill", True))
for j, (z, dens, sc_) in enumerate(((-5, .8, .045), (-9, .95, .03), (-14, 1, .022), (4, .32, .02))):
    n = mat(f"mist{j}"); n.o.surface_render_method = "BLENDED"; p = n("NewGeometry").outputs["Position"]; mv = n("VectorMath", {"operation": "ADD"}, i0=p, i1=n("CombineXYZ", i0=n.value([(0, 0), (27, 14 + 5 * j)]), i1=0.0, i2=0.0).outputs[0]).outputs[0]
    rr = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs["Value"]; f = n.math("MULTIPLY", n.ramp(n.noise(mv, sc_, 6.0, .6), [(.42, 0.0), (.68, dens)]), n("MapRange", Value=rr, From_Min=19.0 if z < 0 else 60.0, From_Max=60.0 if z < 0 else 140.0).outputs[0])
    f = n.math("MULTIPLY", f, n("MapRange", Value=rr, From_Min=430.0, From_Max=260.0).outputs[0])
    M[f"mist{j}"] = n.end(n("MixShader", i0=f, i1=n("BsdfTransparent").outputs[0], i2=n("Emission", Color=n.mix(.25, rgbkeys(n, HAZE), (.22, .28, .36)), Strength=n.value([(0, .25), (6, .25), (7.5, 1.1), (16, 1.1), (18, .55), (27, .5)])).outputs[0]).outputs[0])
    obj(f"mist{j}", mesh(f"mist{j}", [(-450, -450, z), (450, -450, z), (450, 450, z), (-450, 450, z)], [(0, 1, 2, 3)], f"mist{j}")).visible_shadow = False

wd = bpy.data.worlds.new("sky"); sc.world = wd; n = N(world=wd); dr = n("TexCoord").outputs["Generated"]; z = n("SeparateXYZ", i0=dr).outputs[2]
base = n.mix(n("MapRange", Value=z, From_Min=-.02, From_Max=.55).outputs[0], rgbkeys(n, HAZE), rgbkeys(n, ZEN)); la = math.radians(ar["latitude"]); AX = (math.cos(la), 0, math.sin(la))
rt = n("VectorRotate", {"rotation_type": "AXIS_ANGLE"}, Vector=dr, Axis=AX); s_ = rt.inputs["Angle"]
for i in range(int(16 * F), int(20 * F) + 1): s_.default_value = -math.radians(S.shaft_angles(i / F)["V3"]); s_.keyframe_insert("default_value", frame=i)
star = 0.0
for sca, lim, amp in ((32.0, .040, 14.0), (75.0, .06, 4.0)):
    vo = n("TexVoronoi", Vector=rt.outputs[0], Scale=sca); b_ = n("SeparateColor", i0=vo.outputs["Color"]).outputs[0]; e = n.math("MULTIPLY", n("MapRange", Value=vo.outputs["Distance"], From_Min=lim, From_Max=lim * .25).outputs[0], n.math("MULTIPLY", n.math("POWER", b_, 5.0), amp)); star = n.math("ADD", star, e)
mw = n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=rt.outputs[0], i1=(.25, .80, .545)).outputs["Value"]; band = n.math("MULTIPLY", n("MapRange", Value=n.math("ABSOLUTE", mw), From_Min=.34, From_Max=.0).outputs[0], n.ramp(n.noise(rt.outputs[0], 5.0, 9.0), [(.42, 0.0), (.8, .06)]))
star = n.math("MULTIPLY", n.math("ADD", star, band), n.math("MULTIPLY", n.value([(0, 0), (16.5, 0), (18.4, 1.0), (27, 1.0)]), n("MapRange", Value=z, From_Min=.0, From_Max=.25).outputs[0]))
n("OutputWorld", Surface=n("AddShader", i0=n("Background", Color=base, Strength=1.0).outputs[0], i1=n("Background", Color=(.82, .9, 1.0), Strength=star).outputs[0]).outputs[0])

light("top", "AREA", (-2.5, 5, 9), (.72, .85, 1), [(0, 160), (2.5, 420), (5.5, 300), (7.5, 0)], 2.0, (0, 5, 0))
light("sun", "SUN", (-9, -12, 15), (.93, .96, 1), [(0, 0), (5.6, 0), (7.4, 4.4), (15.9, 4.4), (16, 1.3), (17.8, .1), (20, .1)], 2.0, (0, 0, 3))
light("moon", "SUN", (12, 6, 16), (.62, .76, 1), [(0, 0), (6, 0), (7.4, .7), (15.9, .7), (16, .4), (18, .85), (27, .85)], 1.0, (0, 0, 4))
light("in1", "AREA", (1.6, -2.3, 4.0), (.88, .94, 1), [(0, 0), (9, 0), (9.6, 60), (12.9, 90), (13, 210), (15.95, 210), (16, 0)], .8, (-.6, .2, 2.6)); light("tank_l", "AREA", (-2.2, -2.4, 4.0), (.85, .93, 1), [(0, 0), (12.95, 0), (13, 90), (15.95, 90), (16, 0)], .6, (-1.8, 0, 3.0)); light("in3", "AREA", (-1.4, -1.3, 9.75), (.88, .94, 1), [(0, 0), (9.6, 0), (10.2, 25), (15.95, 60), (16, 0)], .7, (.4, .5, 8.5)); light("in1b", "AREA", (2.3, 2.2, 3.6), (.8, .9, 1), [(0, 0), (12.9, 0), (13, 50), (15.95, 50), (16, 0)], .8, (0, 1, 2.9))
light("bell_fill", "AREA", (1.6, -5.2, 7.0), (.66, .80, 1), [(0, 0), (19.95, 0), (20, 95), (21.6, 95), (22.6, 20), (27, 0)], 1.2, (0, -1.6, 5.8)); light("arm_fill", "AREA", (3.5, -5, 13.5), (.7, .82, 1), [(0, 0), (12, 0), (12.5, 40), (15.9, 40), (16, 90), (19.9, 90), (20, 20), (27, 20)], 1.5, C)
for i, s in enumerate(S.STOREYS):
    zz = (s["floor"] + s["col"] * .72) * K
    light(f"glow{i}", "POINT", (0, -.55 if i else -1.2, zz), WARM, lamp_keys(i, (190, 130, 90)[i]), .25)
    r = S.ROOFS[i]
    for sd in range(4): p = rp(r, sd, -(r["half_out"] - 120), r["half_out"] - 120, -450) * K; light(f"lan{i}{sd}", "POINT", p, WARM, lamp_keys(i, 26), .12).data.use_shadow = False

# ---------- 摄影机 ----------
SHOTS = [  # (起, 止, [(t, 位置, 目标, 焦距)], 光圈或 None)
    (0, 13, [(0, (0, 2.8, 1.15), (0, 2.8, 0), 32), (.7, (0, 2.85, 1.35), (0, 2.85, 0), 32), (2.6, (0, 6.1, 20.5), (0, 6.15, 0), 30), (3.2, (0, 5.4, 21), (0, 6.0, 0), 30), (4.3, (0, -13, 17.5), (0, 1.5, 4.9), 29), (5.4, (1.5, -21.5, 8.6), (0, 0, 6.1), 31), (6.0, (3.2, -15.5, 4.8), (0, -.5, 3.4), 32), (6.6, (6, -10.8, 3.0), (0, -.8, 1.3), 32), (7.4, (8.6, -9.8, 4.6), (0, 0, 3.9), 30), (8.2, (7.6, -8.4, 5.4), (.6, -.8, 4.6), 32), (8.9, (5.0, -6.3, 4.1), (2.3, -2.6, 3.95), 36), (9.7, (1.6, -7.2, 3.5), (0, 0, 2.95), 33), (10.4, (-2.2, -9.2, 5.2), (0, 0, 4.4), 30), (11.1, (-6.5, -11.4, 8.6), (0, 0, 6.3), 30), (11.9, (-7.2, -11.6, 11.0), (0, 0, 7.4), 30), (12.6, (-3.6, -5.8, 12.9), (0, 0, 11.4), 32), (13, (-3.0, -5.2, 12.9), (0, 0, 11.6), 32)], None),
    (13, 14.12, [(13, (-1.25, -1.75, 3.42), (-1.62, 0, 2.98), 29), (14.12, (-1.0, -1.7, 3.36), (-1.55, 0, 2.9), 29)], 4.0),
    (14.12, 15.12, [(14.12, (1.45, 1.75, 3.45), (0, .92, 2.93), 38), (15.12, (1.25, 1.95, 3.5), (0, .95, 2.95), 38)], 4.0),
    (15.12, 16, [(15.12, (-1.35, -.55, 9.3), (.30, .72, 8.60), 27), (16, (-1.25, -.75, 9.38), (.32, .70, 8.60), 27)], 5.6),
    (16, 20, [(16, (-3.0, -3.9, 11.05), (0, 0, 12.0), 33), (18, (-3.35, -3.5, 11.0), (0, 0, 12.05), 32), (20, (-3.7, -3.0, 11.0), (0, 0, 12.1), 31)], None),
    (20, 27.1, [(20, (.75, -6.9, 6.35), (-.05, -1.6, 5.85), 40), (21.6, (.6, -6.2, 6.25), (-.05, -1.6, 5.85), 40), (22.4, (3.2, -13, 6.6), (0, 0, 6.2), 34), (23.3, (8.4, -20, 8.2), (0, 0, 6.2), 31), (24.4, (11.6, -24, 8.4), (0, 0, 6.3), 31), (27.1, (13, -26.5, 9.0), (0, 0, 6.7), 31)], None)]
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = "QUATERNION"; cd.clip_start = .03; cd.clip_end = 1500


def spline(keys, t):
    """非均匀 Hermite 插值，切线取相邻段平均并限幅，避免过冲。"""
    vals = [[*p, *q, l] for _, p, q, l in keys]; T = [k[0] for k in keys]; i = max(0, min(len(T) - 2, next((j - 1 for j, x in enumerate(T) if x > t), len(T) - 2))); h = T[i + 1] - T[i]; u = (t - T[i]) / h; out = []
    for c in range(7):
        sl = [(vals[j + 1][c] - vals[j][c]) / (T[j + 1] - T[j]) for j in range(len(T) - 1)]
        tan = lambda j: 0 if j in (0, len(T) - 1) or sl[j - 1] * sl[j] <= 0 else 2 * sl[j - 1] * sl[j] / (sl[j - 1] + sl[j])
        a, b = vals[i][c], vals[i + 1][c]; out.append((2 * u ** 3 - 3 * u * u + 1) * a + (u ** 3 - 2 * u * u + u) * h * tan(i) + (3 * u * u - 2 * u ** 3) * b + (u ** 3 - u * u) * h * tan(i + 1))
    return Vector(out[:3]), Vector(out[3:6]), out[6]


prev = None
for i in range(int(S.T_TOTAL * F) + 1):
    t = i / F; a, b, keys, fst = next(q for q in SHOTS if q[0] <= t + 1e-6 < q[1]); p, q, l = spline(keys, min(t, keys[-1][0])); fw = (q - p).normalized(); rgt = fw.cross(Vector((0, 0, 1)))
    rgt = Vector((1, 0, 0)) if rgt.length < 1e-3 else rgt.normalized(); up = rgt.cross(fw); qt = Matrix((rgt, up, -fw)).transposed().to_quaternion()
    if prev and prev.dot(qt) < 0: qt.negate()
    prev = qt.copy(); cam.location = p; cam.rotation_quaternion = qt; cd.lens = l; cd.dof.use_dof = fst is not None; cd.dof.focus_distance = (q - p).length; cd.dof.aperture_fstop = fst or 8
    for o, k in ((cam, "location"), (cam, "rotation_quaternion"), (cd, "lens"), (cd.dof, "use_dof"), (cd.dof, "focus_distance"), (cd.dof, "aperture_fstop")): o.keyframe_insert(k, frame=i)

# ---------- 渲染 ----------
sc.frame_start, sc.frame_end = 0, int(S.T_TOTAL * F) - 1; sc.render.fps = F; sc.render.engine = A.engine
if A.engine == "CYCLES":
    cy = sc.cycles; cy.samples = A.samples; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.max_bounces = 5; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 3; sc.render.use_persistent_data = True; pf = bpy.context.preferences.addons["cycles"].preferences
    for kd in ("OPTIX", "CUDA", "METAL"):
        try: pf.compute_device_type = kd; pf.get_devices()
        except TypeError: continue
        if any(d.type == kd for d in pf.devices):
            for d in pf.devices: d.use = d.type == kd
            cy.device = "GPU"; print("DEVICE", kd); break
else:
    ev = sc.eevee; ev.taa_render_samples = A.samples; ev.use_raytracing = True; ev.use_shadows = True; ev.shadow_pool_size = "1024"
sc.render.resolution_x, sc.render.resolution_y = A.width, A.height; sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
os.makedirs(os.path.join(HERE, "build"), exist_ok=True); json.dump(sorted(events), open(os.path.join(HERE, "build", "events.json"), "w"))
print("SCENE", len(bpy.data.objects), "objects", len(events), "pieces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces", round(time.time() - T0, 1), "s", flush=True)
if A.check:
    from mathutils.bvhtree import BVHTree
    sc.frame_set(int(12.95 * F)); dg = bpy.context.evaluated_depsgraph_get(); tr = {}
    for o, stg in pieces: tr[o.name] = (BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), stg)
    allow = {frozenset(x) for x in (("axle", "bearing0"), ("axle", "bearing1"), ("axle", "pinion1"), ("天柱", "crown"), ("天柱", "pin2"), ("中间轴", "gear2"), ("中间轴", "pin3"), ("天轮轴", "gear3"), ("天轮轴", "arm_base"), ("arm_base", "arm_out"), ("arm_out", "arm_in"), ("arm_base", "arm_in"), ("天轮轴", "terrace"), ("arm_base", "terrace"), ("天轮轴", "arm_in"))}; names = list(tr); hits = {}
    mach = [x for x in names if tr[x][1] in ("machine", "armillary")]
    for i, a_ in enumerate(mach):
        for b_ in names:
            if b_ == a_ or (b_ in mach and mach.index(b_) < i) or frozenset((a_, b_)) in allow or (a_.startswith("sector") and b_.startswith(("sector", "axle"))) or (a_ == "axle" and b_.startswith("sector")) or b_ == "base2": continue  # base2 只是落在台面上
            h = tr[a_][0].overlap(tr[b_][0])
            if h: hits[f"{a_} × {b_}"] = len(h)
    print("CHECK 传动构件穿插:", hits or "无")
if A.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.save), compress=True)
os.makedirs(A.out, exist_ok=True); fl = []
for part in [p for p in A.frames.split(",") if p]:
    a, _, b = part.partition("-"); fl += list(range(int(a), int(b or a) + 1, A.step))
for i in fl:
    p = os.path.abspath(os.path.join(A.out, f"{i:04d}.png"))
    if os.path.exists(p) and os.path.getsize(p) > 1000: continue
    t = time.time(); sc.frame_set(i); sc.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("FRAME", i, round(time.time() - t, 2), flush=True)
