# 与原作者 10 个 skill 的对照

来源：<https://github.com/SpaceZephyr/creator-buddy/tree/main/gzh-Skills>。以下根据 2026-08-26 的版本（`edf46c5`）阅读和实测整理，更新后以原仓库为准。

| 步骤 | 原 skill | 做什么 | 没装时 |
|---|---|---|---|
| 0 定位 | `gzh-positioning` | 定位、简介、关注回复、菜单，带字数限制 | 按步骤 0 写一句话定位 |
| 2 选题 | `baokuan-article-analysis` | 按赛道抓爆款，出 `data.json` 和 `report.html` | 网页搜索或用户贴对标文章 |
| 2 选题 | `gzh-explosive-content-detector` | 查低粉高阅读文章 | 同上 |
| 3 长文 | `gzh-longform-writer` | 按素材分六种写法 | 按步骤 3 的写法表 |
| 3 短文 | `gzh-short-post` | 千字内短文和去 AI 腔自检 | 按步骤 3 的短文规则 |
| 5 标题 | `baokuan-title-generator` | 批量候选、评分、标风险 | 按步骤 5 |
| 6 封面 | `space-gzh-cover` | 2.35:1 封面和安全区检查 | `gzh.py cover` 给坐标，手动裁图看 |
| 6 图表 | `space-chart-image` | 十类图表，依赖生图模型 | HTML 或 SVG 画图 |
| 6 逻辑图 | `space-text-logic-diagram` | 六种逻辑关系图，出 HTML | HTML 或 SVG 画图 |
| 7 排版 | `space-wechat-layout` | 三种风格的公众号 HTML | `gzh.py layout` |

安装时从原仓库取需要的目录，放进宿主的 skill 目录。原仓库没有独立的 LICENSE 文件，只在个别 `SKILL.md` 里标了 MIT，转载或打包分发前先向作者确认。

## 同时使用时怎么协调

- **以项目文件为准。** 各 skill 的默认输出路径不同，完成后把结果存回本流程规定的文件名。
- **确认点以本流程为准。** `space-chart-image` 每张图都要问风格、受众和数量。整篇第一次问一次，后面沿用。
- **统一视觉。** 封面、图表和逻辑图的默认配色各不相同。先选一个主色和一种底色，每次出图都带上。
- **去 AI 腔只跑一套。** 长文按 90 字断段，短文按 70 字，不要叠加两套规则反复改。
- **文风文件。** `references/my-voice.md` 写的是原作者的个人风格。用户要用自己的风格，请另建档案。

## 已知问题

- 两个选题 skill 请求的是同一个第三方接口（`onetotenvip.com`）。两边结果一致不等于互相验证。
- 它们的脚本关闭了 HTTPS 证书校验，查询词会发给这个第三方。不要输入未公开的选题、客户名或个人信息。
- 赛道脚本断网或接口失败时仍会写出报告，条目为空，错误藏在 `data.json` 的 `errors` 里。用之前检查 `items` 数量和 `errors`。
- 接口的阅读数是快照，不是实时数据，收录范围也不透明。只用来看方向。
- `space-chart-image` 没有内置生图模型时会调用需要密钥和付费的外部接口，先问用户。
