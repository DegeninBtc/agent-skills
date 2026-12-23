# ================= 夕阳湖心岛（由 art.py 执行） =================
SUN = Vector((-.70, .71, .115)).normalized(); DRV = {}; n = WN
def drv(n, name, v=0.0):                                                         # 逐帧驱动的数值；缺省值就是结尾静帧的状态
    q = n("Value").outputs[0]; q.default_value = v; DRV.setdefault(name, []).append(q); return q
def sunv(n): return n("CombineXYZ", i0=drv(n, "sx", SUN.x), i1=drv(n, "sy", SUN.y), i2=drv(n, "sz", SUN.z)).outputs[0]
dr = n("TexCoord").outputs["Generated"]; x, y, z = n("SeparateXYZ", i0=dr).outputs
s_ = n("VectorMath", {"operation": "DOT_PRODUCT"}, i0=dr, i1=sunv(n)).outputs["Value"]; near = n("MapRange", Value=s_, From_Min=-.2, From_Max=1.0).outputs[0]
warm = n.ramp(z, [(0.0, (1.0, .40, .13)), (.08, (.92, .36, .17)), (.22, (.55, .26, .25)), (.42, (.13, .115, .27)), (.75, (.035, .06, .19))]); cool = n.ramp(z, [(0.0, (.62, .30, .24)), (.10, (.46, .25, .28)), (.26, (.13, .115, .27)), (.6, (.035, .055, .18))]); day = drv(n, "day"); base = n.mix(day, n.mix(near, cool, warm), n.ramp(z, [(0.0, (.60, .66, .70)), (.16, (.30, .44, .62)), (.6, (.065, .165, .42))]))
zz = n.math("ADD", n.math("MAXIMUM", z, 0.0), .085); pc = n("CombineXYZ", i0=n.math("DIVIDE", x, zz), i1=n.math("MULTIPLY", n.math("DIVIDE", y, zz), 1.7), i2=4.2).outputs[0]; pc = n("VectorMath", {"operation": "ADD"}, i0=pc, i1=n("CombineXYZ", i0=drv(n, "cx"), i1=drv(n, "cy"), i2=drv(n, "cz")).outputs[0]).outputs[0]
def cl(off, sc_, det): return n.noise(n("VectorMath", {"operation": "ADD"}, i0=pc, i1=off).outputs[0], sc_, det, .45)
c1, c1b = cl((0, 0, 0), .55, 12.0), cl((-.22, .22, 0), .55, 12.0); cov = n.ramp(c1, [(.48, 0.0), (.57, .95)]); lit = n("MapRange", Value=n.math("SUBTRACT", c1, c1b), From_Min=-.05, From_Max=.09).outputs[0]
cc = n.mix(lit, n.mix(day, n.mix(near, (.085, .055, .125), (.17, .065, .085)), (.36, .42, .52)), n.mix(day, n.mix(near, (.72, .26, .20), (1.5, .50, .15)), (1.15, 1.10, 1.02))); fine = n.ramp(cl((9, 3, 5), 1.7, 10.0), [(.52, 0.0), (.74, .5)]); sky = n.mix(cov, n.mix(fine, base, n.mix(day, n.mix(near, (.74, .38, .34), (1.3, .60, .30)), (.95, .95, .95))), cc)
halo = n.math("ADD", n.math("MULTIPLY", n.math("POWER", n.math("MAXIMUM", s_, 0.0), 300.0), 1.2), n.math("MULTIPLY", n.math("POWER", n.math("MAXIMUM", s_, 0.0), 18.0), .26)); disc = n("MapRange", Value=s_, From_Min=.99968, From_Max=.99978).outputs[0]
n("OutputWorld", Surface=n("AddShader", i0=n("Background", Color=sky, Strength=n.math("MULTIPLY", drv(n, "lk", 1.0), .82)).outputs[0], i1=n("Background", Color=(1, .66, .32), Strength=n.math("MULTIPLY", drv(n, "lk", 1.0), n.math("ADD", halo, n.math("MULTIPLY", disc, 30.0)))).outputs[0]).outputs[0])
WZ = -.62                                                                        # 水面
n = mat("lake"); p = n("NewGeometry").outputs["Position"]; st = n("VectorMath", {"operation": "MULTIPLY"}, i0=p, i1=(1.0, 1.35, 1.0)).outputs[0]; st = n("VectorMath", {"operation": "ADD"}, i0=st, i1=n("CombineXYZ", i0=drv(n, "wx"), i1=0.0, i2=drv(n, "wz")).outputs[0]).outputs[0]; h_ = n.math("ADD", n.math("MULTIPLY", n.noise(st, .55, 3.0, .7), 1.0), n.math("ADD", n.math("MULTIPLY", n.noise(st, 2.6, 5.0, .9), .22), n.math("MULTIPLY", n.noise(st, 11.0, 3.0), .035)))
hgt = n("SeparateXYZ", i0=p).outputs[2]; crest = n("MapRange", Value=hgt, From_Min=WZ - .12, From_Max=WZ + .22).outputs[0]; rr = n("VectorMath", {"operation": "LENGTH"}, i0=p).outputs["Value"]
foam = n.math("MULTIPLY", n("MapRange", Value=n.math("ADD", rr, n.math("MULTIPLY", n.noise(p, 1.1, 5.0), 3.2)), From_Min=9.6, From_Max=8.3).outputs[0], n.ramp(n.noise(p, 5.0, 8.0, 1.2), [(.50, 0.0), (.60, .75)]))
b = n("BsdfPrincipled", Base_Color=n.mix(foam, n.mix(crest, (.004, .018, .026), (.018, .075, .080)), (.70, .58, .50)), Roughness=n.math("ADD", .055, n.math("MULTIPLY", foam, .6)), IOR=1.33, Normal=n("Bump", Strength=.55, Distance=.16, Height=h_).outputs[0]).outputs[0]; M["lake"] = n.end(b)
me = bpy.data.meshes.new("ocean"); me.materials.append(M["lake"]); o = obj("ocean", me, (0, 0, WZ)); oc = o.modifiers.new("oc", "OCEAN")
for k_, v_ in dict(geometry_mode="GENERATE", resolution=14, viewport_resolution=14, spatial_size=46, size=1.0, repeat_x=7, repeat_y=7, wave_scale=.62, wave_scale_min=.02, choppiness=1.15, wind_velocity=7.5, wave_alignment=.35, wave_direction=.6, depth=60, random_seed=5, time=3.2).items(): setattr(oc, k_, v_)
bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); ev_o = o.evaluated_get(dg_); bb = [Vector(c) for c in ev_o.bound_box]; mid = sum(bb, Vector()) / 8; o.location = (-mid.x, -mid.y + 60, WZ); print("OCEAN", [round(v, 1) for v in (max(c.x for c in bb) - min(c.x for c in bb), max(c.z for c in bb), min(c.z for c in bb))]); 
obj("lakefar", Acc().box(0, 0, WZ * 1000 - 230, 6000000, 6000000, 20).mesh("lakefar", "lake"))

# 岛：叠石驳岸、铺地、临水踏步与小码头
rockm = stone2("rock", (.020, .018, .018), (.120, .102, .088)); M["rock"].node_tree.nodes["Bump"].inputs["Distance"].default_value = .05; M["rock"].node_tree.nodes["Bump"].inputs["Strength"].default_value = .9; grass = mat("grass"); p = grass("NewGeometry").outputs["Position"]; M["grass"] = grass.end(P_(grass, Base_Color=grass.ramp(grass.noise(p, 2.5, 8.0), [(.35, (.020, .030, .010)), (.65, (.085, .080, .026))]), Roughness=1.0, Normal=grass("Bump", Strength=1.0, Distance=.08, Height=grass.noise(p, 9.0, 6.0)).outputs[0]))
V, Fc = [], []; na, nr = 160, 26
for j in range(nr + 1):
    for i in range(na):
        a = 2 * math.pi * i / na; e = Vector((math.cos(a), math.sin(a), 0)); lim = 7.9 + 1.0 * noise.noise(e * 1.7 + Vector((4, 0, 0))) + .5 * noise.noise(e * 5) + (1.2 if math.sin(a) > .3 else 0); u = j / nr; r_ = lim * u; V.append((r_ * e.x, r_ * e.y, -.03 - 1.0 * max(0, (u - .84) / .16) ** 1.6 + .12 * noise.noise(Vector((r_ * e.x, r_ * e.y, 2)) * .8) * min(1, max(0, (r_ - 4.9)))))
Fc = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nr) for i in range(na)]; obj("isle", mesh("isle", V, Fc, "grass", True))
def rock(seed, r_, sq=.62):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0); o_ = Vector((seed * 3.1, seed * 1.7, 5))
    for v in bm.verts:
        d_ = v.co.normalized(); c = max(abs(d_.x), abs(d_.y), abs(d_.z)); f_ = 1 + .34 * noise.noise(d_ * 1.3 + o_) - .34 * abs(noise.noise(d_ * 1.9 + o_)) - .10 * abs(noise.noise(d_ * 4.6 + o_)) + .025 * noise.noise(d_ * 12 + o_); v.co = Vector((d_.x, d_.y, d_.z * sq)) * f_ * r_ * (.78 + .22 / c)
    me = bpy.data.meshes.new("rock"); bm.to_mesh(me); bm.free(); me.materials.append(M["rock"]); me.shade_smooth(); return me
rocks = [rock(i, 1.0) for i in range(9)]
for i in range(74):
    a = 2 * math.pi * i / 74 + R.uniform(-.05, .05)
    if abs(math.degrees(a) - 270) < 9: continue
    e = Vector((math.cos(a), math.sin(a), 0)); lim = 7.9 + 1.0 * noise.noise(e * 1.7 + Vector((4, 0, 0))) + .5 * noise.noise(e * 5) + (1.2 if e.y > .3 else 0); o = obj("rk", rocks[i % 9], e * (lim + R.uniform(-.35, .25)) + Vector((0, 0, WZ + R.uniform(-.1, .22))), (R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(0, 6)), scale=R.uniform(.34, .92))
for x_, y_, s__, i in ((-6.4, 2.6, 1.5, 2), (6.6, 3.4, 1.7, 5), (-7.6, -.6, 1.0, 7), (7.9, -.2, .95, 1), (-10.6, -2.4, .7, 3), (-5.7, 4.6, 1.9, 6)): obj("rk", rocks[i], (x_, y_, WZ + .25), (0, 0, i), scale=s__)
q, g = Acc(), Acc(); q.box(0, -6150, -50, 2600, 2500, 160, 0, 20)
for i in range(4): q.box(0, -7450 - i * 330, -110 - i * 150, 2300, 420, 150, 0, 16)
put("pier", q, "marble", 0, "base")
# 小舟
q = Acc(); L_ = 21; prof = []; V = []
for i in range(L_):
    u = i / (L_ - 1) * 2 - 1; w_ = 560 * (1 - abs(u) ** 2.6) + 60; z_ = 420 * abs(u) ** 2.4
    for a_ in range(9): t_ = math.pi * a_ / 8; V.append((u * 2500, -math.cos(t_) * w_, z_ + 380 - math.sin(t_) ** .7 * 420))
q.add(V, [(i * 9 + j, i * 9 + j + 1, i * 9 + 10 + j, i * 9 + 9 + j) for i in range(L_ - 1) for j in range(8)]); q.box(-300, 0, 260, 90, 1000, 40).box(900, 0, 280, 90, 940, 40)
bt = obj("boat", q.mesh("boat", "dark"), (13.2, 6.0, WZ - .02), (0, 0, math.radians(-158))); M["dark"].use_backface_culling = False
q = Acc()
for i in range(9): t_ = math.pi * i / 8; q.rod((-1100, -math.cos(t_) * 520, 330 + math.sin(t_) * 780), (500, -math.cos(t_) * 520, 330 + math.sin(t_) * 780), 24, 6)
V = [(x_, -math.cos(math.pi * i / 16) * 540, 330 + math.sin(math.pi * i / 16) * 800) for x_ in (-1150, 550) for i in range(17)]; q.add(V, [(i, i + 1, 18 + i, 17 + i) for i in range(16)]); obj("awning", q.mesh("awning", "wood"), parent=bt)
obj("blamp", Acc().lathe([(20, 0), (75, 50), (85, 110), (70, 170), (20, 210)], 16, (760, 0, 760)).mesh("blamp", "lamp1", True), parent=bt); obj("blpost", Acc().rod((820, 0, 300), (820, 0, 1050), 14, 8).rod((820, 0, 1040), (740, 0, 1040), 10, 6).mesh("blpost", "dark"), parent=bt); BOAT = bt; light("bl", "POINT", (12.5, 5.6, WZ + 1.0), WARM, [(0, 45)], .1)

# 松：弯干、层片状针叶
n = mat("pine"); r0 = n("ObjectInfo").outputs["Random"]; p = n("NewGeometry").outputs["Position"]; bs = n("BsdfPrincipled", Base_Color=n.ramp(n.noise(p, 3.0, 4.0), [(.3, (.022, .052, .022)), (.7, (.085, .125, .036))]), Roughness=.75).outputs[0]; M["pine"] = n.end(n("MixShader", i0=.4, i1=bs, i2=n("BsdfTranslucent", Color=(.30, .24, .06)).outputs[0]).outputs[0]); lacquer("bark", (.050, .028, .018), .85, 0.0)
def pine(name, loc, hh, lean, seed, sc_=1.0):
    rr_ = random.Random(seed); q = Acc(); pts = [Vector((lean * (i / 9) ** 1.5 * hh * .55 + .13 * hh * math.sin(i * .9 + seed) * (i / 9), .08 * hh * math.sin(i * 1.3 + seed * 2), hh * i / 9)) for i in range(10)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): q.rod(a * 1000, b * 1000, 190 * sc_ * (1 - i / 11), 10)
    V, F_ = [], []; pads = []
    for i in range(3, 10):
        for j in range(2 if i < 9 else 1):
            an = i * 2.4 + j * 3.1 + rr_.uniform(-.4, .4); ln = (hh * .40 * (1 - (i - 3) / 8.5) + .4) if i < 9 else .15; tip = pts[i] + Vector((math.cos(an) * ln, math.sin(an) * ln, .10 * ln + .1)); q.rod(pts[i] * 1000, (pts[i].lerp(tip, .5) + Vector((0, 0, -.06))) * 1000, 62 * sc_, 7).rod((pts[i].lerp(tip, .5) + Vector((0, 0, -.06))) * 1000, tip * 1000, 42 * sc_, 6); k3 = rr_.uniform(.36, .56); pads += [(tip, k3 * ln + .34), (pts[i].lerp(tip, .6) + Vector((rr_.gauss(0, .2), rr_.gauss(0, .2), .14)), .30 * ln + .26), (tip + Vector((rr_.gauss(0, .45), rr_.gauss(0, .45), rr_.uniform(-.12, .2))), .24 * ln + .24)]
    pads = [(c + Vector((rr_.gauss(0, .42) * rad, rr_.gauss(0, .42) * rad, rr_.gauss(0, .10) + .05)), rad * rr_.uniform(.36, .66)) for c, rad in pads for _ in range(5)]
    for c, rad in pads:
        for _ in range(int(1500 * rad ** 1.7)):
            a_, u_ = rr_.uniform(0, 6.283), math.sqrt(rr_.random()); top_z = .34 * rad * math.sqrt(max(0, 1 - u_ * u_)); p_ = c + Vector((math.cos(a_) * u_ * rad, math.sin(a_) * u_ * rad, rr_.uniform(-.06, 1) * top_z)); d_ = Vector((rr_.gauss(0, 1), rr_.gauss(0, 1), abs(rr_.gauss(.7, .6)))).normalized() * rr_.uniform(.10, .19); s2 = d_.cross(Vector((rr_.gauss(0, 1), rr_.gauss(0, 1), rr_.gauss(0, 1)))).normalized() * .019
            b_ = len(V); V += [p_ - s2, p_ + s2, p_ + d_ + s2 * .3, p_ + d_ - s2 * .3]; F_.append((b_, b_ + 1, b_ + 2, b_ + 3))
    t_ = obj(name, q.mesh(name, "bark", True), loc); m2 = bpy.data.meshes.new("needles"); m2.from_pydata(V, [], F_); m2.materials.append(M["pine"]); obj("needles", m2, parent=t_); return t_
pine("pine0", (6.6, 5.0, .0), 6.3, .95, 3); pine("pine1", (-6.2, 4.4, .0), 4.6, -.8, 8, .85)

# 远山与水雾
for L_, (rad, hh, col, seed) in enumerate(((210, 11, (.075, .040, .070), 5), (300, 24, (.165, .080, .105), 9), (420, 40, (.33, .155, .150), 31))):
    V, F_ = [], []; m_ = 900
    for i in range(m_ + 1):
        a_ = 2 * math.pi * i / m_; e_ = Vector((math.cos(a_) * 2.6 + seed, math.sin(a_) * 2.6, L_ * 9)); hg = hh * max(.02, .30 + 1.05 * sum((noise.noise(e_ * 2 ** k) if k < 2 else abs(noise.noise(e_ * 2 ** k)) - .2) * .5 ** k for k in range(8))); V += [(rad * math.cos(a_), rad * math.sin(a_), WZ - 1), (rad * math.cos(a_), rad * math.sin(a_), hg)]
        if i: F_.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    r_ = mat(f"rid{L_}"); pz_ = r_("NewGeometry").outputs["Position"]; zf = r_("MapRange", Value=n.math("ADD", 0, 0) if 0 else r_("SeparateXYZ", i0=pz_).outputs[2], From_Min=0.0, From_Max=float(hh) * .6).outputs[0]; dsun = r_("MapRange", Value=r_("VectorMath", {"operation": "DOT_PRODUCT"}, i0=r_("VectorMath", {"operation": "NORMALIZE"}, i0=pz_).outputs[0], i1=sunv(r_)).outputs["Value"], From_Min=-.1, From_Max=1.0).outputs[0]
    rd = drv(r_, "day"); mist_ = r_.mix(rd, r_.mix(dsun, (.46, .25, .24), (.98, .46, .22)), (.55, .61, .66)); M[f"rid{L_}"] = r_.end(r_("Emission", Color=r_.mix(zf, mist_, r_.mix(rd, r_.mix(dsun, col, tuple(min(1, v * 1.7) for v in col)), (.13 + .10 * L_, .19 + .10 * L_, .24 + .10 * L_))), Strength=r_.math("MULTIPLY", drv(r_, "lk", 1.0), .80)).outputs[0]); obj(f"rid{L_}", mesh(f"rid{L_}", V, F_, f"rid{L_}"))
for j, (yy_, h2, dens) in enumerate(((46, 5.5, .34), (95, 9.0, .5), (165, 13, .6))):
    n = mat(f"fog{j}"); n.o.surface_render_method = "BLENDED"; p = n("NewGeometry").outputs["Position"]; zz = n("SeparateXYZ", i0=p).outputs[2]; f = n.math("MULTIPLY", n.ramp(n.noise(n("VectorMath", {"operation": "MULTIPLY"}, i0=p, i1=(.035, .035, .16)).outputs[0], 1.0, 6.0, .5), [(.36, 0.0), (.66, dens)]), n.math("POWER", n("MapRange", Value=zz, From_Min=float(h2), From_Max=WZ).outputs[0], 1.6))
    M[f"fog{j}"] = n.end(n("MixShader", i0=f, i1=n("BsdfTransparent").outputs[0], i2=n("Emission", Color=n.mix(drv(n, "day"), (.80, .40, .26), (.62, .67, .71)), Strength=n.math("MULTIPLY", drv(n, "lk", 1.0), .85)).outputs[0]).outputs[0]); obj(f"fog{j}", mesh(f"fog{j}", [(-400, yy_, WZ - .4), (400, yy_, WZ - .4), (400, yy_, h2), (-400, yy_, h2)], [(0, 1, 2, 3)], f"fog{j}")).visible_shadow = False
V = []; F_ = []                                                                  # 归雁
for i in range(11):
    sg = -1 if i % 2 else 1; k_ = (i + 1) // 2; c = Vector((-17.5 + sg * k_ * 1.7 - k_ * .9, 34, 19.5 + k_ * .55 * (1 if sg > 0 else .45))); fl_ = .25 + .35 * math.sin(i * 1.9); b_ = len(V); V += [tuple(c + Vector(v) * .75) for v in ((-.42, 0, 0), (.42, 0, .02), (.0, .05, -.05), (-.95, .1, fl_ * .9), (-.55, .1, fl_ * .62 + .06), (.95, .1, fl_ * .9), (.55, .1, fl_ * .62 + .06), (0, 0, .09))]; F_ += [(b_, b_ + 2, b_ + 1, b_ + 7), (b_ + 7, b_ + 4, b_ + 3, b_ + 2), (b_ + 7, b_ + 6, b_ + 5, b_ + 2)]
n = mat("bird"); M["bird"] = n.end(n("Emission", Color=(.050, .028, .036), Strength=1.0).outputs[0]); BIRDS = obj("birds", mesh("birds", V, F_, "bird")); BIRD0 = np.array([tuple(v) for v in V]).reshape(-1, 8, 3)

OCEAN = oc; LS1 = light("S1", "SUN", SUN * 30, (1, .44, .15), [(0, 8.5)], .8, (0, 0, 0)); LS2 = light("S2", "SUN", (-15, -22, 7), (1, .64, .40), [(0, 2.3)], 6.0, (0, 0, 3)); LS3 = light("S3", "SUN", (18, -10, 16), (.50, .52, .95), [(0, .75)], 12.0, (0, 0, 3))
for o in D:                                                                      # 灯火：傍晚亮度
    if o.type == "LIGHT" and o.name.startswith(("glow", "lan")): o.data.animation_data_clear(); o.data.energy = (60 if o.name == "glow0" else 150) if o.name.startswith("glow") else 34
look((7.8, -24.2, 2.5), (2.15, 0, 5.25), 29.0)
