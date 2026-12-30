# 点亮城市 · cy-city-lightup v1.0

把八张城市风景照做成有原声的卡点短片。先挑图，再让灯光沿实景逐拍亮起来，最后从街区推向天空。默认成片为 2560×1440、30 fps。经典时间轴共 451 帧，约 15.03 秒。

**包里有工具、两个编排方案和说明。** 请自备照片、音轨及使用许可。脚本在本地运行，不用账号或在线服务。首次使用需要安装 Python、四个库和 FFmpeg。没有附带任何城市原图、音乐、视频或字体。

## 安装

1. 解压后，把完整的 `cy-city-lightup` 文件夹放进所用 AI 工具的技能目录。保持 `SKILL.md`、`scripts`、`references` 和 `templates` 在同一层。也可保留在普通目录直接运行脚本。
2. 安装 Python 3.10 及以上版本，并确保终端能运行 `ffmpeg` 和 `ffprobe`。FFmpeg 需要支持 libx264 和 AAC。电脑上有多个 Python 时，下面的命令始终使用同一个解释器。
3. 在 `cy-city-lightup` 文件夹打开终端，执行下面两行。系统使用 `python3` 时把 `python` 换成 `python3`。

```sh
python -m pip install -r requirements.txt
python scripts/check_env.py
```

如缺字体，请安装细体无衬线字体。可用环境变量 `LIGHTUP_FONT` 指定标题字体，`LIGHTUP_CJK_FONT` 指定中文字体。没有中文字体时可用英文地名和片尾。不要把字体文件、个人路径或项目素材重新打进分享包。

## 直接让 AI 做

把候选照片和可用音轨交给能访问本地文件的 AI，然后发送这段话。

> 用 cy-city-lightup 做一条我的城市点亮短片。先按八镜节奏挑航拍蓝调和晚霞大景，给我看编号选片图。等我确认后，按每张图的真实灯带和屋顶重画区域，末镜先亮窗格再亮塔身、街区和天空。交付 2K 成片、三张审片图和节奏误差报告。

## 自己操作

下例在技能文件夹旁新建 `project` 工程。两者是同级目录。每次换城市就另建工程，避免新片覆盖旧片。

### 1. 看选片图

把主选命名为 `01_A_江桥.jpg` 至 `08_A_高塔.jpg`，备选用 `01_B_江桥.jpg` 等，放入 `../project/candidates`。支持 JPEG、PNG、WebP 和 TIFF。只用 `01.jpg` 或 `01_A.jpg` 时，可另建 `names.json`，按 `{"01A":"江桥","01B":"晚霞江桥","02A":"江阁"}` 的格式写全地标名，命令末尾加 `--names ../project/names.json`。

```sh
python scripts/make_contact_sheet.py ../project/candidates --title "我的城市" -o ../project/selection.jpg
```

查看原图和拼图，参考[选片指南](references/photo-curation-guide.md)。获得本人确认后，将八张定稿原图复制到 `../project/photos`，按镜号命名为 `01.jpg` 至 `08.jpg`。其他格式保留真实扩展名并相应调整方案。

### 2. 对齐鼓点，标出灯带

将音轨放进项目，下例文件名为 `audio.m4a`。MP3、WAV、MP4 或其他文件名也能用，命令和方案中同步修改。先复制模板，然后测拍。

```sh
python -c "from pathlib import Path; f=Path('../project/plan.json'); f.open('xb').write(Path('templates/plan_template_8bar_140bpm.json').read_bytes())"
python scripts/beat_detect.py ../project/audio.m4a --classic -o ../project/beats.json
```

- 复制命令只创建新方案。已经有 `plan.json` 时跳过。用户确认选片后将方案的 `selection_approved` 改为 `true`。填写 `city`、`review.label`、`endcard.title` 和 `endcard.sub`。
- `--classic` 保留自动估算结果，并对照经典八镜时间表。相同 BPM 的不同曲目也可能有不同前奏与重音。对新音轨，先看 `transients`、`beat_s` 和 `bars`，必要时用 `--bpm 140` 或其他实际速度纠正半速、倍速误判。无明显节拍时不能保证自动识别。
- 调整各镜 `crop`，再用下方命令输出 960×540 坐标图。按图重画每一拍的 `shapes`，同时核对片尾塔尖和天际线。完整写法见[编排手册](references/choreography-schema.md)和[广州示例](templates/guangzhou_reference_plan.json)。模板提供时间骨架和示意坐标，不会自动识别建筑。

```sh
python scripts/render_lightup.py ../project/plan.json --grid-dir ../project/grids
```

### 3. 渲染和检查

```sh
python scripts/render_lightup.py ../project/plan.json
python scripts/qc_verify.py ../project/plan.json
```

默认得到 `../project/output/lightup.mp4`。同目录的 `lightup_qc` 包含以下文件。

| 文件 | 看什么 |
| --- | --- |
| `overview_16.jpg` | 八镜各一张局部点亮和一张全彩峰值 |
| `finale_10fps.jpg` | 末镜每三帧取一帧，确认细窗、塔冠、街区、天空和收尾星芒顺序 |
| `detail.jpg` | 两段连击、末镜逐级展开和片尾 |
| `qc_report.json` | 音视频参数、音轨比对、切点、逐拍误差和末镜逐帧变化 |

**如何判断可交付**　先看报告里的 `pass`，再放大三张拼图，原速播放并听完整条视频。出现抢亮、硬边、塔顶被切、异常闪动或音画偏离时回到方案修正。首镜暗场有轮廓，片尾黑底白字应居中清晰。

### 常见问题

- **想出 1080p 或另一版。** 两条命令都加 `--width 1920 --height 1080`。渲染命令用 `--output ../project/output/test.mp4`，质检命令用 `--video ../project/output/test.mp4`。音频覆盖参数 `--audio` 也要两边一致。输出默认不覆盖，确实要替换时才用 `--force`。
- **声音长度不对。** 匹配成片长度的 AAC 直接复制并校验逐包哈希。其他格式或超长音轨从开头取成片所需长度并编码成 AAC，质检对比解码后的声音。过短或静音音轨会被拒绝。需要保留整段更长的音乐时，应先重排时间轴。
- **灯光错位。** 坐标属于裁切后的画面。改过裁切必须重做坐标图。相邻灯带互相抢亮时，用 `cutouts` 扣掉交界，别放宽检测阈值。
- **发给别人。** 只分享原始技能包。另发项目素材或公开发布作品前，逐项确认照片、音乐和字体的许可范围。
