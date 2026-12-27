# 让窗口变化时的任务保持连续

<a id="apple"></a>

## Apple HIG

依据 [Layout](https://developer.apple.com/design/human-interface-guidelines/layout) 与 [Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)。以下尺寸类别和控件示例限于 iOS、iPadOS。

**先找可用区域。** 使用系统提供的安全区、布局边距和参考线。装饰性背景可以延伸到边缘，主标题、操作和最后一项可滚动内容需要避开遮挡。若导航容器已计入安全区，先检查实际边界，再决定是否额外留白。底部操作栏需要同时检查键盘弹出时的可见性。

**按两个方向分别判断。** 系统会为水平与垂直方向各提供 compact 或 regular。读取当前环境，窗口缩放、分屏、旋转都可能改变组合。下表给出订单页的一种设计方案，具体排布由内容决定。

| 水平 / 垂直 | 可以尝试的布局 | 用什么验证 |
| --- | --- | --- |
| compact / regular | 列表点入详情，筛选从按钮展开 | 返回时保留筛选条件与列表位置 |
| compact / compact | 收起次要工具，让正文滚动 | 软键盘弹出后仍能提交或收起键盘 |
| regular / compact | 宽度足够时并排，减少常驻顶部区域 | 大字模式下每个窗格都有可读内容 |
| regular / regular | 并排展示列表与详情，给长文设置可读宽度 | 拖窄窗口时仍保留当前订单 |

**把字体放大后再看。** 用 Dynamic Type 和较长的本地化文案检查行高。左右放不下的字段名和值改为上下排，允许多行。图标可以小于可点击区域。Apple 对 iOS、iPadOS 列出的默认控件尺寸为 44 × 44 pt，最小尺寸为 28 × 28 pt。优先保留宽裕的点击区域，避免相邻热区重叠。以上数值不用于推算页面留白。

<a id="material"></a>

## Google Material 3

参见 [Material 3 窗口尺寸](https://m3.material.io/foundations/layout/applying-layout/window-size-classes)、[Android 窗口分级与 Compose 支持](https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes) 和 [自适应布局模式](https://developer.android.com/develop/ui/compose/layouts/adaptive/canonical-layouts)。

按应用当前窗口的宽度决定整体结构。窗口分级后，组件还需要检查扣除导航、边距、折叠铰链等区域后的实际空间。Web 项目按自己的 CSS 宽度与内容选择断点。

| 宽度类别 | 基础三档（dp） | Android 启用扩展档位后（dp） |
| --- | --- | --- |
| Compact | < 600 | < 600 |
| Medium | 600 至不足 840 | 600 至不足 840 |
| Expanded | ≥ 840 | 840 至不足 1200 |
| Large | — | 1200 至不足 1600 |
| Extra large | — | ≥ 1600 |

Compose 使用扩展档时先核对项目版本是否支持 `supportLargeAndXLargeWidth = true`。高度单独分档，低于 480 dp 为 compact，480 至不足 900 dp 为 medium，其余为 expanded。横屏窗口可能够宽却很矮，检查双窗格里还有多少空间可以阅读和操作。

### 按内容关系选择结构

- **列表与详情**　紧凑与中等宽度通常一次显示一个窗格，展开宽度可并排。把选中 ID、草稿和列表位置保存在布局切换之外。若未选中，宽屏显示提示，避免无意选中首条。
- **信息流**　各项可独立阅读时，按内容需要的最小卡宽计算列数。分类标题可跨整行。宽度增加后，先增加可见内容量，再考虑拉宽每一项。
- **主区与辅助面板**　评论、工具或筛选依附于主区时，宽屏可并排，窄屏移入底部面板或主区下方。保留明确入口，关闭面板时焦点回到触发处。

### 用一次连续操作检验适配

在宽窗口选中订单 B，输入备注但先不保存。把窗口缩窄，确认仍看到 B 的详情和备注。放宽后列表高亮 B，草稿依旧存在。再次缩窄并返回列表，检查筛选条件、滚动位置与返回路径。对 840 dp 附近的切换，可在 839、840、841 dp 分别验证。
