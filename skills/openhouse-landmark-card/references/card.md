# 卡片制作

## 准备引擎

从 [OpenHouse 技能页](https://april-zhu.com/openhouseskill) 获取并安装上游技能，构建时使用它的 `scripts/build.py`。先查看上游的 `SKILL.md` 和 `assets/examples/toaster.html`。上游会将 Colorfigures 引擎及卡片逻辑编入 HTML。Three.js 和字体在标准构建中通过 CDN 加载。

## 模型与卡面

- `figure.html` 引用 `<script src="core.js"></script>`，再调用 `mountFigure({turn:'full', size, scene, ...})`。以统一坐标画立面与场地。所有构件都应能从任意角度投影。
- 在绘制面和线时调用 Colorfigures 的 `P` 或 `pd`，展开动画会接管投影。按当前投影判断面朝向，按 `CAM_V` 和深度排列前后景。塔尖、主立面和塔脚保持同一坐标系。
- 以建筑轮廓为先。用沿高度变化的横截面、批量线条和受控色差画幕墙。近景可看清层缝、塔冠网格、入口雨棚即可。阴影落在台座或纸面上，周边小景别遮住主体。
- `card.json` 控制名称、地点、色彩和取景。长窄建筑适合用短标题、竖式边框和低位地平线。先调 `view`、`print`、`liveFit` 和 `swing`。必要时再用 `foot`、`h` 固定取景范围。
- 日夜切换时保持几何一致，用窗户、塔冠和地灯表达变化。把特写和复位入口放到展开后可见的控件。

标准构建命令如下。

```sh
python3 "$HOME/.claude/skills/openhouse/scripts/build.py" figure.html card.json output.html
```

## 验收

在本地浏览器查看默认平面、`?t=.5` 和 `?state=live`。旋转、缩放、切换昼夜并折回。看超高建筑的顶部、台阶和卡面说明是否被裁切，检查控制台与 `document.documentElement.dataset.errors`。

要交付离线版时，嵌入构建使用的 Three.js 并保留许可，字体可使用系统字体，图片也须在 HTML 中可用。断网重新打开文件检查。案例构建脚本提供了这些处理的实例。把标准的上游构建作为通用入口，自定义案例可改自己的生成脚本以匹配所用版本。
