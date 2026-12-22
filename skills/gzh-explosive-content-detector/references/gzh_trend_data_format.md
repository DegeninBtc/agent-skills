# 数据说明

`--keyword` 必填，空串代表未指定关键词。多个关键词需要区分成败时分别查询。默认跨分类最多入选 10 条，`--max-items` 调整总数。`--output-format` 支持 html、json、text。使用 `--output-file` 指向已存在目录中的新文件。调试重试可用 `--debug`。

JSON 顶层含 keyword、startDate、endDate、generatedAt、source、status、total、items。status 为 ok 或 empty，total 为入选条数。异常退出时不读取旧文件。日期按本机日历，默认起始日为当天减 6 日，含首尾。publicTime 缺失或不可识别时仅靠接口的起始日筛选，不用来做严格时间对比。

| 字段 | 解读 |
| --- | --- |
| category | 第三方的低粉高阅读、阅读靠前、原创靠前、数据增长中四类标签，跨榜重复时保留首个类别 |
| photoId、noteLink、publicTime | 文章标识、来源链接和发表时间。链接缺失不拼造文章地址 |
| title、summary | 标题、摘要。缺标题时显示摘要截取，引用前核对原文 |
| accountId、accountName、fans、authorLink | 账号标识、名称、粉丝量及由账号标识推导的二维码链接 |
| clicksCount、watchCount | 阅读和在看，保留来源表示。10w+ 表示至少十万 |
| likeCount、shareCount、commentCount、interactiveCount | 点赞、分享、评论、接口互动总数，缺失为 null。评论优先 useCommentCount。带单位的数值可能已取整或为下限 |
| dataScore | 用可用指标和榜单类别生成的启发式排序分，完全缺失时为 null。入选时还考虑分类多样性 |

数据为 onetotenvip.com 提供的有限快照，非微信后台数据。以真实返回的字段为准。
