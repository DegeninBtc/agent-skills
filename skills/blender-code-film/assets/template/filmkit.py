"""Blender 端通用工具：命令行约定、材质、装配动画、镜头、续渲、检查。在 film.py 里 import。

命令行: blender -b --factory-startup --python-exit-code 1 -P film.py -- 输出目录 帧范围 宽 高 采样 [check]
帧范围: "0-161,200,10-90:2"；"events" 表示只写事件表、不渲染。
"""
import json, math, os, sys, time
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
smooth = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))
ramp = lambda t, a, b: smooth((t - a) / (b - a))
lerp = lambda a, b, u: a + (b - a) * u


def parse():
    out, fr, w, h, smp, *opt = sys.argv[sys.argv.index("--") + 1:]
    return os.path.abspath(out), fr, int(w), int(h), int(smp), opt


def scene(w, h, samples, fps, look="AgX - Medium High Contrast", shutter=.28):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; r = s.render; r.engine = "BLENDER_EEVEE"; r.fps = fps; r.resolution_x, r.resolution_y = w, h
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
    e = s.eevee; e.taa_render_samples = samples; e.use_raytracing = True; r.use_motion_blur = True; r.motion_blur_shutter = shutter; e.motion_blur_steps = 1
    s.view_settings.view_transform = "AgX"; s.view_settings.look = look
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); s.collection.objects.link(cam); s.camera = cam; cam.rotation_mode = "QUATERNION"; cd.clip_end = 3000
    return s, cam


def material(name, color, rough=.5, metal=0.0, coat=0.0, emit=0.0, noise=0.0, scale=6.0, bump=0.0):
    """带噪声变化的 Principled。noise 控制颜色深浅变化；完全均匀的颜色一眼就是塑料感。"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    c = (*color, 1); b.inputs["Base Color"].default_value = c
    if noise or bump:
        g = t.nodes.new("ShaderNodeTexCoord"); n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6; t.links.new(g.outputs["Object"], n.inputs["Vector"])
        if noise:
            r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
            r.color_ramp.elements[0].color = (*[x * (1 - noise) for x in color], 1); r.color_ramp.elements[1].color = (*[min(1, x * (1 + noise)) for x in color], 1); t.links.new(n.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], b.inputs["Base Color"])
        if bump: p = t.nodes.new("ShaderNodeBump"); p.inputs["Strength"].default_value = bump; p.inputs["Distance"].default_value = .02; t.links.new(n.outputs["Fac"], p.inputs["Height"]); t.links.new(p.outputs["Normal"], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    return m


def mesh(name, verts, faces, mat, smooth_=False, bevel=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth_: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if bevel: b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    return o


def box(name, size, loc, mat, bevel=.012):
    x, y, z = (s / 2 for s in size); v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, bevel=bevel); o.location = loc; return o


def lathe(name, profile, loc, mat, seg=32):
    """profile: [(半径, 高度), ...] 自下而上。"""
    v = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for r, z in profile for k in range(seg)]; n = len(profile)
    f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    o = mesh(name, v, f, mat, True); o.location = loc; return o


def area(loc, to, energy, color, size):
    d = bpy.data.lights.new("area", "AREA"); d.energy = energy; d.color = color; d.size = size; o = bpy.data.objects.new("area", d); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); return o


class Assembly:
    """构件沿各自方向落位。落位时刻自动成为声音事件，所以音画不会各算各的。"""
    def __init__(self): self.p = []
    def add(self, o, t0, dur, off, sound=None): self.p.append((o, t0, t0 + dur, Vector(off), o.location.copy(), sound)); return o
    def state(self, t):
        for o, a, b, off, end, _ in self.p: o.hide_render = t < a; o.location = end + off * (1 - min(1, max(0, (t - a) / (b - a)))) ** 1.7
    def events(self, extra=()):
        ev = {}
        for _, _, b, _, _, s in self.p:
            if s: ev[round(b, 4), s] = ev.get((round(b, 4), s), 0) + 1
        for t, s in extra: ev[t, s] = 1
        return sorted((t, s, n) for (t, s), n in ev.items())


class Path:
    """keys: [(t, 机位, 注视点, 焦距mm), ...]；时间不等距的 Hermite 插值，首尾静止。"""
    def __init__(self, keys): self.k = [(t, [*p, *q, f]) for t, p, q, f in keys]
    def at(self, t):
        k = self.k
        if t <= k[0][0]: v = k[0][1]
        elif t >= k[-1][0]: v = k[-1][1]
        else:
            i = max(j for j in range(len(k) - 1) if k[j][0] <= t); (a, x), (b, y) = k[i], k[i + 1]; h = b - a; u = (t - a) / h
            m = lambda j: [0] * 7 if j in (0, len(k) - 1) else [(q - p) / (k[j + 1][0] - k[j - 1][0]) for p, q in zip(k[j - 1][1], k[j + 1][1])]
            v = [(2 * u**3 - 3 * u**2 + 1) * p + (u**3 - 2 * u**2 + u) * h * c + (3 * u**2 - 2 * u**3) * q + (u**3 - u**2) * h * d for p, q, c, d in zip(x, y, m(i), m(i + 1))]
        return Vector(v[:3]), Vector(v[3:6]), v[6]
    def apply(self, cam, t, fstop=0): p, q, f = self.at(t); cam.location = p; cam.rotation_quaternion = (q - p).to_track_quat("-Z", "Y"); cam.data.lens = f; cam.data.dof.use_dof = bool(fstop); cam.data.dof.aperture_fstop = fstop or 8; cam.data.dof.focus_distance = max(.2, (q - p).length)


def frames(fr):
    out = []
    for part in [p for p in fr.split(",") if p[:1].isdigit()]: r, _, st = part.partition(":"); a, _, b = r.partition("-"); out += range(int(a), int(b or a) + 1, int(st or 1))
    return out


def render(out, fr, fps, cam, path, state, fstop=0):
    """逐帧渲染：已有的帧跳过；先写临时文件再改名，中断不会留下半张图。运动模糊只作用于镜头。"""
    s = bpy.context.scene; os.makedirs(out, exist_ok=True)
    for i in frames(fr):
        p = os.path.join(out, f"{i:04d}.png")
        if os.path.exists(p): continue
        t = time.time(); cam.animation_data_clear(); cam.data.animation_data_clear(); q0 = None
        for j in (i - 1, i, i + 1):
            path.apply(cam, max(0, j / fps), fstop); q = cam.rotation_quaternion.copy()
            if q0 and q0.dot(q) < 0: q.negate(); cam.rotation_quaternion = q
            q0 = q; cam.keyframe_insert("location", frame=j); cam.keyframe_insert("rotation_quaternion", frame=j); cam.data.keyframe_insert("lens", frame=j)
        s.frame_set(i); state(i / fps); s.render.filepath = p + ".tmp.png"; bpy.ops.render.render(write_still=True); os.replace(p + ".tmp.png", p); print("FRAME", i, round(time.time() - t, 2), flush=True)


def tree(o):
    d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = d.to_mesh(); m = o.matrix_world; b = BVHTree.FromPolygons([m @ v.co for v in me.vertices], [p.vertices for p in me.polygons]); d.to_mesh_clear(); return b


def check(path, state, fps, n, pairs=(), clearance=.3, ignore=()):
    """镜头净空：逐帧量镜头到可见构件的最近距离。pairs: [(说明, 物体组A, 物体组B, [时刻...]), ...] 查相交。
    本来就插在一起的构件(榫卯、柱脚)不要放进同一对，否则满屏误报。"""
    obs = [o for o in bpy.data.objects if o.type == "MESH" and o not in ignore]; low = {}
    for i in range(0, n, 2):
        state(i / fps); bpy.context.view_layer.update(); c = path.at(i / fps)[0]
        for o in obs:
            if o.hide_render: continue
            bb = [o.matrix_world @ Vector(v) for v in o.bound_box]; mid = sum(bb, Vector()) / 8
            if (c - mid).length - max((b - mid).length for b in bb) > clearance: continue
            h = tree(o).find_nearest(c, clearance)
            if h[0] is not None and h[3] < low.get(o.name, (9,))[0]: low[o.name] = (round(h[3], 2), i)
    print(f"CHECK 镜头 {clearance} m 内的构件:", sorted((v, k) for k, v in low.items())[:8] or "无", flush=True)
    for why, A, B, ts in pairs:
        hit = {}
        for t in ts:
            state(t); bpy.context.view_layer.update(); tb = [(b, tree(b)) for b in B]
            for a in A:
                ta = tree(a)
                for b, q in tb:
                    if a is not b and ta.overlap(q): hit.setdefault(f"{a.name} × {b.name}", t)
        print(f"CHECK {why}:", hit or "无", flush=True)


def main(out, fr, opt, fps, n, cam, path, state, events, pairs=(), fstop=0, clearance=.3, ignore=()):
    if fr == "events" or "check" in opt: os.makedirs(os.path.join(HERE, "build"), exist_ok=True); json.dump(events, open(os.path.join(HERE, "build", "events.json"), "w"), ensure_ascii=False); print("EVENTS", len(events), flush=True)
    if "check" in opt: check(path, state, fps, n, pairs, clearance, ignore)
    render(out, fr, fps, cam, path, state, fstop)
