# 批次操作

以技能目录为工作目录。需要 Python 3.10+ 和 Node.js，不需要 API 密钥。默认共享档案可用 --out 指定其他目录。历史存于档案根目录的 历史排除.tsv（每行是原帖数字 ID、制表符、作品简称）及 .cfeng 中有交付状态的 JSON。没有旧记录时可从用户的往期推荐补录 TSV，不要把落选候选写入。若迁移机器，另行复制档案目录。技能包不含个人记录。

输入 UTF-8 JSON 对象，字段如下。

- subject、intro 为邮件主题和简短推荐语。主题包含日期和轮次，便于在邮箱核对。items 数组按推荐顺序排列。
- 每项 title 为显示标题，work 为稳定的项目或原作简称（不含轮次、热度或标题营销词）。url 填规范原帖链接。允许带查询参数和末尾 /video/1，脚本会规范化。published、observed 均为带时区 ISO 时间，如 2026-12-29T05:23:17Z。views、likes、reposts、bookmarks 为原帖快照非负整数，确实不可见时可用 null，至少有一项可核验。
- body 为完整正文含 @作者，不附网址。evidence 简记画面与核实依据，仅本地保留。source 可选，放作者补充等可点击来源。reply 可选，含 text 和 url，作为单独首评。
- prepare 的 --count 默认 5、--hours 默认 24、--mode 默认 long。普通帖选 standard。要放宽时限需逐条填 exception 说明，超时会标在邮件。先用 history 查档案根目录和未决批次，输入文件放在自己的工作区或临时目录。

```sh
python3 scripts/digest.py history
python3 scripts/digest.py prepare /path/to/batch.json --count 5 --hours 24 --mode long
python3 scripts/digest.py record <批次编号> delivered
```

prepare 绑定输入和查重结果，重复运行同一待核验批次会返回同一文件。已归档的项目不能再入选。若需修改未发送的稿，核实该批次没有发出，record 编号 cancelled 后再 prepare 修订版。邮件内容可从同名 HTML 或 Markdown 取出。浏览器与工作区隔离时，将已核实的数据和正文交给浏览器的剪贴板接口排版，写入后比对链接和全文。record 仅在本地标注，不会发信。状态 shared 表示仅交稿，sent 表示已确认发出，delivered 表示收件箱已核实，cancelled 仅用于已确认未发出的废稿。
