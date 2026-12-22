# Agent Skills · 技能库

[中英对照与调用示例 · Bilingual guide](SKILLS.md) · [分层目录 JSON](catalog.json) · [安装与维护](#安装与维护)

[户型漫游](#户型漫游) · [建筑与室内展示](#建筑与室内展示) · [视频制作与素材](#视频制作与素材) · [X 内容创作](#x-内容创作) · [开发与任务管理](#开发与任务管理)

## 户型漫游

**拿到一张户型图，先决定谁来控制镜头。** 观众自己走，选[互动漫游](skills/windhouse-3d-tour/SKILL.md)。由你安排参观路线，选[全屋漫游视频](skills/floorplan-3d-walkthrough/SKILL.md)。要拍选层、入户和拖动时间看昼夜，选[看房演示短片](skills/interactive-property-film/SKILL.md)。视频已经剪好，房间高亮却慢了一拍，直接用[精准小地图](skills/floorplan-precision-minimap-video/SKILL.md)。

| 想做什么 | 选择技能 | 关键区别 |
| --- | --- | --- |
| 从入户门走遍全屋 | [全屋漫游视频](skills/floorplan-3d-walkthrough/SKILL.md) | 约 20 秒，按实际门洞走，可先清理中文房间标注，附随行小地图。 |
| 让观众自己看房 | [风住的家 · 3D 互动漫游](skills/windhouse-3d-tour/SKILL.md) | 键盘或手机摇杆，支持昼夜切换、离线 HTML、MP4 和 GitHub Pages。 |
| 给看房演示换一栋楼 | [选层看房与昼夜导览短片](skills/interactive-property-film/SKILL.md) | 按手势高亮楼层、切换房间、拖动昼夜滑块。导出横屏 MP4，也可将新界面合成到实拍的笔记本屏幕上。[示例配置](skills/interactive-property-film/assets/example.json) · [制作步骤](skills/interactive-property-film/references/production.md) |
| 从纸上走进手绘的家 | [日系手绘漫游](skills/anime-floorplan-walkthrough/SKILL.md) | 白纸线稿折起，镜头进入暖阳下的房间。 |
| 逐块拼起微缩屋 | [乐高式积木定格](skills/lego-floorplan-stopmotion/SKILL.md) | 绿色底板、微距镜头、同步拼搭声。 |
| 同户型换画风，或轮换多张 CAD | [七种风格漫游](skills/floorplan-creative-styles/SKILL.md) | 保留墙体、门窗和路线，按预设换材质、光线和声音。 |
| 给成片补地图或修正错位 | [精准小地图](skills/floorplan-precision-minimap-video/SKILL.md) | 以实际过门帧校准房间高亮、定位点和视角方向。可单独使用。 |

**先试一个案例**　[在线走一圈](https://degeninbtc.github.io/windhouse/) · [查看户型数据](skills/windhouse-3d-tour/assets/example.json) · [构建与交付](skills/windhouse-3d-tour/references/delivery.md)

> 用 `$windhouse-3d-tour` 把这张户型图做成离线网页。从玄关走到阳台，保留原图门洞，让我在手机上切换昼夜。

**同一路线做两个版本**　先用 `$floorplan-creative-styles` 固定机位和路线，分别套用宋韵青绿和毛毡刺绣。等剪辑定稿，再用 `$floorplan-precision-minimap-video` 对齐过门帧。[七种预设](skills/floorplan-creative-styles/references/style-presets.md)还包括赛博朋克雨夜、糖果胶片、80 年代复古胶片、折纸立体书和光追体素。

## 建筑与室内展示

| 手头的材料 | 选择技能 | 交付物与参考 |
| --- | --- | --- |
| 一间房的照片或设计说明 | [实景与轴测漫画图版](skills/isometric-interior-comic-board/SKILL.md) | 同页对照实景与剖面，标尺寸和动线。[中英文提示词](skills/isometric-interior-comic-board/references/prompts.md) |
| CAD 平面图 | [图纸起模与建筑漫游](skills/cad-plan-to-build-film/SKILL.md) | 从墙线起白模，贴材质后进入成屋。[示例 DXF](skills/cad-plan-to-build-film/assets/courtyard-house.dxf) · [图层要求](skills/cad-plan-to-build-film/references/cad-input.md) · [渲染命令](skills/cad-plan-to-build-film/references/production.md) |
| 店铺或建筑正立面图 | [立面图转写实街景](skills/elevation-to-street-film/SKILL.md) | 同一构图从标注图过渡到实景，推近入口。[咖啡店样片拆解](skills/elevation-to-street-film/references/reference-breakdown.md) · [制作提示词](skills/elevation-to-street-film/references/production.md) |
| 建筑照片、草图或构想 | [水彩建筑绘本与展示片](skills/storybook-architecture-film/SKILL.md) | 旋转、剖开、分层拆解整栋建筑，或导出带配乐的[昼夜展示片](skills/storybook-architecture-film/references/film.md)。 |
| 地标照片或模型 | [OpenHouse 地标立体卡](skills/openhouse-landmark-card/SKILL.md) | 互动明信片从纸面立起，可导出竖屏短片。[深圳春笋示例](skills/openhouse-landmark-card/examples/shenzhen/README.md) · [替换音轨](skills/openhouse-landmark-card/scripts/replace_audio.py) |

## 视频制作与素材

| 任务 | 选择技能 | 从哪里开始 |
| --- | --- | --- |
| 把录屏剪成产品演示 | [产品发布片导演](skills/launch-film-director/SKILL.md) | 选出能看清操作与结果的镜头，按时间码检查转场和节奏。[局部卡顿检测](skills/launch-film-director/scripts/check_cadence.py) |
| 保留原片表演，替换人物或环境 | [AI 写实视频重制](skills/ai-realistic-video-remake/SKILL.md) | 用获准使用的素材先做单人短试片，检查口型、对白和遮挡。[安装与运行](skills/ai-realistic-video-remake/references/run.md) · [镜头与表演](skills/ai-realistic-video-remake/references/direction.md) |
| 按分享短链归档作品 | [抖音视频与图文下载](skills/douyin-download/SKILL.md) | [下载脚本](skills/douyin-download/scripts/download_douyin.py)会将短链交给第三方解析，核验视频并把结果写入 `manifest.json`。 |

## X 内容创作

| 想写什么 | 选择技能 | 参考 |
| --- | --- | --- |
| 引用他人的 X 视频，写自己的中文配文 | [CF 长风式视频解读](skills/x-video-repost-commentary/SKILL.md) | 保留视频来源，选一个细节写主帖，有资料时再补首评。[实操课](skills/x-video-repost-commentary/references/cfeng-video.md) · [41 组对照案例](skills/x-video-repost-commentary/references/pairs.md) · [离线练习页（下载后打开）](skills/x-video-repost-commentary/assets/practice.html) |
| 把新闻、截图或观点写成短帖 | [兴雨风格短帖](skills/x-rainy-viral-copy/SKILL.md) | 围绕同一事件尝试不同切入点，或为单图写一句配文。[八种话术模板](skills/x-rainy-viral-copy/references/rhetoric-formulas.md) · [原文示例](skills/x-rainy-viral-copy/references/viral-examples.md) |
| 把自己的作品做成 X 连载 | [X 运营 · 卧云主帖拆解](skills/x-levi-ops/SKILL.md) | 从样片里找选题，写主帖和首评，按读者反馈跟进，再用试用或预约数据复盘。[案例拆解](skills/x-levi-ops/references/study.md) · [排期与复盘示例](skills/x-levi-ops/references/workshop.md) |
| 给小红书、Threads 或短视频找选题和标题 | [自媒体选题联想法](skills/viral-content-ideation/SKILL.md) | 用「熟悉入口 × 意外连结 × 共同情绪」找角度，也可写脚本、改稿和复盘。方法整理自一位自媒体创作者的口播分享。 |

## 开发与任务管理

[Codex 任务预算与验收](skills/codex-task-budget/SKILL.md)适合在长任务开始前选推理强度、缩减输入、约定停止条件。用[离线计算器](skills/codex-task-budget/scripts/compare_costs.py)和自己的费率，比较单次调用成本与完成一次合格交付的成本。

## 安装与维护

1. 点击技能名查看 `SKILL.md`。将整个 `skills/<技能名>/` 目录复制到宿主的技能目录，保留随附的脚本、素材和参考文件。每个技能可单独安装。
2. 在支持显式调用的宿主中输入 `$技能名`，附上材料和目标。可从[中英对照表](SKILLS.md)挑选示例。部分建筑流程整理自 Gemini，实际出图、视频续写或三维渲染需要相应工具。只要分镜或提示词时可直接说明。
3. 新增技能时，保持目录名与 `SKILL.md` 中的 `name` 一致，补齐 `description` 和 `agents/openai.yaml`，同步更新本页、双语示例和 [catalog.json](catalog.json)。同一流程下的材质、灯光和声音变体放在 `references/`。
4. 在仓库根目录运行 `python3 scripts/check_catalog.py` 检查目录、调用名、双语条目和本地链接。检查工具需要 Python 3 和 PyYAML，可在虚拟环境中运行 `python3 -m pip install PyYAML` 安装依赖。
