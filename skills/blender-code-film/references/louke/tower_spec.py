"""《漏刻》唯一数据源：虚构北宋风格水力天文钟楼的尺寸、构件、装配顺序、传动和时间线。

单位 mm，z=0 为地面，正面朝 -y。图纸、模型、动画、声音都只读取这里。
"""
from fractions import Fraction
import math

TITLE = "漏刻"
NOTE = "虚构建筑概念图，非现存或历史建筑的复原图"

# ---------- 台基与三层木构 ----------
BASE_HALF, BASE_H = 3500, 900
STEP_W, STEP_N, STEP_RUN = 1800, 5, 300
STOREYS = [  # floor: 楼面  a/b: 柱网半距(外/内)  col: 柱高  r: 柱半径  dg: 斗拱高
    dict(name="一层", floor=900, a=2700, b=1000, col=2800, r=170, dg=500),
    dict(name="二层", floor=5000, a=2300, b=900, col=2000, r=145, dg=400),
    dict(name="三层", floor=8050, a=1800, b=750, col=1700, r=125, dg=350),
]
ROOFS = [  # 屋面由内圈(half_in, z_in)降到檐口(half_out, z_out)，翼角起翘 lift
    dict(half_in=2380, z_in=5000, half_out=3900, z_out=4180, lift=260),
    dict(half_in=1880, z_in=8050, half_out=3350, z_out=7380, lift=240),
    dict(half_in=1200, z_in=10700, half_out=2750, z_out=10080, lift=220),
]
TERRACE_Z = ROOFS[2]["z_in"]
BEAM_H, BEAM_W = 280, 160        # 阑额
PLATE_H, PLATE_W = 90, 300       # 普拍枋
FLOOR_T = 80
TILE_PITCH, TILE_R = 210, 62     # 筒瓦中距、半径


def columns(s):
    """十二根檐柱；内部不设柱，留给机械。"""
    a, b = s["a"], s["b"]
    g = (-a, -b, b, a)
    return [(x, y) for x in g for y in g if abs(x) == a or abs(y) == a]


def dougong_sites(s):
    """斗拱位置：柱头和每间正中各一朵。返回 (x, y, 朝外方向角度)。"""
    a, b = s["a"], s["b"]
    along = (-a, -(a + b) / 2, -b, 0, b, (a + b) / 2, a)
    out = []
    for deg in (270, 0, 90, 180):
        c, n = round(math.cos(math.radians(deg))), round(math.sin(math.radians(deg)))
        for u in along[:-1]:
            corner = abs(u) == a
            out.append((c * a - n * u, n * a + c * u, deg - 45 if corner else deg))
    return out


def roof_z(r, half, along):
    """屋面高度。half: 离中轴的方形半距，along: 沿檐口位置，-1..1。"""
    t = (half - r["half_in"]) / (r["half_out"] - r["half_in"])
    sag = 0.16 * (r["z_in"] - r["z_out"]) * math.sin(math.pi * t)     # 举折形成的凹曲
    return r["z_in"] + (r["z_out"] - r["z_in"]) * t - sag + r["lift"] * abs(along) ** 4 * t ** 2


# ---------- 斗拱：每朵由这些块组成 (名称, 中心x, 中心y外挑, 底z, 长x, 宽y, 高z)，按 500 高定义 ----------
DOUGONG_H = 500
DOUGONG = [
    ("栌斗", 0, 0, 0, 320, 320, 130),
    ("泥道拱", 0, 0, 130, 700, 100, 110),
    ("华拱", 0, 60, 130, 100, 640, 110),
    ("散斗", -290, 0, 240, 140, 140, 70), ("散斗", 290, 0, 240, 140, 140, 70), ("交互斗", 0, 310, 240, 150, 150, 70),
    ("慢拱", 0, 0, 310, 980, 100, 110),
    ("令拱", 0, 310, 310, 700, 100, 110),
    ("耍头", 0, 90, 310, 100, 640, 110),
    ("替木", 0, 310, 420, 900, 110, 80), ("柱头枋", 0, 0, 420, 1000, 100, 80),
]

# ---------- 水轮与传动 ----------
WHEEL = dict(x=0, y=0, z=2800, r=1700, rim=1480, scoops=36, width=460)
STEP_SECONDS = 24
STEP_DEG = Fraction(360, WHEEL["scoops"])
WHEEL_REV_PER_DAY = Fraction(86400, STEP_SECONDS * WHEEL["scoops"])
STAGES = [  # 主动齿数、从动齿数、模数、啮合平面 z
    dict(name="一级 枢轴→天柱", z1=24, z2=60, m=14),
    dict(name="二级 天柱→中间轴", z1=18, z2=90, m=16, z=8420),
    dict(name="三级 中间轴→天轮轴", z1=15, z2=120, m=14, z=8800),
]
RATIO = math.prod(Fraction(s["z2"], s["z1"]) for s in STAGES)
GEAR_T = 110
pitch_r = lambda s, k: s["m"] * s[k] / 2


def _shaft_layout():
    """由中心距求中间轴位置：天轮轴在中轴线，天柱在水轮正后方。"""
    y1 = 1250
    d3 = pitch_r(STAGES[2], "z1") + pitch_r(STAGES[2], "z2")
    d2 = pitch_r(STAGES[1], "z1") + pitch_r(STAGES[1], "z2")
    y = (d3 ** 2 - d2 ** 2 + y1 ** 2) / (2 * y1)
    return (0, y1), (math.sqrt(d3 ** 2 - y ** 2), y), (0, 0)


V1, V2, V3 = _shaft_layout()
BEARING_Y, BEARING_W = (-570, 570), 260       # 枢轴支架中心与底宽
AXLE_Y = (-680, V1[1] - pitch_r(STAGES[0], "z2") + 60)
CROWN_Z = WHEEL["z"] + pitch_r(STAGES[0], "z1")
SHAFTS = dict(天柱=(V1, 950, 8560, 60), 中间轴=(V2, 8200, 8940, 50), 天轮轴=(V3, 8600, 11000, 55))
TANK = dict(x=-2130, y=0, z=3150, w=520, d=900, h=520)          # 平水壶，出水口对准水轮左侧
TROUGH = dict(half_x=1900, half_y=380, z=900, h=330)            # 退水槽
ARMILLARY = dict(z=11750, r=700, latitude=34.8, pedestal=300)
BELL = dict(x=0, y=-1500, z=5900, r=300, h=620)
TOTAL_H = ARMILLARY["z"] + ARMILLARY["r"]

# ---------- 时间线（秒）----------
FPS = 24
T_DROP, T_RISE, T_BUILD, T_RUN, T_NIGHT, T_BELL, T_END, T_TOTAL = 0.6, 3, 6, 13, 16, 20, 24, 27
BUILD = [  # 装配：名称, 开始, 结束
    ("base", 6.0, 6.7), ("column", 6.5, 7.6), ("beam", 7.4, 8.4), ("dougong", 8.2, 9.3), ("machine", 9.1, 10.5),
    ("floor", 10.3, 10.9), ("frame", 10.7, 11.4), ("tile", 11.2, 12.3), ("armillary", 12.2, 12.9),
]
RUN_SPEED, NIGHT_SPEED = 24, 7200
STEP_TIMES = [T_RUN + 0.3 + i * STEP_SECONDS / RUN_SPEED for i in range(3)]
T_DOOR, T_STRIKE = 20.5, 21.5
LAMP_TIMES = [21.6, 22.0, 22.4]
BEAT = 0.125       # 构件落位的节拍格，等于 3 帧
STEP_MOVE = 0.22   # 每格的转动时长，其余时间静止


def smooth(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def wheel_angle(t):
    """枢轮角度（度）。24 倍速段逐格跳动；延时段按 7200 倍速连续累计。"""
    a = sum(float(STEP_DEG) * smooth((t - s) / STEP_MOVE) for s in STEP_TIMES)
    n = min(max(t - T_NIGHT, 0), T_BELL - T_NIGHT)
    return a + n * NIGHT_SPEED * 360 * float(WHEEL_REV_PER_DAY) / 86400


def shaft_angles(t):
    """各轴角度（度），外啮合逐级反向。"""
    w = wheel_angle(t)
    a1 = -w * STAGES[0]["z1"] / STAGES[0]["z2"]
    a2 = -a1 * STAGES[1]["z1"] / STAGES[1]["z2"]
    a3 = -a2 * STAGES[2]["z1"] / STAGES[2]["z2"]
    return dict(wheel=w, V1=a1, V2=a2, V3=a3)


def check():
    assert WHEEL_REV_PER_DAY == 100
    assert RATIO == 100, RATIO
    turn = abs(shaft_angles(T_BELL)["V3"] - shaft_angles(T_NIGHT)["V3"])
    assert abs(turn - 120) < 1e-6, turn
    for p, q, s in ((V1, V2, STAGES[1]), (V2, V3, STAGES[2])):
        assert abs(math.dist(p, q) - pitch_r(s, "z1") - pitch_r(s, "z2")) < 1e-6
    # 齿轮与不相关的轴、柱之间留有净空
    assert math.dist(V1, V3) > pitch_r(STAGES[2], "z2") + 100
    assert math.dist(V2, (0, 0)) + pitch_r(STAGES[1], "z2") < STOREYS[2]["a"] + 200
    assert WHEEL["z"] - WHEEL["r"] > BASE_H and WHEEL["z"] + WHEEL["r"] < STOREYS[1]["floor"] - 300
    assert WHEEL["r"] < STOREYS[0]["a"] - STOREYS[0]["r"]
    assert min(map(abs, BEARING_Y)) - BEARING_W / 2 > TROUGH["half_y"], "支架与退水槽相交"
    for s in STOREYS:
        k = (s["dg"] - PLATE_H) / DOUGONG_H; gap = min((s["a"] - s["b"]) / 2, s["b"])
        assert max(d[4] for d in DOUGONG) * k <= gap, "相邻斗拱相交"
    for s, r in zip(STOREYS, ROOFS):
        assert s["floor"] + s["col"] + s["dg"] <= r["z_in"]
    return dict(ratio=str(RATIO), wheel_rev_per_day=str(WHEEL_REV_PER_DAY), night_turn_deg=round(turn, 6), total_height=TOTAL_H,
                V2=tuple(round(v, 1) for v in V2))


if __name__ == "__main__":
    print(check())
