# 间距标尺与项目迁移

## 一次只采用一列

先看项目已安装的主题和组件库。下表按设计参考值对齐，便于识别和迁移。空位表示该标尺没有对应档位。Fluent 列为全局设计名，实际库的导出名需在项目中确认。Web 的 rem 随根字号变化，表内换算按 1rem = 16px。

| 参考 px | [Fluent 2](https://fluent2.microsoft.design/layout) | [IBM Carbon](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/overview) | [Atlassian](https://atlassian.design/foundations/spacing/) |
| ---: | --- | --- | --- |
| 0 | `sizeNone` | — | `space.0` |
| 2 | `size20` | `$spacing-01` | `space.025` |
| 4 | `size40` | `$spacing-02` | `space.050` |
| 6 | `size60` | — | `space.075` |
| 8 | `size80` | `$spacing-03` | `space.100` |
| 10 | `size100` | — | — |
| 12 | `size120` | `$spacing-04` | `space.150` |
| 16 | `size160` | `$spacing-05` | `space.200` |
| 20 | `size200` | — | `space.250` |
| 24 | `size240` | `$spacing-06` | `space.300` |
| 28 | `size280` | — | — |
| 32 | `size320` | `$spacing-07` | `space.400` |
| 36 | `size360` | — | — |
| 40 | `size400` | `$spacing-08` | `space.500` |
| 48 | `size480` | `$spacing-09` | `space.600` |
| 52 | `size520` | — | — |
| 56 | `size560` | — | — |
| 64 | — | `$spacing-10` | `space.800` |
| 80 | — | `$spacing-11` | `space.1000` |
| 96 | — | `$spacing-12` | — |
| 160 | — | `$spacing-13` | — |

### Microsoft Fluent 2 · 图文对齐

以 4 为基数，Web 使用 px，iOS 使用 pt，Android 使用 dp。以元素边界框测距。出现“明明间隔一样，文字却忽左忽右”时，先统一图标槽宽度，图标居中，文字起点对齐。Fluent 允许通过 2、6、10 等档补偿图标内置留白。只调整有问题的图标组合，保留点击范围。

### IBM Carbon · 组件间距

2–64px 覆盖前十档。按组件内容决定内边距，交给父级 Stack 或布局容器设置兄弟间隔。窄屏要压缩卡片时，可让该组件从 `$spacing-05` 换到 `$spacing-04`，保留其他组件对这两个 token 的原有使用。具体接入参见 [Carbon 代码参考](https://www.carbondesignsystem.com/building-blocks/foundations/spacing/code)。

### Atlassian · 全项目一致性

`space.100` 对应 8px，后缀表示相对基准的百分比。0–8px 适合图文和紧凑控件，12–24px 可用于较大的容器和卡片内容，32–80px 可用于页面级分区。只有明确要重叠或出血时才考虑负间距，先检查已有的 Bleed 组件。

## 将零散数值合并成可维护的规则

1. 按页面外缘、区块之间、卡片内部、表单字段、图文组合等角色记录样本，同时标明组件、状态、宽度和实际来源。排除边框、圆角、阴影、定位偏移与安全区。
2. 比较同一角色的重复模式。遇到没有精确档位的值，先核对对齐线、密度和可点击区域，再决定保留例外还是换档。避免全局替换相同数字。
3. 从影响范围明确的父容器或共享组件落地。跨页面迁移时先验证一个密集页和一个宽松页，检查主题切换、缩放和长文案。保留仍有独立含义的变量。

### 示例 · 设置页的按钮为何离说明太远

假设页面采用 Atlassian，标题与说明间距 8px，说明与操作组之间期望 16px，实际为 32px。检查发现父级纵向 flex 布局有 16px 的 gap，操作组又有 16px 的上外边距。保留父级的 `space.200`，只移除此处重复的外边距。复查按钮换行及操作组单独使用时的间距。若只看到截图，应先把重复间距写成待查原因。

对于尚无间距体系的 Web 原型，可试用 4px 图文微调、8px 组内、16px 卡片内边距、24px 卡片组间、32px 大区块间距。它们是示例起点，应用前用真实内容和密度校准。
