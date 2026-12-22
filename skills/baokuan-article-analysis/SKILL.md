---
name: baokuan-article-analysis
description: 分析本地公众号榜单 CSV 或按赛道、多组关键词查询公众号热门文章，比较阅读、分享、评论与标题线索，给出选题参考和 HTML、JSON 报告。单个主题的低粉高阅读样本可用 gzh-explosive-content-detector。不用于指定账号全量历史。
---

# 公众号赛道分析

从用户的读者、主题和已有材料提取一组或多组公开关键词。宽泛请求可先按现有线索分组，说明选取依据。多赛道示例见 [默认配置](references/default-sectors.json)。若用户提供本地榜单或要求离线分析，直接分析该样本，不另发请求。

## 离线分析本地榜单

以下命令中的 `SKILL_DIR` 指当前技能的根目录，按实际安装路径设置。

```bash
python3 "$SKILL_DIR"/scripts/daily_sector_trends.py \
  --input-csv ./公众号样本.csv --output-dir ./output/local-study
```

[下载空白表头](references/topics.csv)。输入 UTF-8 CSV（支持 BOM）。标题必填，其他列可缺，支持文章标题、账号、日期、阅读数、转发数、链接以及常见英文字段。表头示例为 `标题,公众号,发布日期,阅读量,分享数,点赞数,评论数,原文链接`。发布日期用 YYYY-MM-DD，带逗号的值按 CSV 规则加双引号。

本模式不联网。默认按原表已知日期展示全期，包含无日期行，不预设赛道或截断前十。每组按原文链接、ID 或账号与标题及日期组合去重，重复时保留排序分较高的记录。指定日期条件则排除日期不明的行，`--days` 从样本最新日或指定末日倒推。可用 `--sector` 按标题和摘要筛选，`--max-items-per-sector` 限制条数。输出在末日或 `undated` 子目录，报告显示本地来源。使用新输出目录，避免覆盖既有报告。

## 在线查询

在本技能目录定位脚本，输出到当前项目的新目录。网络请求只发送公开关键词、起始日期和固定来源标识给第三方 onetotenvip.com，不发送用户稿件、未公开项目或个人信息。使用 Python 3.10+ 标准库。

```bash
python3 "$SKILL_DIR"/scripts/daily_sector_trends.py \
  --sector 'AI绘图=施工图,平面图' --sector 'AI视频=视频生成,录屏' \
  --days 7 --output-dir ./output/sector-study
```

- 省略赛道时使用内置分组。可用 `--sector-config 配置.json` 代替多次 `--sector`。每组默认入选 10 篇，可调 `--max-items-per-sector`。
- 默认含本机今天共 7 个自然日。可用 `--report-date YYYY-MM-DD` 设末日，`--start-date YYYY-MM-DD` 代替天数。接口只收开始日，脚本按可识别的发布日期再过滤。日期缺失的样本不用于严格区间比较。查询历史日期也只能得到当前可见快照。

## 解读结果

- 先读日期子目录的 `data.json`，检查 `status` 与各赛道 `errors`。全部失败为 `failed`，退出码 1，输出供排查。部分失败为 `partial`，列出缺失的查询后只分析可用样本。成功但未命中为 `empty`，不能断言没有需求。有样本为 `ok`。遇到 TLS 或服务错误不降低验证要求，可转用用户导出或提出待验证选题。
- 报告任务交付 `report.html` 和关键发现，选题任务优先交付推荐选题、样本链接、参考依据与自己能补的证据。推荐理由基于用户目标，区分覆盖、转发和讨论，不把脚本分数当爆款概率。
- 指标缺失不当零，加号仅为下限。只在入选样本内按已知值比较，标明有效样本量。每个赛道内部去重，跨赛道比较按原文链接或 ID 合并。单次快照不足以判断增长或因果，标题与摘要不足以断言正文结构。另一技能 gzh-explosive-content-detector 使用同一榜单，不算第二个独立来源。

---

整理自 [SpaceZephyr / Creator Buddy](https://github.com/SpaceZephyr/creator-buddy/tree/edf46c567ff54b72ee2157d06f3a02dbd67aaa9c/gzh-Skills/baokuan-article-analysis)。见[来源与许可](../../WECHAT-NOTICES.md)。
