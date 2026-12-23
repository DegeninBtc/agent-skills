"""唯一数据源：尺寸(米)、装配顺序、时间线。模型、动画、声音都只读这里。正面朝 -Y，z=0 为地面。"""
import json, os
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film.json")))
FPS = CFG["fps"]; FRAMES = CFG["frames"]; T_TOTAL = FRAMES / FPS
BASE = (3.2, 3.2, .4); COL_R, COL_H, COL_A = .11, 1.7, 1.05; BEAM = .2; ROOF_HALF, ROOF_H = 1.75, 1.0
T_BASE, T_COL, T_BEAM, T_ROOF, T_LAMP = .15, .45, .95, 1.35, 1.9
