# 技能速查 · Skill guide

[首页 · Home](README.md) · [漫游 · Tours](#tours) · [建筑 · Architecture](#architecture) · [视频 · Video](#video) · [写作 · Writing](#writing) · [公众号 · WeChat](#wechat) · [开发 · Development](#development) · [JSON](catalog.json)

**用法**　点击第一列查看工作流。安装时复制完整的 `skills/<技能名>/` 文件夹。使用时把第一列的调用名放在中文或英文示例前，附上对应素材。

**How to use**　Open a skill in the first column and copy its entire `skills/<name>/` folder into your agent’s skills directory. Start your request with the listed `$name`, add a prompt in either language, and attach the source material.

渲染、下载和剪辑所需的工具见各技能的 `SKILL.md`。也可以只要分镜、提示词或草稿。

Check each `SKILL.md` for rendering, download, or editing tools. You can also ask for just a storyboard, a prompt, or a draft.

> `$windhouse-3d-tour` 把这张户型图做成可在手机上自由走动的离线网页。
>
> `$windhouse-3d-tour` Turn this floor plan into an offline tour I can explore on my phone.

<a id="tours"></a>

## 户型漫游 · Floor plan tours

自由走动选互动网页，固定路线选全屋漫游。要演示选楼层和拖动时间看昼夜，选看房短片。已有剪辑只需校准地图时，直接用最后一项。

Choose a web tour for free movement, a guided walkthrough for a fixed route, or a property tour video to demonstrate floor selection and lighting controls. For a finished cut with a drifting map, go straight to the last row.

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$floorplan-3d-walkthrough`](skills/floorplan-3d-walkthrough/SKILL.md) | **全屋漫游**　先标清中文房名，再沿实际门洞拍一段 20 秒漫游，右下角高亮当前房间。 | **Guided walkthrough** — Label the rooms in Chinese, then make a 20-second tour through the actual doorways. Highlight the current room in the bottom-right map. |
| [`$windhouse-3d-tour`](skills/windhouse-3d-tour/SKILL.md) | **互动看房**　做一套暖木色的家，让我用手机摇杆从玄关走到阳台，途中能切换昼夜。 | **Interactive home** — Build a warm wood interior. Let me walk from the entry to the balcony with a mobile joystick and switch between day and night. |
| [`$interactive-property-film`](skills/interactive-property-film/SKILL.md) | **选层看房短片**　把视频里的楼换成湖畔住宅。跟着手势选中顶层，进入客厅，拖动滑块让窗外从白天变成夜晚。导出横屏界面和竖屏实拍合成两版 MP4。 | **Property tour video** — Replace the building in this clip with a lakeside residence. Follow the trackpad gestures to select the top floor, enter the living room, and slide from day to night. Export the interface as a landscape MP4 and composite it onto the laptop screen in a portrait MP4. |
| [`$anime-floorplan-walkthrough`](skills/anime-floorplan-walkthrough/SKILL.md) | **日系手绘**　让白纸上的平面图折成一间屋子，再推门走进洒满阳光的手绘客厅。 | **Hand-drawn tour** — Fold the paper plan into a house, then open the door into a sunlit living room in a Japanese animation style. |
| [`$lego-floorplan-stopmotion`](skills/lego-floorplan-stopmotion/SKILL.md) | **积木定格**　在绿色底板上逐块拼起这套房子。每块落下时加一声咔哒，再切入微距漫游。 | **Brick stop motion** — Assemble the house brick by brick on a green baseplate. Sync a click to each placement, then cut to a macro tour. |
| [`$floorplan-creative-styles`](skills/floorplan-creative-styles/SKILL.md) | **风格对比**　用同一张图和同一条路线做宋韵青绿、毛毡刺绣两版，镜头都在窗边停两秒。 | **Style comparison** — Use the same plan and route for two versions, one in Song dynasty blue-green landscape style and one in embroidered felt. Pause by the window for two seconds in both. |
| [`$floorplan-precision-minimap-video`](skills/floorplan-precision-minimap-video/SKILL.md) | **小地图校准**　沿用这条成片。镜头跨过卧室门槛的那一帧再切换高亮，并校准朝向。 | **Minimap correction** — Keep this cut. Switch the highlight on the frame where the camera crosses the bedroom threshold and correct the viewing direction. |

[在线漫游 · Live tour](https://degeninbtc.github.io/windhouse/) · [七种预设 · Seven styles](skills/floorplan-creative-styles/references/style-presets.md)

<a id="architecture"></a>

## 建筑与室内展示 · Architecture and interiors

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$isometric-interior-comic-board`](skills/isometric-interior-comic-board/SKILL.md) | **室内图版**　把书房实景和轴测漫画剖面排在同一页，用中英文标注桌宽和通道净宽。 | **Interior board** — Pair a realistic study view with an isometric comic cutaway on one sheet. Label the desk width and clear aisle width in Chinese and English. |
| [`$cad-plan-to-build-film`](skills/cad-plan-to-build-film/SKILL.md) | **平面图起模**　从这份 DXF 的墙线升起白模，逐步加上材质，最后让镜头沿中庭进入客厅。 | **From CAD to a finished building** — Raise an untextured model from the DXF wall lines, add materials in stages, then move through the courtyard into the living room. |
| [`$elevation-to-street-film`](skills/elevation-to-street-film/SKILL.md) | **立面变街景**　让咖啡店立面图过渡到写实街景。保持门窗对齐，镜头停在橱窗前。 | **Street reveal** — Transition from the café elevation to a realistic street view. Keep the doors and windows aligned and stop at the storefront window. |
| [`$storybook-architecture-film`](skills/storybook-architecture-film/SKILL.md) | **建筑绘本**　把钟楼做成可旋转的水彩模型，再导出 30 秒配乐短片，展示剖面与灯光亮起的过程。 | **Architectural storybook** — Make a rotatable watercolor model of the clock tower. Export a 30-second film with music, a cutaway, and the lights coming on. |
| [`$openhouse-landmark-card`](skills/openhouse-landmark-card/SKILL.md) | **立体明信片**　让地标从纸面立起，点按切换夜景，再点一下折回卡片。 | **Pop-up postcard** — Make the landmark rise from the page. Let me tap to see it at night and tap again to fold it flat. |

[DXF 图层要求 · DXF layers](skills/cad-plan-to-build-film/references/cad-input.md) · [深圳春笋 · Shenzhen example](skills/openhouse-landmark-card/examples/shenzhen/README.md)

<a id="video"></a>

## 视频制作与素材 · Video and media

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$launch-film-director`](skills/launch-film-director/SKILL.md) | **产品演示**　把录屏剪成 30 秒发布片。保留点击到结果出现的完整过程，列出卡顿的时间码。 | **Product demo** — Cut this screen recording into a 30-second launch film. Show the entire sequence from click to result and flag any stutters by timecode. |
| [`$ai-realistic-video-remake`](skills/ai-realistic-video-remake/SKILL.md) | **原片换景**　用这张背景图替换口播的背景，保留原声和表情。先导出三秒试片，检查发丝边缘。 | **Background replacement** — Replace the background in this talking-head clip with the supplied image. Keep the voice and expressions. Export a three-second test to check the hair edges. |
| [`$douyin-download`](skills/douyin-download/SKILL.md) | **抖音归档**　按这份短链清单保存视频和图文，核验视频分辨率，在清单里标出失败项。 | **Douyin archive** — Save the videos and photo posts from these share links. Verify video resolution and flag failed items in the manifest. |
| [`$cy-city-lightup`](skills/cy-city-lightup/SKILL.md) | **点亮城市**　用我提供的音乐做一条深圳卡点短片。先给我看八张编号实景照，确认后让桥灯和摩天轮沿着节拍亮起，最后点亮春笋塔冠。 | **City lights** — Set a short film of Shenzhen to my music. Show me eight numbered photos for approval first. Then light up the bridge and Ferris wheel in time with the beat, finishing at the tip of China Resources Tower. |
| [`$beat-animation-workflow`](skills/beat-animation-workflow/SKILL.md) | **卡点故事动画**　把“甲方说只改一处”做成 20 秒无旁白动画，反转踩在重拍上。先给我剧本确认。 | **Beat-synced story** — Turn “the client only wants one small change” into a 20-second animation without narration. Land the twist on the strongest beat and show me the script first. |
| [`$blender-code-film`](skills/blender-code-film/SKILL.md) | **代码短片**　做一个 10 秒短片，灯塔从图纸上一块块搭起来，天黑后亮灯。先给我看三张静帧。 | **Film from code** — Make a 10-second film of a lighthouse assembling piece by piece from its blueprint, then lighting up at dusk. Show me three still frames first. |

下载脚本会将抖音短链发送至第三方服务 `api.bugpk.com`。

The downloader sends Douyin share links to a third-party service, `api.bugpk.com`.

<a id="writing"></a>

## X 内容创作 · Writing for X

选题雷达查站外素材，选题邮件查 X 热门视频。已有材料时，可以直接选对应的写作技能。

Use the radar for sources outside X and the digest for trending videos on X. If you already have material, go straight to a writing skill.

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$omniviral-radar`](skills/omniviral-radar/SKILL.md) | **选题雷达**　查找海外用户使用 Claude Code 时反复遇到的问题。选一个值得实测的中文选题，附上出处。 | **Topic radar** — Find recurring problems people report when using Claude Code. Suggest one experiment for a Chinese X post and link to the sources. |
| [`$x-cfeng-digest`](skills/x-cfeng-digest/SKILL.md) | **视频选题邮件**　从过去 24 小时的 X 视频里选 5 个不同的开发项目，排除往期推荐，写中文主帖和邮件草稿，先不发送。 | **Video digest** — Pick five distinct development projects from X videos posted in the past 24 hours. Exclude past picks and draft the Chinese posts and email for review. Leave the email unsent. |
| [`$x-video-repost-commentary`](skills/x-video-repost-commentary/SKILL.md) | **视频引用配文**　按 CF 长风的写法，挑一个值得回看的动作写中文主帖。末行附原视频链接，找到实用资料再写首评。 | **Video commentary** — Draft a Chinese X post about one moment worth replaying. Put the source video link on the last line and add a first reply only if you find useful resources. |
| [`$x-rainy-viral-copy`](skills/x-rainy-viral-copy/SKILL.md) | **兴雨风格短帖**　根据这张 AI 产品更新截图写三条中文短帖，分别从价格、使用场景和意外变化切入。 | **Rainy-style short posts** — Write three short Chinese posts about this AI product update screenshot. Cover price, a use case, and a surprising change, one angle per post. |
| [`$x-viral-longform`](skills/x-viral-longform/SKILL.md) | **中文长文**　我想把这份开源项目复盘写成 X 长文。先给三个切入点，标出还缺哪些实测数据，等我选定再列提纲。 | **Chinese X article** — Turn my open-source project notes into an article in Chinese. Propose three angles and flag missing test data. Wait for my choice before outlining. |
| [`$x-levi-ops`](skills/x-levi-ops/SKILL.md) | **X 运营**　用这组深圳春笋的日景和夜景图写中文主帖与首评。根据读者可能提出的问题，安排下一次对照测试。 | **X series planning** — Write a Chinese post and first reply using these day and night views of Shenzhen’s Spring Bamboo tower. Plan the next comparison around likely reader questions. |

<a id="wechat"></a>

## 公众号写作 · WeChat Official Accounts

完整工作流请将以下 11 个目录装在同一层级。单独排版或写作可只安装对应专项技能。

Install all 11 folders side by side for the complete workflow. For individual tasks, install the relevant specialist skill.

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$gzh-daily-editor`](skills/gzh-daily-editor/SKILL.md) | **公众号日更编辑**　把这段口述写成公众号文章，给三个标题和可复制的排版，保留我没想通的问题。 | **Daily editor** — Turn this voice note into a Chinese WeChat article. Keep my open questions and give me three headlines and a copyable preview. |
| [`$gzh-positioning`](skills/gzh-positioning/SKILL.md) | **账号定位**　从这五篇文章提炼定位，给我简介、关注回复和有内容可挂的菜单。 | **Positioning** — Use these five articles to draft a profile, a welcome message and a menu that points to existing material. |
| [`$baokuan-article-analysis`](skills/baokuan-article-analysis/SKILL.md) | **赛道分析**　只用这份 CSV 比较 AI 实测和教程的分享表现，缺少的数据留空。 | **Topic analysis** — Compare shares for AI tests and tutorials using only this CSV. Keep missing counts distinct from zeros. |
| [`$gzh-explosive-content-detector`](skills/gzh-explosive-content-detector/SKILL.md) | **热门文章样本**　找过去七天关于 AI 制图的低粉高阅读文章，列出日期、原文和能借鉴的问题。 | **Article discovery** — Find posts on AI drawing from the past seven days with high readership relative to audience size. Include dates, sources and useful questions. |
| [`$gzh-longform-writer`](skills/gzh-longform-writer/SKILL.md) | **长文与局部补写**　只补这份稿子里的 xxx，原句和顺序不动。没证据的地方保留原空。 | **Long form** — Fill only the xxx gaps in this draft. Preserve sentence order and leave unsupported gaps open. |
| [`$gzh-short-post`](skills/gzh-short-post/SKILL.md) | **公众号短文**　用 500 字写清楚这一次实测，保留一个最说明问题的细节。 | **Short post** — Explain this test in 500 Chinese characters, keeping the most telling detail. |
| [`$baokuan-title-generator`](skills/baokuan-title-generator/SKILL.md) | **标题筛选**　给这篇稿子挑三个标题，指出正文里哪句话能兑现各自的承诺。 | **Headlines** — Suggest three headlines and identify the sentence that supports each promise. |
| [`$space-gzh-cover`](skills/space-gzh-cover/SKILL.md) | **横版头图**　为这篇文章做头图，确认方形分享预览里还能读到核心词。 | **Cover** — Make a wide article cover and check that the key phrase stays readable in the square crop. |
| [`$space-chart-image`](skills/space-chart-image/SKILL.md) | **图表配图**　把教程画成一张流程图，标清失败后从哪一步重新开始。 | **Chart illustration** — Draw a flowchart of this tutorial and show where to resume if a step fails. |
| [`$space-text-logic-diagram`](skills/space-text-logic-diagram/SKILL.md) | **逻辑关系图**　把这三段的递进关系画出来，保留适用条件，给可编辑的 HTML。 | **Logic diagram** — Diagram the reasoning in these paragraphs. Preserve the conditions and provide editable HTML. |
| [`$space-wechat-layout`](skills/space-wechat-layout/SKILL.md) | **整篇排版**　保留原文和链接，排成一份可复制到公众号的手机预览。 | **Layout** — Keep the text and links intact. Create an offline mobile preview with a button to copy the article body. |
| [`$gzh-daily-workflow`](skills/gzh-daily-workflow/SKILL.md) | **分阶段项目版**　为这篇文章建一个项目，每步等我确认，明天接着做。发布前检查没核实的数据。 | **Staged project** — Set up a project for this article. Wait for my approval at each stage so we can resume tomorrow, and flag unverified facts before publishing. |

两个在线榜单查询都使用 `onetotenvip.com`。若不想联网，可提供本地 CSV 给赛道分析技能。

Both online ranking tools query `onetotenvip.com`. For offline analysis, supply a local CSV to the topic analysis skill.

<a id="development"></a>

## 开发与任务管理 · Development and planning

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$ui-layout`](skills/ui-layout/SKILL.md) | **UI 布局与间距**　检查这个仪表盘。侧栏展开后卡片里的金额换行了。每张卡至少需要 280px，请算出何时换列，并沿用项目间距变量。 | **UI layout and spacing** — The amounts in these dashboard cards wrap when the sidebar opens. Each card needs at least 280px. Work out when to change the column count and reuse the project’s spacing tokens. |
| [`$codex-task-budget`](skills/codex-task-budget/SKILL.md) | **任务预算**　根据这两轮迁移的用量、费率和通过数，比较每次通过验收的成本，给出下一轮的停止条件。 | **Task budget** — Use the usage figures, rates, and pass counts from these two migration runs to compare cost per accepted task. Set a stopping rule for the next run. |

[返回首页 · Back to README](README.md)
