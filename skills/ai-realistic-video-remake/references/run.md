# 安装与运行

## 环境

复制整个 `ai-realistic-video-remake` 目录到宿主的技能目录。以下命令在该技能目录内执行，示例采用 macOS 或 Linux 终端。需要 Python 3.11 以上、FFmpeg（含 libx264 和 AAC 编码器）、ffprobe。首次自动下载权重还需 curl。模型就绪后可离线运行。

```bash
CACHE_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/ai-realistic-video-remake"
python3 -m venv "$CACHE_DIR/venv"
source "$CACHE_DIR/venv/bin/activate"
python -m pip install -r requirements.txt
python scripts/models.py --download
python scripts/models.py
```

已有独立环境可直接激活。默认缓存位于 `~/.cache/ai-realistic-video-remake`，配置 `XDG_CACHE_HOME` 时跟随它。模型在其中的 `models/`。运行时可用 `--models /path/to/models` 指定另一目录，模型检查和重制使用同一参数。

## 模型

`models.py` 默认只在本地核对 SHA-256。加 `--download` 才会从对应的 GitHub Release 下载缺少的文件，校验通过后放入缓存。五个权重共约 755 MB，技能包只包含代码与哈希。可用 `--only background` 或 `--only portrait` 分别准备所需模型。已有模型可按下表的任一文件名放入模型目录。

| 功能 | 发布文件名 | 兼容本地名 |
| --- | --- | --- |
| RVM 人像遮罩 | `rvm_mobilenetv3_fp32.onnx` | `rvm.onnx` |
| SCRFD 五官定位 | `scrfd_2.5g.onnx` | 同名 |
| ArcFace 角色特征 | `arcface_w600k_r50.onnx` | 同名 |
| InSwapper 面部重绘 | `inswapper_128_fp16.onnx` | `swap.onnx` |
| GPEN 细节恢复 | `gpen_bfr_512.onnx` | 同名 |

下载来源为 [RobustVideoMatting v1.0.0](https://github.com/PeterL1n/RobustVideoMatting/releases/tag/v1.0.0) 和 [FaceFusion models-3.0.0](https://github.com/facefusion/facefusion-assets/releases/tag/models-3.0.0)。按各模型的许可和素材授权选择用途。涉及商业使用时，先核对模型作者对预训练权重的授权。[InsightFace](https://github.com/deepinsight/insightface) · [GPEN](https://github.com/yangxy/GPEN)

## 常用命令

把相对素材名换成实际路径，输出路径用新文件名。CPU 默认可用。Apple 平台在 ONNX Runtime 提供 Core ML 时自动尝试加速人脸模型。遇到运行时兼容问题时附加 `--cpu`。

**试片**　从原片第 2 秒起，检查 3 秒的转头和表情。

```bash
python scripts/remake.py input.mp4 --portrait role.png --background plate.png \
  --start 2 --duration 3 -o preview.mp4
```

**保留原背景**　只重绘主角面容，降低正脸融合强度。

```bash
python scripts/remake.py input.mp4 --portrait role.png --strength 0.82 -o portrait.mp4
```

**只换景**　背景按画面居中裁满。`--blur` 以短边 1080 像素时的模糊半径为基准，默认 5。背景已经虚化时可设为 0。

```bash
python scripts/remake.py input.mp4 --background plate.png --blur 3 -o setting.mp4
```

**日光溪边**　`--outdoor` 开启日景调色、发饰细节恢复、轻微镜头移动和随前景占比变化的虚化。`--water-line 0.62` 在画面高度 62% 以下的水色高光中加入闪动，按实际水岸位置修改。普通陆地场景省略水面参数。

```bash
python scripts/remake.py input.mp4 --portrait role.png --background creek.png \
  --outdoor --water-line 0.62 --blur 7 -o film.mp4
```

## 字幕

提供 UTF-8 SRT 或 JSON 及支持台词文字的字体。SRT 时间如 `00:00:02,150 --> 00:00:03,600`。JSON 接受条目数组或含 `dialogue` 数组的对象。每条用 `start`、`end` 或 `caption_end` 记录起止秒数，`text` 记录字幕。起点包含、终点排除，时间沿用源片，预览截取时无需减去 `--start`。

```json
{
  "dialogue": [
    {"start": 0.4, "caption_end": 1.8, "text": "你看那边。"},
    {"start": 2.1, "end": 3.0, "text": "看见了。"}
  ]
}
```

```bash
python scripts/remake.py input.mp4 --portrait role.png --background plate.png \
  --subtitles cues.srt --font "/path/to/ChineseFont.ttc" --text-y 0.78 -o subtitled.mp4
```

若原片有白字黑边的硬字幕，在上述命令中加入 `--caption-box 0.21 0.75 0.79 0.81`。四个值依次为左、上、右、下的归一化坐标，**仅作示例**。按实际最长一行字幕测量。脚本在有对应台词的帧中按明暗边缘识别旧字并局部补画，再叠加新字。位置、时间或样式不符可能造成残字和局部涂抹。

## 输出与验收

输入按显示方向处理，适用于方形像素的普通 SDR 视频。输出为 H.264、yuv420p、BT.709、偶数宽高，奇数边缘会裁去一像素。脚本默认使用常规定帧率。可变帧率素材会转为定帧率，可手动指定 `--fps 30000/1001`。长片、多机位或宽高比特殊的素材先按镜头预处理。

仅取第一路视频和第一路音轨。完整导出且原声为 AAC 时直接复制音频数据，抽段会重新编码。首尾有不同轨道延时的素材应先对齐。源文件有独立字幕轨时，按需先导出为 SRT 再传入。脚本只输出成片，逐帧面部特征和遮罩在内存中流动。输出已存在时会停止，避免覆盖。

运行结束看终端的重绘帧数与总帧数。极侧脸或遮挡可能保留原来面容。需要全程保持替换角色时，逐段检查所有转头和出入画。完成后可用下列命令核对技术信息并导出预览抽帧。

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of compact film.mp4
ffmpeg -v error -ss 2.4 -i film.mp4 -frames:v 1 -q:v 2 inspection.jpg
```
