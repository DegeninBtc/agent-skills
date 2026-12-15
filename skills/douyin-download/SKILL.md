---
name: douyin-download
description: 从抖音分享短链下载单条或批量视频和图文。适用于服务器归档、无水印下载、备用直链切换和生成本地 manifest。
---

# 抖音视频与图文下载

从分享文案提取 `https://v.douyin.com/…/`。在已实测的服务器或机房出口，优先走第三方解析。yt-dlp、f2 和无头浏览器直接访问抖音详情，曾返回 403、空数据或卡在「视频数据加载中」。更换 Cookie 未解决。

## 执行

准备 UTF-8 文本，每行一条短链或一段含单条短链的分享文案。需要分类时，在行首加标签和一个 Tab。脚本会把短链提交到第三方域名 `api.bugpk.com`。运行环境需要 Python 3.9+ 和 FFmpeg 随附的 `ffprobe`。

```bash
python3 scripts/download_douyin.py links.txt --output downloads
```

从 Skill 目录运行，或使用脚本绝对路径。给每批指定一个输出目录。视频按「序号-作者-标题.mp4」保存，图文额外带图片序号。`manifest.json` 逐条保存标签、短链、标题、作者、作品 ID、接口时长、文件和状态。视频另存 `ffprobe` 核验的秒数和分辨率。单条失败后继续处理后续作品，最终有任何未完成作品时退出码为 1。

## 接口与排错

- 给短链做 URL 编码，请求 `GET https://api.bugpk.com/api/douyin?url=<编码后的短链>`。请求带 Chrome UA，无需 Cookie 或登录。JSON 返回 `code == 200` 时读取 `data`。
- `data.type == "video"` 时先下载无水印的 `data.url`，下载或校验失败再用 `data.video_backup[0].url`。下载时加同一 UA 和 `Referer: https://www.douyin.com/`。用 `ffprobe` 核验 MP4 的正时长和非零宽高后再保存。
- 图文逐张下载 `data.images`，保留原顺序并标记缺图。`data.title`、`data.author.name`、`data.video_id` 和 `data.duration` 用于清单。
- 解析遇到临时错误时，每轮对单条链接最多尝试 3 次，间隔 3 秒。完成当前批后，每隔 5 分钟只重试标记为 `resolver_522` 的链接，最多额外 6 轮。用 `--no-wait-522` 跳过 5 分钟的重试。
- 解析返回 HTTP 或 JSON 404 时，按作品已删除处理，记为 `deleted` 并停止重试。如用户在 App 里仍能打开，可由本人录屏。其他解析失败可跟随短链跳转，从长链提取作品 ID 备用。
