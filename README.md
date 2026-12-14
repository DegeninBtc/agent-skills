# 技能库

用来积累可复用的 AI 技能和工作流。

| 技能 | 用途 |
| --- | --- |
| [户型图转 3D 全屋漫游](skills/floorplan-3d-walkthrough/SKILL.md) | 核对户型与动线，制作高清中文标注图和带定位小地图的 20 秒漫游视频，按需搭配 X 文案。 |
| [日系手绘动漫风户型漫游](skills/anime-floorplan-walkthrough/SKILL.md) | 从白纸户型图折起成房间，以暖阳手绘画风分两段完成第一视角漫游。 |
| [户型漫游精准小地图合成](skills/floorplan-precision-minimap-video/SKILL.md) | 用 AI 分镜和逐帧合成的 LIVE MAP 同步房间高亮、定位点、朝向与铭牌。 |
| [乐高微缩拼搭风户型漫游](skills/lego-floorplan-stopmotion/SKILL.md) | 绿色底板定格拼搭、移轴微距分镜、咔哒音效与轻透说明书小地图。 |
| [Codex 任务预算与验收](skills/codex-task-budget/SKILL.md) | 按任务风险选择推理强度和上下文，用离线脚本比较单次费用与每个通过验收的任务成本。 |
| [产品发布片导演](skills/launch-film-director/SKILL.md) | 从产品演示设计分镜、转场与声画节奏，用 FFmpeg 按时间码定位局部动作卡顿。 |
| [水彩建筑绘本与展示片](skills/storybook-architecture-film/SKILL.md) | 把建筑做成可旋转、剖开和拆解的离线三维绘本，搭配原创配乐导出 30 秒昼夜展示片。 |

## 添加技能

每个技能单独存放在 `skills/<技能名>/`，入口文件为 `SKILL.md`。在文件顶部用 YAML 写明 `name` 和 `description`，并在上表添加链接。技能用到的素材、脚本和参考资料可以存放在同一个技能目录下。

`floorplan-3d-walkthrough` 归档自 Gemini。原工作流引用了 Gemini 环境中的工具，迁移到其他环境时需要对应的图像编辑、视频续写和文件预览能力。
