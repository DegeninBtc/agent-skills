# Ant Design 24 栏与 Web 容器计算

[Ant Design 布局指南](https://ant.design/docs/spec/layout-cn/)介绍基于 8 的网格与内容区 24 等分。[Grid 组件文档](https://ant.design/components/grid-cn/)说明 Row、Col、gutter 和窗口断点。布局标尺、栅格份数与窗口宽度分别解决不同问题。

## 先算实际可用宽度

以下为等宽、无偏移、无额外外边距时的几何计算。先扣除导航、侧栏和滚动条占位，落实最大宽度限制。将从第一张卡左边缘到最后一张卡右边缘的距离记为净宽。

- `W` 是工作区容器宽度，含左右内边距，排除边框。两侧各留 `P`，净宽为 `W − 2P`。若已量到净宽，令 `P = 0`。两侧不等时直接使用净宽。
- `G` 是相邻卡片之间的空隙。`M` 是可容纳最长必要内容、卡片自身内边距与边框的最小卡片外宽。
- 放下 `n` 列至少需要 `W = 2P + nM + (n − 1)G`。每张卡片的实际外宽为 `(W − 2P − (n − 1)G) / n`。先按精确值判断能否放下，最后再四舍五入展示。
- 一列也放不下时，定位不可收缩的内容。让按钮组换行、字段名移到值上方，或调整有依据的最小宽度。保留真实的最小要求。对必须横向比较的宽表，可把滚动限制在表格区域。

可用[离线栅格试算器](../assets/grid.html)试算 1 到 4 列。输入使用整数 CSS px，它给出的是容量上限。实际列数还取决于内容数量、阅读密度和项目约束。

### 示例 · 侧栏展开后还能放几列

视口 1280px，侧栏共占 256px，假设没有其他占位，得到 W = 1024px。取 P = 24px、G = 16px、M = 280px。

| 等宽列数 | 每列 span | 最小容器宽 | 在 1024px 工作区 |
| ---: | ---: | ---: | --- |
| 1 | 24 | 328px | 能放下 |
| 2 | 12 | 624px | 能放下 |
| 3 | 8 | 920px | 每张约 314.67px |
| 4 | 6 | 1216px | 每张仅 232px，低于要求 |

此例侧栏展开时最多三列。若完全收起侧栏且容器扩展到 1280px，可放四列。两次视口宽度相同，单靠窗口断点无法响应这次变化。用容器查询或项目已有的容器测量机制。测试 919、920、921px 和 1215、1216、1217px 的**容器宽度**。

## 按现有技术栈实现

### 已用 Ant Design

- Row 直接放 Col，内容放在 Col 内。满行等分时 `span = 24 / n`，还可采用主次不等的 `16 + 8`。计入 offset。默认允许换行，当前行放不下的 Col 整体移到下一行。五个等宽项无法整除 24，可用 Flex 或 CSS Grid。
- 用 `gutter={[16, 24]}` 表达水平 16px、垂直 24px。检查 Row 边缘补偿和 Col 内边距，避免再加同方向 gap。以卡片可见边界量距。
- 默认窗口断点以 CSS px 计。xs 低于 576，sm、md、lg、xl、xxl 分别从 576、768、992、1200、1600 开始。6.3.0 起还支持从 1920 开始的 xxxl。先核对项目版本与自定义主题。
- 例如 `<Col xs={24} md={12} lg={8} xl={6}>` 表示随视口切换 1、2、3、4 列。只有在各档最小可用宽度都通过验算时才选这组值。上面的侧栏案例在 xl 仍可能放不下四列。

### 以容器宽度切换的 Web 页面

以下 CSS 对应上例。外层按工作区分配宽度，内层负责两侧留白。容器查询以外层内容盒为准，外层不再添加 P。项目已有变量时复用它们。改动 P、G 或 M 后重新计算阈值。

```css
.workspace {
  container: workspace / inline-size;
  min-inline-size: 0;
}
.cards {
  display: grid;
  padding-inline: 24px;
  gap: 16px;
  grid-template-columns: minmax(0, 1fr);
}
@container workspace (min-width: 624px) {
  .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@container workspace (min-width: 920px) {
  .cards { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@container workspace (min-width: 1216px) {
  .cards { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
```

低于 328px 时，这段 CSS 仍会给出单列，卡片已小于示例的 M。需要单独验证内部重排，不能据此宣称满足最小宽度。
