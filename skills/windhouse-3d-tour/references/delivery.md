# 同场景导出与发布

## 视频

在项目工作区执行，S 指向技能目录。录制器用无网络浏览器按时间采样 WebGL，界面不会入镜。需要 Node 18.3+、Playwright 或 playwright-core、Chrome 或 Chromium，视频另需 FFmpeg。浏览器环境应有中文字库。

```sh
node "$S/scripts/render.cjs" output/tour.html --qa tmp/check
node "$S/scripts/render.cjs" output/tour.html --video output/tour.mp4 \
  --audio "$S/assets/theme.m4a" --width 1920 --height 1080 --fps 30
ffprobe -v error -show_entries stream=codec_name,width,height,duration,r_frame_rate,nb_frames -of compact output/tour.mp4
```

自定义配乐时把 --audio 改为同一音频路径，静音时省略它。短音频会循环，收尾淡出。通过 `tmp/check/frames.json` 对照时间，抽查实际 MP4 的片头对齐、前后站转场、窗外景色和文字边界。直屏需调整宽高后重新检查构图。

## 独立网页

```sh
python3 "$S/scripts/build.py" project.json --site output/site
```

生成空目录内的相对路径站点，适用于项目子路径。需要备用片时用 `--video output/web.mp4`。可以用 FFmpeg 转出体积适合浏览器的版本。

```sh
ffmpeg -i output/tour.mp4 -vf 'scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2' \
  -c:v libx264 -crf 23 -pix_fmt yuv420p -c:a aac -movflags +faststart output/web.mp4
```

公开资源可被下载。默认用几何重画网页片头，原始底图仅嵌在离线版。用户确实要公开底图时才在 --site 构建中加 --share-plan。程序线稿仍反映住宅布局。备用视频和自定义素材也要按同一公开范围检查，尤其注意片头里的原图、地址、门牌和姓名。只有离线版时不需要远程仓库。

## 受托发布

按用户指定的平台和仓库操作。GitHub Pages 的一种常用做法如下。

1. 用 `gh auth status` 确认账号。核实目标是新站还是更新原站。新站使用独立仓库。更新时先读取目标分支、Pages 来源与工作区改动，保留用户其他内容。技能库、示例站和新作品互相独立。
2. 先在站点父目录用本地 HTTP 服务模拟子路径。核对相对路径、桌面和手机操作、片头、户型跳转、声音以及无 WebGL 时的备用入口。仅暂存站点产物，审阅 `git diff --cached --stat`，不带本机目录、凭据、日志或未选素材。
3. 用户已要求新建公开 GitHub 站点时，可在**独立站点目录**执行下列命令。使用目标账号与新仓库名作为 OWNER、REPO。路径冲突时检查现有仓库，避免覆盖。站点目录本来位于另一个项目中时，先确认其 Git 根目录。

```sh
git init -b main
git add -- .nojekyll index.html assets
git diff --cached --stat
git commit -m "Publish interactive home tour"
gh repo create "$OWNER/$REPO" --public --source=. --remote=origin --push
gh api -X POST "repos/$OWNER/$REPO/pages" -f 'source[branch]=main' -f 'source[path]=/'
gh api "repos/$OWNER/$REPO/pages" --jq '{status,html_url,https_enforced}'
```

4. 已启用 Pages 的站点直接沿原有方式更新。构建失败时先看部署日志，针对原因修复，勿重复创建仓库或强推。拿到真实的 html_url 后用未登录的浏览器打开，确认 HTML 与资源加载、模型可见、导览和房间选择可用，再交付链接。仅成功推送代码时如实区分部署状态。
