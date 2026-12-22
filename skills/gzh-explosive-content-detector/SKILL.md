---
name: gzh-explosive-content-detector
description: 查询公众号每日爆款、低粉高阅读、阅读靠前、原创或数据增长榜样本。适合检验一个选题、找对标文章、查看近期标题及互动线索。需要多赛道分组比较时用 baokuan-article-analysis。
---

# 公众号爆款样本

用用户已有的选题、读者与场景选公开检索词。泛词可直接查询，或结合上下文补一个更具体的表达。用户要全站样本可传空字符串。仅在必要信息确实影响判断时再问。不自动创建定时任务。

使用 Python 3.10+ 标准库。仅将公开检索词、起始日期和固定来源标识发往 onetotenvip.com。避免发送未公开稿件、内部名称、个人信息。已有用户榜单时可直接离线分析。

以下命令中的 `SKILL_DIR` 指当前技能的根目录，按实际安装路径设置。

```bash
python3 "$SKILL_DIR"/scripts/fetch_gzh_trends.py \
  --keyword '施工图识别' --output-format json --output-file ./topic-samples.json
```

- 默认含本机今天共七个自然日。可传 `--start-date YYYY-MM-DD`。接口覆盖和更新时刻不保证，查看实际发布日期，不把最近快照描述成今日全量。
- 默认输出 HTML。选题交接用 JSON，参数及指标见[数据说明](references/gzh_trend_data_format.md)。用本次新文件，避免失败后读取旧数据。
- 出错时说明查询或输出失败，不关闭证书验证。多次分词查询仅部分成功时，列出未取到的词，限定结论范围。查询成功但为空时说明没有匹配样本，不臆断题材冷门。若不能联网，转用用户样本或明确给出待验证假设。
- 有数据时按[挑选方法](references/gzh_explosive_content_workflow.md)过滤。展示与用户目标相符的文章、原文链接、日期、已知指标和可借鉴之处，按要求控制数量。和 baokuan-article-analysis 同源，不能当独立交叉验证。

---

整理自 [SpaceZephyr / Creator Buddy](https://github.com/SpaceZephyr/creator-buddy/tree/edf46c567ff54b72ee2157d06f3a02dbd67aaa9c/gzh-Skills/gzh-explosive-content-detector)。见[来源与许可](../../WECHAT-NOTICES.md)。
