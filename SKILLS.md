# 技能速查 · Skill guide

[首页 · Home](README.md) · [漫游 · Tours](#tours) · [建筑 · Architecture](#architecture) · [视频 · Video](#video) · [写作 · Writing](#writing) · [公众号 · WeChat](#wechat) · [InkFlow](#inkflow) · [开发 · Development](#development) · [JSON](catalog.json)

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

写帖和改帖从第一行的文案入口开始。没有素材时，用选题雷达查站外，用选题邮件查 X 热门视频。点名某种风格、写长文或做连载，再选对应的专项。

Start with the first row to write or edit a post. Without material, use the radar for sources outside X and the digest for trending videos on X. Pick a specialist for a named style, an article, or a series.

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$x-copywriting`](skills/x-copywriting/SKILL.md) | **X 文案入口**　给这段 Blender 演示配一条中文 X 帖。写清工序，指出最值得回看的一秒，附首评。 | **X copywriting** — Write a Chinese X post for this Blender demo. Spell out the toolchain, point to the one second worth replaying, and draft the first reply. |
| [`$omniviral-radar`](skills/omniviral-radar/SKILL.md) | **选题雷达**　查找海外用户使用 Claude Code 时反复遇到的问题。选一个值得实测的中文选题，附上出处。 | **Topic radar** — Find recurring problems people report when using Claude Code. Suggest one experiment for a Chinese X post and link to the sources. |
| [`$x-cfeng-digest`](skills/x-cfeng-digest/SKILL.md) | **视频选题邮件**　从过去 24 小时的 X 视频里选 5 个不同的开发项目，排除往期推荐，写中文主帖和邮件草稿，先不发送。 | **Video digest** — Pick five distinct development projects from X videos posted in the past 24 hours. Exclude past picks and draft the Chinese posts and email for review. Leave the email unsent. |
| [`$x-video-repost-commentary`](skills/x-video-repost-commentary/SKILL.md) | **视频引用配文**　按 CF 长风的写法，挑一个值得回看的动作写中文主帖。末行附原视频链接，找到实用资料再写首评。 | **Video commentary** — Draft a Chinese X post about one moment worth replaying. Put the source video link on the last line and add a first reply only if you find useful resources. |
| [`$x-rainy-viral-copy`](skills/x-rainy-viral-copy/SKILL.md) | **兴雨风格短帖**　根据这张 AI 产品更新截图写三条中文短帖，分别从价格、使用场景和意外变化切入。 | **Rainy-style short posts** — Write three short Chinese posts about this AI product update screenshot. Cover price, a use case, and a surprising change, one angle per post. |
| [`$x-viral-longform`](skills/x-viral-longform/SKILL.md) | **中文长文**　我想把这份开源项目复盘写成 X 长文。先给三个切入点，标出还缺哪些实测数据，等我选定再列提纲。 | **Chinese X article** — Turn my open-source project notes into an article in Chinese. Propose three angles and flag missing test data. Wait for my choice before outlining. |
| [`$x-levi-ops`](skills/x-levi-ops/SKILL.md) | **X 运营**　用这组深圳春笋的日景和夜景图写中文主帖与首评。根据读者可能提出的问题，安排下一次对照测试。 | **X series planning** — Write a Chinese post and first reply using these day and night views of Shenzhen’s Spring Bamboo tower. Plan the next comparison around likely reader questions. |
| [`$viral-content-ideation`](skills/viral-content-ideation/SKILL.md) | **自媒体选题**　围绕“第一次装修”想 5 个小红书选题，写明标题、连结点和触发的情绪，再推荐一个。 | **Content ideation** — Suggest five Xiaohongshu topics about a first home renovation. Give each a title, the unexpected connection, and the emotion it taps, then recommend one. |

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

<a id="inkflow"></a>

## InkFlow 写作技能 · InkFlow writing skills

先选写作环节，再把调用名和示例放在一起，换成自己的素材。每项都能单独使用。[按来源查看](README.md#inkflow-写作技能)

Choose a task and combine its command with either example. Replace the sample material with your own. Each skill works independently.

### 选题 · Topic planning

| 调用名 · Skill | 中文示例 | English example |
| --- | --- | --- |
| [`$inkflow-topic-matrix`](skills/inkflow-topic-matrix/SKILL.md) | 围绕骑车通勤给三类读者各拟一个选题，按现有证据的充分程度排序。 | Pitch one cycling commute story for each of three reader groups. Rank them by the strength of the available evidence. |
| [`$inkflow-headlines`](skills/inkflow-headlines/SKILL.md) | 给这篇旧屋改造稿拟四种不同角度的标题，标出正文里支持每个标题的段落。 | Write four headlines for this renovation story from different angles. Point to the passage that supports each one. |
| [`$inkflow-questions`](skills/inkflow-questions/SKILL.md) | 将这批读者评论匿名归类，统计相同问题出现的次数，每类推荐一个选题。 | Anonymize these reader comments, group similar questions, count how often they recur and pitch a story for each group. |
| [`$inkflow-angle`](skills/inkflow-angle/SKILL.md) | 看看现有的自助结账报道漏了哪些人，提出三个新问题并列出需要采访的对象。 | Identify whose experiences are missing from this self-checkout coverage. Propose three fresh questions and list people to interview. |
| [`$inkflow-series`](skills/inkflow-series/SKILL.md) | 把手机摄影入门规划成四期专栏，按学习顺序安排，每期让读者完成一张作品。 | Plan a four-part beginner series on phone photography. Build skills in order and give readers one photo to complete in each installment. |
| [`$inkflow-audience`](skills/inkflow-audience/SKILL.md) | 帮我确定这篇租房验房指南写给谁，说明读者遇到的难题和读完能做的事。 | Define the audience for this rental inspection guide. Describe the problem readers face and what they should be able to do afterward. |
| [`$inkflow-facts`](skills/inkflow-facts/SKILL.md) | 对照收藏量中位数找出异常笔记，考虑发布时间和样本量后提出值得追问的选题。 | Find posts with unusually high or low saves relative to the median. Account for posting times and sample size, then suggest angles to investigate. |

### 写作 · Writing

| 调用名 · Skill | 中文示例 | English example |
| --- | --- | --- |
| [`$inkflow-longform`](skills/inkflow-longform/SKILL.md) | 用走访记录写一篇公众号长文，解释老书店为什么开始营业到深夜，每个判断都附上依据。 | Use these field notes to write a long WeChat article about why old bookstores are staying open late. Back up each claim. |
| [`$inkflow-social-notes`](skills/inkflow-social-notes/SKILL.md) | 把我的阳台种菜记录写成小红书笔记，列出步骤、花费和最容易踩的坑。 | Turn my balcony gardening diary into a Xiaohongshu post with steps, costs and the easiest mistake to make. |
| [`$inkflow-explain`](skills/inkflow-explain/SKILL.md) | 用超市排队的例子给新手讲清负载均衡，再说说这个类比哪里不适用。 | Explain load balancing to a beginner using supermarket checkout lines. Show where the analogy breaks down. |
| [`$inkflow-practice`](skills/inkflow-practice/SKILL.md) | 根据这两轮试课记录复盘到课率变化，设计一个只改一个条件的下一轮实验。 | Review attendance changes across these two rounds of trial classes. Design a follow-up test that changes just one variable. |
| [`$inkflow-interview`](skills/inkflow-interview/SKILL.md) | 把这份修表师访谈按话题整理成问答稿，合并重复问题，保留原话。 | Group this watchmaker interview by topic in a Q&A. Merge repeated questions and keep direct quotes verbatim. |
| [`$inkflow-weekly`](skills/inkflow-weekly/SKILL.md) | 把这些城市交通报道去重，写成本周通勤观察，附原始链接和下周追踪重点。 | Remove duplicate transit stories and write a weekly roundup for commuters with original links and one development to watch next week. |
| [`$inkflow-podcast`](skills/inkflow-podcast/SKILL.md) | 从带时间码的播客逐字稿里找出三个讨论转折，注明时间和发言人原话。 | Find three turning points in this timestamped podcast transcript. Include the time, speaker and exact words for each. |
| [`$inkflow-compare`](skills/inkflow-compare/SKILL.md) | 按同一套转写测试比较这三款录音工具的耗时、费用和准确度，注明没测到的项目。 | Compare time, cost and accuracy for these three recording tools using the same transcription test. Flag anything untested. |
| [`$inkflow-short-script`](skills/inkflow-short-script/SKILL.md) | 把这篇讲睡前刷手机的长文改成一分钟口播，用一个日常场景开头。 | Adapt this article about scrolling before bed into a one-minute spoken script. Open with an everyday scene. |
| [`$inkflow-review`](skills/inkflow-review/SKILL.md) | 从我笔记里的那段雨声写起，写一则影评，再找一个挑战我判断的细节。 | Open a short film review with the sound of rain in my notes. Find a detail that challenges my reading. |
| [`$inkflow-portrait`](skills/inkflow-portrait/SKILL.md) | 用这些采访材料写一篇人物小传，从她决定回乡开店的前一刻写起。 | Use these interviews to write a short profile. Start just before she decided to return home and open a shop. |
| [`$inkflow-tutorial`](skills/inkflow-tutorial/SKILL.md) | 把这份操作记录写成新手备份照片的教程，每步说明完成后能看到什么，最后教人验证备份。 | Turn these notes into a beginner’s guide to backing up photos. Describe what each step looks like when done and how to verify the backup. |
| [`$inkflow-field`](skills/inkflow-field/SKILL.md) | 把这些早市笔记按时间写成现场观察，分清亲眼所见、听来的说法和我的推测。 | Turn these morning market notes into a chronological field report. Distinguish what I saw, what I heard and what I inferred. |
| [`$inkflow-launch`](skills/inkflow-launch/SKILL.md) | 根据这份版本说明写一篇记账应用发布稿，演示第一次记账，讲清费用和限制。 | Use these release notes to introduce a budgeting app. Walk through logging the first expense and explain pricing and limitations. |
| [`$inkflow-research`](skills/inkflow-research/SKILL.md) | 用通俗的话解读这篇通勤与睡眠研究，说明样本、测量方法和哪些因果结论还不能下。 | Explain this commuting and sleep study in plain language. Cover the sample, measurements and causal claims the findings cannot support. |
| [`$inkflow-digest`](skills/inkflow-digest/SKILL.md) | 对照这三份社区调查，按问题归纳共识和分歧，逐项标注出处。 | Compare these three neighborhood surveys by question. Summarize where they agree and disagree and cite each finding. |
| [`$inkflow-outline`](skills/inkflow-outline/SKILL.md) | 用这几份会议记录和公告写一篇初稿，说明图书馆延长开放时间会影响哪些读者，文末附来源。 | Use these meeting notes and notices to draft an article on who will be affected by longer library hours. List sources at the end. |
| [`$inkflow-personal`](skills/inkflow-personal/SKILL.md) | 从笔记里第一次听见渡船汽笛的瞬间写起，讲讲我对这座城的看法怎么变了。 | Start with the moment I first heard the ferry horn in my notes. Write a personal essay about how my view of the city changed. |
| [`$inkflow-checklist`](skills/inkflow-checklist/SKILL.md) | 把这些办读书会的经验按先后整理成行动清单，写明每一步做到什么程度就算完成。 | Turn these book club tips into an ordered checklist. Say how to tell when each step is complete. |
| [`$inkflow-brief`](skills/inkflow-brief/SKILL.md) | 从今天的行业消息里选三条写成晨报，按影响大小排列并附原文链接。 | Pick three items from today’s industry news for a morning brief. Rank them by impact and link to the originals. |
| [`$inkflow-faq`](skills/inkflow-faq/SKILL.md) | 把这份场地预约说明改成访客常问的几个问题，每条先直接回答，再补充条件。 | Turn these venue booking instructions into a visitor FAQ. Answer each question directly, then explain any conditions. |
| [`$inkflow-retrospect`](skills/inkflow-retrospect/SKILL.md) | 根据本月项目日志对照目标和结果，找出推进因素和阻碍，给下月行动排日期。 | Review this month’s project log against our goals. Identify what helped and what got in the way, then schedule next month’s actions. |

### 编辑 · Editing

| 调用名 · Skill | 中文示例 | English example |
| --- | --- | --- |
| [`$inkflow-voice`](skills/inkflow-voice/SKILL.md) | 删掉这篇旅行随笔里的套话，保留我说话的节奏和犹豫。 | Cut the clichés from this travel essay while keeping my natural rhythm and moments of doubt. |
| [`$inkflow-source-check`](skills/inkflow-source-check/SKILL.md) | 对照原始公告核对稿子里的金额和日期，标出矛盾和还需确认的地方。 | Check the amounts and dates in this draft against the original notices. Flag discrepancies and anything still unverified. |
| [`$inkflow-hook`](skills/inkflow-hook/SKILL.md) | 把这篇夜市调查的开头改成三句话，写清摊主原来的预期和当天的实际收入。 | Rewrite the opening of this night market report in three sentences. Contrast the vendor’s expectations with that day’s actual earnings. |
| [`$inkflow-bridge`](skills/inkflow-bridge/SKILL.md) | 理顺这两段从房租上涨跳到店铺搬迁的论述，缺少的因果证据请标出来。 | Smooth the transition from rising rent to shop relocations in these two paragraphs. Flag any missing evidence of causation. |
| [`$inkflow-compress`](skills/inkflow-compress/SKILL.md) | 把这篇调研稿缩短三成，保留关键数字和适用条件，列出修改前后的字数。 | Cut this research brief by 30 percent. Keep the key figures and qualifications and report the length before and after. |
| [`$inkflow-end`](skills/inkflow-end/SKILL.md) | 重写这篇整理桌面的文章结尾，让读者今天就能试一个动作，知道怎样算有效。 | Rewrite the ending of this desk organization article with one thing readers can try today and a way to tell if it works. |
| [`$inkflow-qa-check`](skills/inkflow-qa-check/SKILL.md) | 发布前帮我核对这篇展览预告的标题、场馆名、引文、链接和图注，列出需要我确认的地方。 | Before publication, check the headline, venue names, quotes, links and captions in this exhibition preview. List anything requiring my decision. |
| [`$inkflow-points`](skills/inkflow-points/SKILL.md) | 把这篇评论的每个主要判断和材料原句配对，将缺少依据的部分改写成待确认的问题。 | Match each main claim in this commentary to a passage in the source material. Turn unsupported claims into questions to verify. |
| [`$inkflow-proof`](skills/inkflow-proof/SKILL.md) | 校对这份中英混排的中文教程，修正错字、标点和空格，保留代码和网址原样。 | Proofread this Chinese tutorial with embedded English. Fix typos, punctuation and spacing while preserving code and URLs exactly. |
| [`$inkflow-glossary`](skills/inkflow-glossary/SKILL.md) | 统一这篇技术稿的缩写，首次出现时补全称和一句解释，整理成术语表。 | Standardize the abbreviations in this technical draft. Expand and explain each on first use and compile a glossary. |

### 配图 · Visuals

| 调用名 · Skill | 中文示例 | English example |
| --- | --- | --- |
| [`$inkflow-cover`](skills/inkflow-cover/SKILL.md) | 用文中提到的旧车票设计三种杂志封面构图，标明光线和标题留白。 | Sketch out three magazine cover layouts featuring the old ticket in the story. Specify the lighting and space for the headline. |
| [`$inkflow-charts`](skills/inkflow-charts/SKILL.md) | 给这份月度客流数据选图表，标出缺失月份和异常值，并写一条能独立读懂的图注。 | Choose a chart for these monthly foot traffic figures. Mark missing months and outliers and write a self-contained caption. |
| [`$inkflow-storyboard`](skills/inkflow-storyboard/SKILL.md) | 把这份手冲咖啡口播拆成能拍的分镜，注明景别、动作、声音和秒数，核对总时长。 | Turn this pour-over coffee narration into a shot list with framing, action, sound and seconds per shot. Check the total runtime. |
| [`$inkflow-visual-metaphor`](skills/inkflow-visual-metaphor/SKILL.md) | 用日常物件画出任务积压和处理速度的关系，说明构图并写出替代文字。 | Illustrate the link between a backlog and processing speed with everyday objects. Describe the layout and write alt text. |
| [`$inkflow-how-to-image`](skills/inkflow-how-to-image/SKILL.md) | 为这份导出账单教程列截图清单，标明要圈出的按钮、成功状态和需要遮住的信息。 | Plan screenshots for this statement export tutorial. Identify buttons to mark, signs of success and information to hide. |
| [`$inkflow-outline-image`](skills/inkflow-outline-image/SKILL.md) | 从这篇修伞故事里挑一个动作，写一条双色手绘插画提示词，说明纸张质感和要避开的元素。 | Choose one action from this umbrella repair story and write a two-color hand-drawn illustration prompt. Describe the paper texture and what to avoid. |
| [`$inkflow-photo`](skills/inkflow-photo/SKILL.md) | 给文中清晨的面包房设计横竖两种取景，交代光源、前后景和标题位置。 | Plan landscape and portrait shots of the bakery at dawn in this story. Describe the lighting, foreground, background and space for the title. |
| [`$inkflow-cover-text`](skills/inkflow-cover-text/SKILL.md) | 从这篇节水实验的结果里拟三个十二字以内的中文封面标题，标出断行位置。 | Write three Chinese cover headlines based on the water-saving experiment’s results. Keep each within 12 characters and mark line breaks. |

### 排版 · Formatting

| 调用名 · Skill | 中文示例 | English example |
| --- | --- | --- |
| [`$inkflow-newsletter`](skills/inkflow-newsletter/SKILL.md) | 把这些独立出版物推荐整理成三分钟读完的邮件，拟好主题和预览句，最后留一个问题。 | Turn these independent publishing picks into a three-minute newsletter with a subject line, preview text and one closing question. |
| [`$inkflow-carousel`](skills/inkflow-carousel/SKILL.md) | 把搬家经验拆成六张竖版图文卡，每页讲一个动作，末页放可保存的清单。 | Turn these moving tips into six portrait carousel cards. Give each step its own card and finish with a checklist readers can save. |
| [`$inkflow-mobile`](skills/inkflow-mobile/SKILL.md) | 把这篇选机指南排成适合手机看的版本，拆开长段和宽表格，突出关键参数。 | Reformat this buying guide for phones. Break up long paragraphs, replace wide tables with lists and highlight key specs. |
| [`$inkflow-timeline`](skills/inkflow-timeline/SKILL.md) | 把这几份停运通知按实际发生时间排好，另标发布时间，把更正放在原记录下面。 | Order these service disruptions by when they happened. Show publication times separately and place corrections beneath the original entries. |
| [`$inkflow-thread`](skills/inkflow-thread/SKILL.md) | 把这篇公园改造调查改成一组有序号的短帖，每条能单独看懂，末条列出处。 | Adapt this park renovation investigation into a numbered thread. Make each post stand on its own and list sources in the last one. |
| [`$inkflow-quotes`](skills/inkflow-quotes/SKILL.md) | 从这几篇访谈逐字摘录短句，附作者和原始链接，把我的评论单独成段。 | Pull short verbatim quotes from these interviews. Include authors and original links and put my commentary in separate paragraphs. |
| [`$inkflow-wechat`](skills/inkflow-wechat/SKILL.md) | 把这篇社区故事排成公众号长文，加入简短小标题，引用独立成段，来源放在文末。 | Format this community story as a long WeChat article with short subheadings, separate quote blocks and sources at the end. |
| [`$inkflow-links`](skills/inkflow-links/SKILL.md) | 按正文首次引用顺序合并重复链接，列出资料标题、作者和查阅日期。 | Deduplicate links in order of first citation. List each source’s title, author and access date. |

<a id="development"></a>

## 开发与任务管理 · Development and planning

| 调用名 · Skill | 中文示例 | English prompt |
| --- | --- | --- |
| [`$ui-layout`](skills/ui-layout/SKILL.md) | **UI 布局与间距**　检查这个仪表盘。侧栏展开后卡片里的金额换行了。每张卡至少需要 280px，请算出何时换列，并沿用项目间距变量。 | **UI layout and spacing** — The amounts in these dashboard cards wrap when the sidebar opens. Each card needs at least 280px. Work out when to change the column count and reuse the project’s spacing tokens. |
| [`$codex-task-budget`](skills/codex-task-budget/SKILL.md) | **任务预算**　根据这两轮迁移的用量、费率和通过数，比较每次通过验收的成本，给出下一轮的停止条件。 | **Task budget** — Use the usage figures, rates, and pass counts from these two migration runs to compare cost per accepted task. Set a stopping rule for the next run. |

[返回首页 · Back to README](README.md)
