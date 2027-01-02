# Agent Skills · 技能库

[中英对照与调用示例 · Bilingual guide](SKILLS.md) · [分层目录 JSON](catalog.json) · [安装与维护](#安装与维护)

[户型漫游](#户型漫游) · [建筑与室内展示](#建筑与室内展示) · [视频制作与素材](#视频制作与素材) · [X 内容创作](#x-内容创作) · [跨平台选题](#跨平台选题) · [公众号写作](#公众号写作) · [InkFlow 写作技能](#inkflow-写作技能) · [开发与任务管理](#开发与任务管理)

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
| 让城市夜景随音乐逐拍亮起 | [点亮城市](skills/cy-city-lightup/SKILL.md) | 先确认八张实景照片，再按自备音轨依次点亮桥灯、楼群和塔冠，导出 2K 短片和审片图。[安装与运行](skills/cy-city-lightup/README.md) · [选片指南](skills/cy-city-lightup/references/photo-curation-guide.md) · [编排手册](skills/cy-city-lightup/references/choreography-schema.md) |
| 把故事做成无旁白卡点动画 | [卡点故事动画工作流](skills/beat-animation-workflow/SKILL.md) | 从拆片、选题、剧本、选曲做到渲染和复盘。渲染需另装 [Beat Story](https://github.com/QuadeFlux/beat-story)。[剧本格式](skills/beat-animation-workflow/references/story.md) · [拆片指南](skills/beat-animation-workflow/references/breakdown.md) · [声画对齐脚本](skills/beat-animation-workflow/scripts/av_sync.py) |
| 用代码做 3D 组装短片 | [Blender 代码短片](skills/blender-code-film/SKILL.md) | 先出静帧定画面，再做一镜到底动画、合成声音并用 Colab 渲染 1080P。需要 Blender、ffmpeg 和已登录的 Colab 命令行，附可直接运行的小亭子模板。[静帧与质感](skills/blender-code-film/references/look.md) · [Colab 用时与费用](skills/blender-code-film/references/colab.md) · [《漏刻》源码](skills/blender-code-film/references/louke/README.md) |

## X 内容创作

**写帖、改帖、配文，都从 [`$x-copywriting`](skills/x-copywriting/SKILL.md) 开始。** 它按素材选写法，写完再查事实、套话和字数。点名某种风格、写长文或做排期时，再用下面的专项。

> 用 `$x-copywriting` 给这段 Blender 演示配一条 X 帖。作者说渲染了 6 小时，工程文件公开在 GitHub。写清工序，附首评。

| 环节 | 技能 | 什么时候用 |
| --- | --- | --- |
| **文案入口** | [X 中文文案](skills/x-copywriting/SKILL.md) | 六种帖型，含首评、回复和改稿。[帖型拆解](skills/x-copywriting/references/shapes.md) · [改稿](skills/x-copywriting/references/rewrite.md) · [数据依据](skills/x-copywriting/references/evidence.md) |
| 短帖风格 | [兴雨风格短帖](skills/x-rainy-viral-copy/SKILL.md) | 要一句梗、截图配一句话或反转。[八种写法](skills/x-rainy-viral-copy/references/rhetoric-formulas.md) · [热点跟进](skills/x-rainy-viral-copy/references/hotspots.md) |
| 视频风格 | [CF 长风式视频解读](skills/x-video-repost-commentary/SKILL.md) | 引用别人的视频，或对照原帖学写法。[实操课](skills/x-video-repost-commentary/references/cfeng-video.md) · [111 组对照案例](skills/x-video-repost-commentary/references/pairs.md) · [离线练习页（下载后打开）](skills/x-video-repost-commentary/assets/practice.html) |
| 长文 | [X 中文长文与引用短帖](skills/x-viral-longform/SKILL.md) | 把笔记写成 X Articles，或给文章写五行导语。[选题公式](skills/x-viral-longform/references/topic-formulas.md) · [分步提示词](skills/x-viral-longform/references/prompts.md) |
| 找题 | [X 选题雷达](skills/omniviral-radar/SKILL.md) | 从 Reddit、YouTube 和 TikTok 找带出处的题目。[离线样例数据](skills/omniviral-radar/examples/claude-code.json) |
| 批量找视频 | [长风式选题邮件](skills/x-cfeng-digest/SKILL.md) | 筛选 X 近期热门视频，去重后生成草稿。仅在明确要求时发邮件。[批次格式和命令](skills/x-cfeng-digest/references/batch.md) |
| 运营 | [X 运营 · 卧云主帖拆解](skills/x-levi-ops/SKILL.md) | 定位、连载、排期和复盘。[案例拆解](skills/x-levi-ops/references/study.md) · [排期与复盘示例](skills/x-levi-ops/references/workshop.md) |

写法建议来自三个中文 AI 账号的 2,891 条主帖。例如，写清工具链的帖子在其中两个号里约有两倍曝光，结尾提问则没有增益。手上有自己的推文归档，可以用[统计脚本](skills/x-copywriting/scripts/study_archive.py)重算。

每个目录都能单独安装。选题雷达通过 Monid CLI 检索，只用确认零价的接口，查询词会发给第三方服务。选题邮件的脚本需要 Python 3.10+ 和 Node.js，历史记录保存在本地，实际发送需要已授权的邮箱。

## 跨平台选题

给小红书、Threads 或短视频找题，用[自媒体选题联想法](skills/viral-content-ideation/SKILL.md)。它把「熟悉入口 × 意外连结 × 共同情绪」配对成选题，也能写脚本、改稿和复盘。

## 公众号写作

从 [`$gzh-daily-editor`](skills/gzh-daily-editor/SKILL.md) 开始，附上一段口述、一份笔记或半篇草稿。完整流程需要把下表的 11 个目录并排安装。只用其中一项时，可单独安装对应的专项技能。

> 用 `$gzh-daily-editor` 把这份实测记录写成 600 字的公众号文章。保留原话，没计时的地方不要写节省了多少时间。给我三个标题和排版预览。

| 环节 | 技能 | 用途 |
| --- | --- | --- |
| 主入口 | [公众号日更编辑](skills/gzh-daily-editor/SKILL.md) | 从口述、草稿到整篇预览，按需衔接下面十个环节。 |
| 账号定位 | [账号定位](skills/gzh-positioning/SKILL.md) | 从作品反推读者需要，写简介、欢迎语和菜单。 |
| 赛道分析 | [赛道分析](skills/baokuan-article-analysis/SKILL.md) | 用本地 CSV 或线上样本比较多个方向，生成 HTML 和 JSON。 |
| 热门样本 | [热门文章样本](skills/gzh-explosive-content-detector/SKILL.md) | 按主题筛选低粉高阅读等榜单样本，标明日期与数据缺口。 |
| 长文 | [长文与局部补写](skills/gzh-longform-writer/SKILL.md) | 按素材选择六种写法，也可以只补指定的空缺。 |
| 短文 | [公众号短文](skills/gzh-short-post/SKILL.md) | 把一次观察或长稿压成一个有证据的判断。 |
| 标题 | [标题筛选](skills/baokuan-title-generator/SKILL.md) | 从正文核对标题承诺，按用途比较候选和风险。 |
| 头图 | [横版头图](skills/space-gzh-cover/SKILL.md) | 按 2.35:1 构图，核对方形裁切与缩略图的可读性。 |
| 图表 | [图表配图](skills/space-chart-image/SKILL.md) | 把步骤、系统结构或对比信息做成有图注的配图。 |
| 关系图 | [逻辑关系图](skills/space-text-logic-diagram/SKILL.md) | 从段落中提取关系，生成可编辑的 SVG 和独立页面。 |
| 排版 | [整篇排版](skills/space-wechat-layout/SKILL.md) | Markdown 转离线预览，切换手机宽度，单独复制正文。 |
| 分阶段项目版 | [公众号日更工作流](skills/gzh-daily-workflow/SKILL.md) | 可单独安装。每步存成文件，记录你的确认，中断后接着做，发布前检查留空、事实和封面。日常写稿优先用上面的主入口。 |

[示例稿](skills/space-wechat-layout/assets/example.md) · [离线排版示例（下载后打开）](skills/space-wechat-layout/assets/example.html) · [CSV 表头](skills/baokuan-article-analysis/references/topics.csv) · [实操与复盘](skills/gzh-daily-editor/references/workshop.md) · [来源与许可](WECHAT-NOTICES.md)

脚本建议使用 Python 3.10 或更高版本，封面检查另需 Pillow。两项在线选题工具共用第三方服务 `onetotenvip.com`，只发送公开检索词、起始日期和固定来源标识。服务不可用时，可用自己的 CSV 离线分析。文稿和预览留在本地，图片需在微信后台另行上传。

## InkFlow 写作技能

55 个独立技能，按写作环节挑选。每个目录内的 `SKILL.md` 可直接导入 InkFlow，使用其他智能体时可复制整个目录。[查看中英调用示例](SKILLS.md#inkflow)

> 用 `$inkflow-interview` 把这份修表师访谈按话题整理成问答稿，合并重复问题，保留原话。

38 个开源技能各自附有 [MIT 许可](skills/inkflow-voice/LICENSE.txt)。该许可只覆盖开源组的技能文本，另列的 17 个内置技能不在其中。

### 开源技能（38）

| 环节 | 技能 |
| --- | --- |
| 选题 | [选题矩阵](skills/inkflow-topic-matrix/SKILL.md) · [标题实验室](skills/inkflow-headlines/SKILL.md) · [读者问题库](skills/inkflow-questions/SKILL.md) · [寻找新角度](skills/inkflow-angle/SKILL.md) · [系列专栏规划](skills/inkflow-series/SKILL.md) |
| 写作 | [公众号深度长文](skills/inkflow-longform/SKILL.md) · [小红书实用笔记](skills/inkflow-social-notes/SKILL.md) · [新概念讲解](skills/inkflow-explain/SKILL.md) · [实践复盘](skills/inkflow-practice/SKILL.md) · [访谈转文章](skills/inkflow-interview/SKILL.md) · [一周观察](skills/inkflow-weekly/SKILL.md) · [播客精读](skills/inkflow-podcast/SKILL.md) · [横向评测](skills/inkflow-compare/SKILL.md) · [60 秒口播](skills/inkflow-short-script/SKILL.md) · [书影音札记](skills/inkflow-review/SKILL.md) · [人物小传](skills/inkflow-portrait/SKILL.md) · [零基础教程](skills/inkflow-tutorial/SKILL.md) · [田野观察](skills/inkflow-field/SKILL.md) · [独立产品发布](skills/inkflow-launch/SKILL.md) · [研究笔记](skills/inkflow-research/SKILL.md) · [多文档综述](skills/inkflow-digest/SKILL.md) |
| 编辑 | [中文去 AI 味](skills/inkflow-voice/SKILL.md) · [事实核对](skills/inkflow-source-check/SKILL.md) · [开场三句](skills/inkflow-hook/SKILL.md) · [段落衔接](skills/inkflow-bridge/SKILL.md) · [精简三成](skills/inkflow-compress/SKILL.md) · [有用的结尾](skills/inkflow-end/SKILL.md) · [发布前校对](skills/inkflow-qa-check/SKILL.md) |
| 配图 | [杂志感封面](skills/inkflow-cover/SKILL.md) · [数据图解](skills/inkflow-charts/SKILL.md) · [镜头脚本](skills/inkflow-storyboard/SKILL.md) · [概念配图](skills/inkflow-visual-metaphor/SKILL.md) · [教程配图规划](skills/inkflow-how-to-image/SKILL.md) |
| 排版 | [邮件通讯](skills/inkflow-newsletter/SKILL.md) · [3:4 图文卡片](skills/inkflow-carousel/SKILL.md) · [手机阅读优化](skills/inkflow-mobile/SKILL.md) · [事件时间线](skills/inkflow-timeline/SKILL.md) · [短帖串联](skills/inkflow-thread/SKILL.md) |

### 内置技能（17）

| 环节 | 技能 |
| --- | --- |
| 选题 | [确定读者](skills/inkflow-audience/SKILL.md) · [从数据找选题](skills/inkflow-facts/SKILL.md) |
| 写作 | [素材成稿](skills/inkflow-outline/SKILL.md) · [个人随笔](skills/inkflow-personal/SKILL.md) · [行动清单](skills/inkflow-checklist/SKILL.md) · [晨间简报](skills/inkflow-brief/SKILL.md) · [常见问题](skills/inkflow-faq/SKILL.md) · [月度复盘](skills/inkflow-retrospect/SKILL.md) |
| 编辑 | [论据梳理](skills/inkflow-points/SKILL.md) · [错字与标点](skills/inkflow-proof/SKILL.md) · [术语表](skills/inkflow-glossary/SKILL.md) |
| 配图 | [手绘插画提示词](skills/inkflow-outline-image/SKILL.md) · [摄影构图](skills/inkflow-photo/SKILL.md) · [封面短句](skills/inkflow-cover-text/SKILL.md) |
| 排版 | [引文摘录](skills/inkflow-quotes/SKILL.md) · [公众号排版](skills/inkflow-wechat/SKILL.md) · [链接整理](skills/inkflow-links/SKILL.md) |

## 开发与任务管理

[UI 布局与间距](skills/ui-layout/SKILL.md)能从截图或代码中找出留白不一致、窄屏溢出和分栏过早的问题。按项目选用 [Apple HIG 与 Material 3](skills/ui-layout/references/adaptive.md)、[Fluent 2、Carbon 与 Atlassian 间距表](skills/ui-layout/references/spacing.md)或 [Ant Design 24 栏栅格](skills/ui-layout/references/grid.md)。用[离线栅格试算器](skills/ui-layout/assets/grid.html)（下载后打开）查看每列实际宽度和换列时机。

> 用 `$ui-layout` 检查这个仪表盘。侧栏展开后卡片里的金额换行了，每张卡至少需要 280px。保留侧栏，给出换列条件和复测宽度。

[Codex 任务预算与验收](skills/codex-task-budget/SKILL.md)适合在长任务开始前选推理强度、缩减输入、约定停止条件。用[离线计算器](skills/codex-task-budget/scripts/compare_costs.py)和自己的费率，比较单次调用成本与完成一次合格交付的成本。

## 安装与维护

1. 点击技能名查看 `SKILL.md`。将整个 `skills/<技能名>/` 目录复制到宿主的技能目录，保留随附的脚本、素材和参考文件。需要多个技能协作时，按对应章节说明并排安装。
2. 在支持显式调用的宿主中输入 `$技能名`，附上材料和目标。可从[中英对照表](SKILLS.md)挑选示例。部分建筑流程整理自 Gemini，实际出图、视频续写或三维渲染需要相应工具。只要分镜或提示词时可直接说明。
3. 新增技能时，保持目录名与 `SKILL.md` 中的 `name` 一致，补齐 `description` 和 `agents/openai.yaml`，同步更新本页、双语示例和 [catalog.json](catalog.json)。同一流程下的材质、灯光和声音变体放在 `references/`。
4. 多个技能共用的文件只改 `shared/` 里的那一份，再运行 `python3 scripts/sync_shared.py` 写入各技能。哪份文件进哪个技能，由 [shared/manifest.json](shared/manifest.json) 决定。
5. 一个领域有多个技能时，指定一个主入口，专项的 `description` 写清什么时候用它、什么时候回主入口。引用其他技能用 `../技能名/SKILL.md`，不写本机安装路径。
6. 在仓库根目录运行 `python3 scripts/check_catalog.py` 检查目录、调用名、双语条目、本地链接、共用文件和安装路径。检查工具需要 Python 3 和 PyYAML，可在虚拟环境中运行 `python3 -m pip install PyYAML` 安装依赖。
