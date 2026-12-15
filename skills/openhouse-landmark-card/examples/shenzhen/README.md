# 深圳春笋

中国华润大厦的纸艺立体卡。模型保留春笋轮廓、玻璃塔冠和入口斜网格，塔身为小尺寸展示略加宽，深圳湾背景和广场采用艺术化设计。参考 [KPF 项目页](https://www.kpf.com/project/china-resources-tower) 和 [建筑高度记录](https://www.skyscrapercenter.com/building/china-resources-tower/14589)。

## 构建卡片

先安装 [OpenHouse](https://april-zhu.com/openhouseskill)，准备 [Three.js r128 浏览器版](https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js) 及[许可证](https://raw.githubusercontent.com/mrdoob/three.js/r128/LICENSE)。在本示例目录运行以下命令。上游安装路径不同可加 `--openhouse 路径`。

```sh
python3 build.py shenzhen-card.html --three /path/to/three.min.js --three-license /path/to/three.LICENSE
```

生成的 HTML 带所需的库与许可，打开后可离线展开、切换日夜、拖动旋转和查看细节。卡面中文字体由系统提供。

## 导出竖屏视频

准备 Node.js、可被 Node 找到的 Playwright、Chromium 和 FFmpeg。可通过 `--chrome 路径` 使用已经安装的 Chrome。先用 `--sample` 输出关键帧验收，去掉该参数可完整输出 720 帧。帧目录可在项目外单独建立。

```sh
node render.cjs shenzhen-card.html frames --sample
node render.cjs shenzhen-card.html frames
ffmpeg -n -framerate 24 -i 'frames/%04d.jpg' -vf 'format=yuv420p,setsar=1' \
  -c:v libx264 -crf 18 -movflags +faststart shenzhen-silent.mp4
python3 ../../scripts/replace_audio.py shenzhen-silent.mp4 /path/to/your-audio.mp3 shenzhen.mp4
```

`figure.html` 和 `plaza.js` 绘制建筑及广场。`print.js` 绘制卡面，`card.json` 保存卡面信息。`timeline.js` 是本作品的镜头、昼夜过渡和片名，可编辑后做新的版本。视频配乐由使用者自行提供。
