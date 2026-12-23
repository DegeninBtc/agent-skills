"""由 tower_spec 推导的二维视图。每个图元是 (图层, 点列, 是否闭合)，单位为真实 mm。"""
import math
import tower_spec as S


class View(list):
    def poly(self, layer, pts, closed=False): self.append((layer, [tuple(map(float, p)) for p in pts], closed))
    def line(self, layer, x1, y1, x2, y2): self.poly(layer, [(x1, y1), (x2, y2)])
    def rect(self, layer, x1, y1, x2, y2): self.poly(layer, [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], True)
    def circle(self, layer, x, y, r, n=96): self.poly(layer, [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], True)
    def ellipse(self, layer, x, y, a, b, rot=0, n=72):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = []
        for i in range(n):
            u, v = a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n); P.append((x + u * c - v * s, y + u * s + v * c))
        self.poly(layer, P, True)


def gear(v, layer, x, y, z, m, phase=0.0):
    """梯形齿外形（示意渐开线齿），齿顶 +m，齿根 -1.25m。"""
    r, P = z * m / 2, []
    for i in range(z):
        for f, rr in ((-.30, r - 1.25 * m), (-.14, r + m), (.14, r + m), (.30, r - 1.25 * m)):
            a = 2 * math.pi * (i + f) / z + phase; P.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    v.poly(layer, P, True)


def wheel(v, layer="MECH"):
    w = S.WHEEL; x, z = w["x"], w["z"]
    for r in (w["rim"], w["rim"] - 70, 150, 60): v.circle(layer, x, z, r)
    for i in range(w["scoops"]):
        a = 2 * math.pi * i / w["scoops"]; c, s = math.cos(a), math.sin(a)
        if i % 3 == 0: v.line(layer, x + 150 * c, z + 150 * s, x + (w["rim"] - 70) * c, z + (w["rim"] - 70) * s)
        P = [(w["rim"], -.045), (w["r"], -.05), (w["r"] - 30, .055), (w["rim"], .035)]
        v.poly(layer, [(x + r * math.cos(a + d), z + r * math.sin(a + d)) for r, d in P])


def armillary(v, x=0):
    A = S.ARMILLARY; z, r = A["z"], A["r"]; top = S.TERRACE_Z + A["pedestal"]
    v.poly("MECH", [(x - 330, S.TERRACE_Z), (x - 230, top), (x + 230, top), (x + 330, S.TERRACE_Z)])
    for q in (r, r - 45): v.circle("MECH", x, z, q)
    v.ellipse("MECH", x, z, r, r * .22); tilt = S.ARMILLARY["latitude"]
    v.ellipse("MECH", x, z, r * .86, r * .25, tilt - 90); v.ellipse("MECH", x, z, r * .84, r * .42, tilt - 66)
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); v.line("CENTER", x - r * 1.15 * c, z - r * 1.15 * s, x + r * 1.15 * c, z + r * 1.15 * s)
    for sx in (-1, 1): v.poly("MECH", [(x + sx * 210, top), (x + sx * 330, z - r * .55), (x + sx * r * .74, z - r * .68)])
    v.line("MECH", x, top, x, z - r)


def dougong(v, x, z, k, side=False, layer="WOOD", corner=0):
    """corner=±1 为转角铺作，朝 45 度，按投影宽度绘制。"""
    for _, cx, cy, bz, lx, ly, h in S.DOUGONG:
        c, l = (cy, ly) if side else (cx, lx)
        if corner: c, l = (corner * cy + cx) * .70711, (lx + ly) * .70711
        v.rect(layer, x + (c - l / 2) * k, z + bz * k, x + (c + l / 2) * k, z + (bz + h) * k)


def front(section=False):
    """正立面；section=True 为过中轴的 x-z 剖面（向 +y 看）。"""
    v = View(); B, H = S.BASE_HALF, S.BASE_H; cut = "CUT" if section else "STONE"
    v.rect(cut, -B, 0, B, H); v.line("CUT", -B - 900, 0, B + 900, 0)
    if section:
        for i in range(-12, 12): v.line("HATCH", i * 290, 60, i * 290 + 260, H - 60)
    else:
        v.rect("STONE", -B, H - 130, B, H); w = S.STEP_W / 2
        for i in range(S.STEP_N): v.rect("STONE", -w, 0, w, H * (S.STEP_N - i) / S.STEP_N)
    for k, (s, r) in enumerate(zip(S.STOREYS, S.ROOFS)):
        f, a = s["floor"], s["a"]; top = f + s["col"]; q = s["r"]
        if k: v.rect(cut if section else "WOOD", -a - 250, f - S.FLOOR_T, a + 250, f)
        for x in ((-a, a) if section else (-a, -s["b"], s["b"], a)):
            v.poly(cut if section else "WOOD", [(x - q, f), (x - q * .86, top), (x + q * .86, top), (x + q, f)], True)
        if section:
            for x in (-s["b"], s["b"]):
                if k != 0: v.rect("THIN", x - q, f, x + q, top)
        v.rect("WOOD", -a, top - S.BEAM_H, a, top); v.rect("WOOD", -a - 200, top, a + 200, top + S.PLATE_H)
        g = (s["dg"] - S.PLATE_H) / S.DOUGONG_H
        for x in sorted({round(p[0], 3) for p in S.dougong_sites(s) if abs(p[1] + a) < 1}): dougong(v, x, top + S.PLATE_H, g, corner=0 if abs(x) < a else math.copysign(1, x))
        n = 40; eave = [(r["half_out"] * (2 * i / n - 1), S.roof_z(r, r["half_out"], 2 * i / n - 1)) for i in range(n + 1)]
        hip = [(r["half_in"] + (r["half_out"] - r["half_in"]) * i / 14, S.roof_z(r, r["half_in"] + (r["half_out"] - r["half_in"]) * i / 14, 1)) for i in range(15)]
        if section:
            prof = [(h, S.roof_z(r, h, 0)) for h in [r["half_in"] + (r["half_out"] - r["half_in"]) * i / 14 for i in range(15)]]
            for sx in (-1, 1): v.poly("CUT", [(sx * x, z) for x, z in prof] + [(sx * x, z - 110) for x, z in prof[::-1]], True)
            v.line("WOOD", -r["half_in"], r["z_in"] - 160, r["half_in"], r["z_in"] - 160)
        else:
            v.poly("ROOF", eave); v.poly("ROOF", [(x, z - 90) for x, z in eave]); v.line("ROOF", -r["half_in"], r["z_in"], r["half_in"], r["z_in"])
            for sx in (-1, 1): v.poly("ROOF", [(sx * x, z) for x, z in hip])
            m = int(r["half_out"] // S.TILE_PITCH)
            for i in range(-m, m + 1):
                x = i * S.TILE_PITCH; h0 = max(r["half_in"], abs(x)); hs = [h0 + (r["half_out"] - h0) * j / 6 for j in range(7)]
                v.poly("THIN", [(x, S.roof_z(r, h, x / h)) for h in hs])
    T, hb = S.TERRACE_Z, S.ROOFS[2]["half_in"]
    v.rect("WOOD", -hb, T, hb, T + 60); v.line("WOOD", -hb, T + 330, hb, T + 330)
    for i in range(9): x = -hb + i * hb / 4; v.line("WOOD", x, T + 60, x, T + 380)
    m = View(); wheel(m); armillary(v)
    if section: v += m
    else:  # 立面只画柱间可见的部分
        s = S.STOREYS[0]; zt = s["floor"] + s["col"] - S.BEAM_H; b, a, q = s["b"], s["a"], s["r"]; vis = lambda p: p[1] < zt and (abs(p[0]) < b - q or b + q < abs(p[0]) < a - q)
        for layer, pts, c in m:
            pts = pts + pts[:1] if c else pts; run = []
            for p0, p1 in zip(pts, pts[1:]):
                n = max(1, int(math.dist(p0, p1) / 25))
                for i in range(n + 1):
                    p = (p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n)
                    if vis(p): run.append(p)
                    else:
                        if len(run) > 1: v.poly("MECH", run)
                        run = []
            if len(run) > 1: v.poly("MECH", run)
    if section:
        for (p, z0, z1, q) in S.SHAFTS.values(): v.rect("MECH", p[0] - q, z0, p[0] + q, z1)
        s1, s2, s3 = S.STAGES; R = S.pitch_r; t = S.GEAR_T / 2
        v.rect("MECH", -R(s1, "z2"), S.CROWN_Z, R(s1, "z2"), S.CROWN_Z + 90)
        for p, s, key in ((S.V1, s2, "z1"), (S.V2, s2, "z2"), (S.V2, s3, "z1"), (S.V3, s3, "z2")):
            v.rect("MECH", p[0] - R(s, key), s["z"] - t, p[0] + R(s, key), s["z"] + t)
        k = S.TANK; v.rect("WATER", k["x"] - k["w"] / 2, k["z"], k["x"] + k["w"] / 2, k["z"] + k["h"])
        k = S.TROUGH; v.rect("WATER", -k["half_x"], k["z"], k["half_x"], k["z"] + k["h"])
        v.line("CENTER", 0, -250, 0, S.TOTAL_H + 250)
    else:
        s = S.STOREYS[1]; f = s["floor"]; b = s["b"] - s["r"]; top = f + s["col"] - S.BEAM_H
        for x0, x1 in ((-b, 0), (0, b)): v.rect("WOOD", x0, f, x1, top); v.rect("THIN", x0 + 80, f + 700, x1 - 80, top - 80)
    return v


def plan(k):
    s, r = S.STOREYS[k], S.ROOFS[k]; v = View(); a = s["a"]; q = S.BASE_HALF
    if k == 0:
        v.rect("STONE", -q, -q, q, q); w = S.STEP_W / 2
        for i in range(S.STEP_N): v.rect("STONE", -w, -q - (i + 1) * S.STEP_RUN, w, -q - i * S.STEP_RUN)
    else: v.rect("WOOD", -a - 250, -a - 250, a + 250, a + 250)
    v.rect("HIDDEN", -r["half_out"], -r["half_out"], r["half_out"], r["half_out"])
    for x, y in S.columns(s): v.circle("CUT", x, y, s["r"], 32)
    v.rect("WOOD", -a - 80, -a - 80, a + 80, a + 80); v.rect("WOOD", -a + 80, -a + 80, a - 80, a - 80)
    if k == 0:
        w = S.WHEEL; h = w["width"] / 2; v.rect("MECH", -w["r"], -h, w["r"], h); v.rect("MECH", -w["rim"], -h * .8, w["rim"], h * .8)
        for i in range(-8, 9): x = w["r"] * math.sin(math.radians(i * 10)); v.line("MECH", x, -h, x, h)
        v.rect("MECH", -60, S.AXLE_Y[0], 60, S.AXLE_Y[1]); gear(v, "MECH", *S.V1, S.STAGES[0]["z2"], S.STAGES[0]["m"])
        t = S.TANK; v.rect("WATER", t["x"] - t["w"] / 2, -t["d"] / 2, t["x"] + t["w"] / 2, t["d"] / 2)
        t = S.TROUGH; v.rect("WATER", -t["half_x"], -t["half_y"], t["half_x"], t["half_y"])
    if k == 1:
        b = S.BELL; v.circle("MECH", b["x"], b["y"], b["r"], 48); v.circle("MECH", b["x"], b["y"], b["r"] - 40, 48)
    if k == 2: gears(v)
    else: v.circle("CUT", *S.V1, S.SHAFTS["天柱"][3], 24)
    v.line("CENTER", -q - 600, 0, q + 600, 0); v.line("CENTER", 0, -q - (1800 if k == 0 else 600), 0, q + 600)
    return v


def gears(v):
    s2, s3 = S.STAGES[1:]; ang = lambda p, q: math.atan2(q[1] - p[1], q[0] - p[0])
    a = ang(S.V1, S.V2); gear(v, "MECH", *S.V1, s2["z1"], s2["m"], a); gear(v, "MECH", *S.V2, s2["z2"], s2["m"], a + math.pi * (1 + 1 / s2["z2"]))
    a = ang(S.V2, S.V3); gear(v, "MECH", *S.V2, s3["z1"], s3["m"], a); gear(v, "MECH", *S.V3, s3["z2"], s3["m"], a + math.pi * (1 + 1 / s3["z2"]))
    for p, _, _, r in S.SHAFTS.values(): v.circle("CUT", *p, r, 24)
    for s, (p, q) in ((s2, (S.V1, S.V2)), (s3, (S.V2, S.V3))):
        v.circle("CENTER", *p, S.pitch_r(s, "z1")); v.circle("CENTER", *q, S.pitch_r(s, "z2")); v.line("CENTER", *p, *q)


def drive_side():
    """传动下段侧视（y-z，向 -x 看），天柱在 4900 处断开。"""
    v = View(); w = S.WHEEL; h = w["width"] / 2; z = w["z"]; s = S.STAGES[0]
    v.rect("MECH", -h, z - w["r"], h, z + w["r"]); v.rect("MECH", -h * .8, z - w["rim"], h * .8, z + w["rim"])
    for i in range(-8, 9): q = z + w["r"] * math.sin(math.radians(i * 10)); v.line("THIN", -h, q, h, q)
    v.rect("MECH", S.AXLE_Y[0], z - 60, S.AXLE_Y[1], z + 60); r1, r2 = S.pitch_r(s, "z1"), S.pitch_r(s, "z2"); yp = S.V1[1] - r2
    v.rect("MECH", yp - 55, z - r1, yp + 55, z + r1); v.rect("MECH", S.V1[1] - r2, S.CROWN_Z, S.V1[1] + r2, S.CROWN_Z + 90)
    p, z0, _, r = S.SHAFTS["天柱"]
    v.line("MECH", p[1] - r, z0, p[1] - r, 4750); v.line("MECH", p[1] + r, z0, p[1] + r, 4750); v.poly("THIN", [(p[1] - 110, 4730), (p[1] - 25, 4790), (p[1] + 25, 4710), (p[1] + 110, 4770)])
    v.line("CUT", -900, S.BASE_H, 1900, S.BASE_H); v.line("CENTER", -700, z, 1000, z); v.line("CENTER", p[1], 850, p[1], 4850)
    for y in S.BEARING_Y: q = S.BEARING_W / 2; v.poly("WOOD", [(y - q, S.BASE_H), (y - 70, z - 60), (y + 70, z - 60), (y + q, S.BASE_H)])
    t = S.TROUGH; v.rect("WATER", -t["half_y"], t["z"], t["half_y"], t["z"] + t["h"]); return v


def drive_front():
    v = View(); wheel(v); k = S.TANK; v.rect("WATER", k["x"] - k["w"] / 2, k["z"], k["x"] + k["w"] / 2, k["z"] + k["h"]); k = S.TROUGH
    v.rect("WATER", -k["half_x"], k["z"], k["half_x"], k["z"] + k["h"]); v.line("CUT", -2500, S.BASE_H, 2100, S.BASE_H)
    v.line("CENTER", -1900, S.WHEEL["z"], 1900, S.WHEEL["z"]); v.line("CENTER", 0, 850, 0, 4700); return v
