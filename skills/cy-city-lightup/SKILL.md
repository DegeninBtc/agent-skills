---
name: cy-city-lightup
description: 用八张真实城市风景照片和用户提供的音轨制作逐拍点亮、重拍全彩、塔楼渐亮的城市短片，支持选片、测拍、分区编排、2K 渲染和逐帧质检。适用于“一句话点亮城市”“点亮家乡”“航拍灯光卡点”“city light-up”“beat-synced city reveal”或“skyline lighting montage”。
---

# 点亮城市 · City Light-up

按下列五步推进。所有素材、方案和输出放在本次项目目录，技能目录只读。命令以技能目录为起点，用实际项目目录替换 `../project`。首次使用见 [README](README.md)。

## 五条铁律

1. 只用高清实拍静态照片。禁止用 Three.js、Blender 搭假城或用生成图冒充实景。用亚像素微推从 1.00× 推到 1.055×，避免抖动与裁掉塔尖。
2. **Gate 1 选片门禁**。自搜或用户提供的图片都要逐张放大看原图，并生成带编号、地标名和分辨率的高清拼图让用户亲眼确认。只接受航拍俯视、高机位广角或开阔水面全景，要求蓝调或晚霞有层次、饱和自然。淘汰水印、贴脸近景、广告牌、遮挡和死黑图。用户点头前严禁渲染。已经确认的同一组图无需重复询问，换图后重新确认。
3. **一拍一区，亮起后保持**。密拍顺着灯带推进，疏拍聚焦 3–4 个主体。压轴前四拍只亮细窗格，第五拍点燃外墙与塔冠。`drop_wave` 用九帧先亮地景、再展开天空，最后用横向宽星芒收光。禁止三帧全屏硬弹。使用用户指定或已获授权的音轨，绝不交静音片。
4. 默认在 2560×1440 画布逐帧渲染，30 fps。优先选原生 2K 以上照片，较小素材插值放大要说明。新版本另取文件名。脚本默认拒绝重名，只有明确要求替换目标时才传 `--force`。
5. **交付前必须看 10 fps**。运行自动质检并亲眼查看全片 16 帧、末镜 10 fps 和重点细帧。必须复看塔顶、安全留白、灯带边界、异常闪动、黑帧与花屏，再原速听全片。禁止只抽 2 fps 或凭 PASS 交卷。

## 五步操作

### 0 · 环境

运行 `python scripts/check_env.py`。确认 Python 包、FFmpeg 编码器、ffprobe 和字体可用。缺项按 [安装说明](README.md) 补齐。核对素材使用范围，外发包不带照片、原声或字体。

### 1 · 选片

按 [航拍选片标准](references/photo-curation-guide.md) 逐镜挑图并记录来源和许可。用 `01_A_地标名.jpg`、`01_B_地标名.jpg` 至 `08_A_地标名.jpg` 命名，或用 `--names` 提供编号到地标的映射。

```sh
python scripts/make_contact_sheet.py ../project/candidates -o ../project/selection.jpg
```

展示拼图，列出推荐编号与明显风险。没有确认就停在这里。确认后拷贝所选原图到 `../project/photos`，将模板复制为 `../project/plan.json`，记录 `"selection_approved": true`。只在真实确认后设置该字段。

### 2 · 测拍与编排

```sh
python scripts/beat_detect.py ../project/audio.m4a --classic -o ../project/beats.json
python scripts/render_lightup.py ../project/plan.json --grid-dir ../project/grids
```

用 [八镜模板](templates/plan_template_8bar_140bpm.json) 起步，参考 [广州编排](templates/guangzhou_reference_plan.json) 与 [字段手册](references/choreography-schema.md)。`--classic` 对照 140 BPM、49 处起亮的时间表。换曲时去掉该选项，先核实首拍与小节，再据实调整节拍、切点、全彩、片尾和总帧数。模板蒙版不能代替按图描线。先定裁切，逐张查看坐标图，按真实灯点重写所有区域和塔尖位置。

### 3 · 渲染

```sh
python scripts/render_lightup.py ../project/plan.json --width 2560 --height 1440
```

音频或片尾缺失、音轨过短、门禁未过时停止并修复。只需 1080p 时把宽高改为 1920 和 1080，质检传相同宽高。调试输出另取新名字。

### 4 · 质检与交付

```sh
python scripts/qc_verify.py ../project/plan.json --width 2560 --height 1440
```

检查 `qc_report.json`。切点与全彩峰值误差应为零，局部起亮和重拍对实测音频偏差均须在一帧内。经典模板末镜 54 帧按 10 fps 输出 6×3 共 18 帧，核对前四次克制爬升、第 396 帧外墙、第 398 帧地景、第 402 帧天空、第 407 帧峰值和第 417 帧星芒。若时间轴已重排，以新方案的对应帧为准。

失败先检查区域重叠、光线溢出、音轨首拍偏移和裁切，再另存重渲。交付成片、三张审片图、方案、质检报告、素材来源与待核事项。准确区分自动检测、实际看图和实听结果。
