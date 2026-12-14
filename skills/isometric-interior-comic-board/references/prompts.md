# 无参考图时的双语提示词

先把方括号换成同一份房间记录，删除不适用的尺寸、标签和示例。输出语言按需求选。图纸提供实测数据时以图纸为准。若需要把说明印在图上，加入逐字清单，例如 `'效果示意 / Rendering'`。真实房间没量尺寸时，删除数字和对应尺寸线，可改用 `'尺寸待测 / To be measured'`，别沿用示例值。

## 概念书房示例

| 字段 | 取值 |
| --- | --- |
| 房间与光线 | 北欧原木书房，后窗自然光，浅灰墙 |
| 同一套摆位 | 后窗下浅橡木长桌，面对书桌时左手是白色高柜，深灰任务椅朝窗，右墙有藤椅。入口在近墙右端 |
| 示意尺寸 | '3600mm'、'2800mm'、'H: 2600mm'。近墙长 3600，进深 2800，净高 2600 |
| 引线文字 | '书桌 / Desk'、'阅读角 / Reading'、'收纳 / Storage'、'通行动线 / Circulation' |
| 走法 | 从右侧入口进，绕过藤椅，在任务椅右侧到达桌前 |

## English

```text
Design one portrait 3:4 interior presentation board on pure white. Show the same [room, palette, lighting] twice. Fix these positions in the room for both views: [walls, openings, three to five furniture anchors and materials].

Top-left inset — a small rectangular photorealistic view from [viewpoint] toward [landmark]. Bottom center — a larger isometric cutaway of that room with the roof and near obstructing walls removed. Use Ligne Claire architectural comic illustration, thin black ink outlines, flat cel-shaded colors and restrained surface detail. Match the light, openings, furniture and orientation in both views.

Outside the cutaway, draw fine architectural dimension lines with end ticks for [quoted measurements, axis by axis]. Mark [walkable route] on the floor with dashed arrows. Use one thin, straight leader per target. Print only these exact labels once each: [quoted Chinese / English pairs]. Leave white space around text. No extra panels, titles or decorative lettering.
```

## 中文

```text
制作一张竖版 3:4 纯白室内设计图版，描绘同一个[房间、主色与采光]。两图共同遵守[墙与开口位置、三到五件关键家具、材质和朝向]。

左上角嵌入小幅矩形写实室内视图，从[机位]看向[主要物件]。下方居中为较大的等轴测剖面漫画，去掉顶面与近处遮挡的墙体。采用 Ligne Claire 建筑漫画线描，细黑墨线、平涂分层明暗、轻微材质纹理。两图的光向、门窗、家具和摆位保持一致。

在轴测图外沿用带端点的细尺寸线标明[各轴对应的引号内尺寸]。地面按[可通行路线]画虚线箭头。引线细直，每条指向一个物件。只排印以下中英标签，每组一次，[逐项加引号的标签]。字旁留白，不加多余分格、标题或装饰字。
```

## 局部返修

以出错的图版作为编辑参考。例「仅将左侧高柜引线旁的 ‘收纳 / Stroage’ 改为 ‘收纳 / Storage’，保持字号、基线、引线、尺寸、两幅画和白边不变」。修复后复核其余标签与数字。
