# 技能库

按交付物选择主技能。做户型漫游时，可先选自由行走的互动网页或按镜头播放的视频。每个技能都能单独使用。

## 1 · 建筑与室内

### 设计图版

[室内实景与轴测漫画](skills/isometric-interior-comic-board/SKILL.md) · `$isometric-interior-comic-board`

同一间房，左上看实景，下面看剖面和动线。适合室内设计图、系列工作空间及[中英文出图提示词](skills/isometric-interior-comic-board/references/prompts.md)。

### 户型漫游

| 角色 | 何时选用 | Skill |
| --- | --- | --- |
| 通用入口 | 普通装修、高清户型标注，或从平面图按真实门洞逛完整套房 | [户型图转 3D 全屋漫游](skills/floorplan-3d-walkthrough/SKILL.md) |
| 互动网页 | 从户型图走进房间、键盘或手机自由漫步、切换昼夜、导出离线 HTML 和 MP4，或发布 GitHub Pages | [风住的家 · 3D 互动漫游](skills/windhouse-3d-tour/SKILL.md) |
| 风格专项 | 日系手绘、纸面折起后进入暖阳房间 | [手绘动漫漫游](skills/anime-floorplan-walkthrough/SKILL.md) |
| 风格专项 | 绿色凸点底板、积木拼搭、微距定格和咔哒声 | [乐高微缩漫游](skills/lego-floorplan-stopmotion/SKILL.md) |
| 风格专项 | 七种预设、真人步行环顾，或多张 CAD 轮换创作 | [七种风格的户型漫游](skills/floorplan-creative-styles/SKILL.md) |
| 可选合成 | 同步房间高亮、定位点和朝向，或单独修复现有视频的地图错位 | [精准小地图](skills/floorplan-precision-minimap-video/SKILL.md) |

**[风住的家](skills/windhouse-3d-tour/SKILL.md)**　附上户型图后可直接说“用 `$windhouse-3d-tour` 做一套暖木手绘风的家，从图纸上色开始，带我走进去。” [看互动案例](https://degeninbtc.github.io/windhouse/) · [查看可编辑样例](skills/windhouse-3d-tour/assets/example.json)

**[七种预设](skills/floorplan-creative-styles/references/style-presets.md)** 共用同一个入口 `$floorplan-creative-styles`。可选赛博朋克雨夜、糖果胶片、宋韵青绿雨雾、80 年代复古胶片、毛毡刺绣、折纸立体书和光追体素。

- **同户型做两种风格**　指定同一张图，保留墙体、门窗与相机路线，只换材质和声音。
- **宋韵＋精确定位**　先用 `$floorplan-creative-styles` 做干净的步行画面，再用 `$floorplan-precision-minimap-video` 按实际过门帧校准朱砂印框。
- **只修小地图**　直接使用定位技能，沿用现有剪辑，无需重做房间和镜头。

### 互动模型与建筑影片

[水彩建筑绘本与展示片](skills/storybook-architecture-film/SKILL.md) · `$storybook-architecture-film`

适合从外部观察整栋建筑，旋转、剖开、分层拆解，或导出带原创配乐的昼夜展示片。希望从门口走入室内时选上面的户型漫游。

[CAD 图纸起模与建筑漫游](skills/cad-plan-to-build-film/SKILL.md) · `$cad-plan-to-build-film`

从纸面平面图开始，沿墙线起模、分批封顶，再从白模过渡到带材质的成屋，沿中庭或真实门洞进入室内。可用 Blender 和 FFmpeg 从[示例 DXF](skills/cad-plan-to-build-film/assets/courtyard-house.dxf)生成可编辑工程和 MP4。[换图与图层要求](skills/cad-plan-to-build-film/references/cad-input.md) · [分镜与渲染命令](skills/cad-plan-to-build-film/references/production.md)

[立面图转写实建筑短片](skills/elevation-to-street-film/SKILL.md) · `$elevation-to-street-film`

将带标注的建筑立面图同构图转成写实街景，推进至入口或橱窗，可切到室内活动。[咖啡店样片拆解](skills/elevation-to-street-film/references/reference-breakdown.md) · [换图制作与提示词](skills/elevation-to-street-film/references/production.md)

[OpenHouse 地标立体卡](skills/openhouse-landmark-card/SKILL.md) · `$openhouse-landmark-card`

将地标做成可以从纸面立起的互动明信片，支持昼夜切换、局部特写与竖屏视频。包含[深圳春笋示例](skills/openhouse-landmark-card/examples/shenzhen/README.md)和[保留原画面的音轨替换脚本](skills/openhouse-landmark-card/scripts/replace_audio.py)。

## 2 · 产品视频

[产品发布片导演](skills/launch-film-director/SKILL.md) · `$launch-film-director`

将录屏和产品操作串成演示，处理镜头衔接、配乐和声画节奏。可用 [FFmpeg 局部检测脚本](skills/launch-film-director/scripts/check_cadence.py) 定位疑似卡顿。

## 3 · 开发与任务管理

[Codex 任务预算与验收](skills/codex-task-budget/SKILL.md) · `$codex-task-budget`

选择推理强度、控制输入规模、定义长任务的停止条件。用[离线计算器](skills/codex-task-budget/scripts/compare_costs.py)比较单次费用和每个通过验收的任务成本。

## 4 · 媒体下载

[抖音视频与图文下载](skills/douyin-download/SKILL.md) · `$douyin-download`

从抖音分享短链批量下载视频和图文，核验视频时长与分辨率，并记录作品元数据和下载状态。

## 5 · 写实视频

[AI 写实视频重制](skills/ai-realistic-video-remake/SKILL.md) · `$ai-realistic-video-remake`

用已有视频保留主角的动作、口型、对白和反应，按角色参考图重绘面容，替换写实环境并重排字幕。可只换景或只改人物，支持先导出局部试片。[安装与运行](skills/ai-realistic-video-remake/references/run.md) · [镜头与表演](skills/ai-realistic-video-remake/references/direction.md)

## 6 · 社媒内容创作

[X 视频转发深度解读](skills/x-video-repost-commentary/SKILL.md) · `$x-video-repost-commentary`

复制他人 X 视频链接嵌入主帖并撰写高互动中文二创解读，提炼自 `@cfenghub` 430 条实战推文。涵盖 6 大解读流派、五段式黄金骨架、零外链/零 Hashtag 算法红线与评论区自续帖。[技巧库与模板](skills/x-video-repost-commentary/references/patterns-and-templates.md) · [高曝范文库](skills/x-video-repost-commentary/references/examples-archive.md)

[X 兴雨爆款短帖话术](skills/x-rainy-viral-copy/SKILL.md) · `$x-rainy-viral-copy`

学习并复用 `@YxzRainy`（兴雨）的简中 AI/科技圈 X 高互动短帖模式（2,300+ 条主贴实证，中位 81 字，单条最高 341 万曝光）。涵盖 8 大爆款话术公式、热点「一鱼五吃」连击矩阵、省略号/Emoji 语言指纹与防封自检。[话术公式与模板](skills/x-rainy-viral-copy/references/rhetoric-formulas.md) · [高曝原文库](skills/x-rainy-viral-copy/references/viral-examples.md)

---

## 使用与维护

- 打开对应的 `SKILL.md` 阅读流程。安装或复制时取完整的 `skills/<技能名>/` 目录，连同其中的提示词、脚本和素材。安装后可用 `$技能名` 明确指定。
- [分层目录](catalog.json)按领域、交付物和角色组织。主入口、专项、可选合成表示选择关系，不要求依次加载，也不改变宿主的自动调用策略。每个技能保留独立路径。
- 部分建筑工作流整理自 Gemini。制作成图和视频需要相应的图像、视频续写或三维渲染能力，具体依赖见各技能。只需要分镜或提示词时可直接使用文字流程。
- 新增技能时，在对应目录写好 `SKILL.md` 的 `name` 和 `description`，同步更新本页与分层目录。同一流程下只改变材质、灯光与声音的变体放入该技能的 `references/`。
