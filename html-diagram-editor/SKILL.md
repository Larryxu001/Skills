---
name: html-diagram-editor
description: 生成单文件交互式图表 HTML（思维导图/流程图/组织图/关系图）。极简主义浅色 UI（中性灰阶+单一强调色）、去装饰白卡片节点、6 种背景主题，节点属性完全动态化（统一 props 数组，预设与自定义同等地位，名称与值直接可编辑、只保留删除、新增任意名属性），颜色完全按 Excel（下拉色板 Automatic/Theme Colors/Standard Colors/More Colors + 可拖动 Colors 对话框蜂窝色盘），抓手平移/节点多形状（矩形/正方形/菱形/圆形/椭圆形等）/连线类型选择，属性面板点击才滑出，连线锚点可沿节点四边任意定位，localStorage 自动保存，可导出 JSON/SVG/PNG。零外部依赖、离线可用。
---

# 单文件交互式图表（html-diagram-editor）

## 触发
用户 要画思维导图、流程图、组织图、关系图、架构图，或说「画个图/做个流程图 HTML」时用本 skill，交付**一个 .html 文件**，双击即开、可继续手动编辑。

## 做法（两步）
1. 把内容整理成 JSON（结构见下），存 /tmp 或 workspace。
2. 跑生成脚本：
```bash
python3 scripts/make_diagram.py 输入.json -o <图名>.html
```
交付该 HTML 文件链接，附一句话说明可拖拽编辑、导出 PNG/SVG/JSON。

## 输入 JSON
```json
{"title": "图标题", "type": "flowchart", "theme": "dots",
 "categories": {"idea": {"label": "选题"}},
 "nodes": [{"id": "1", "shape": "diamond", "props": [
   {"key": "color", "label": "色条颜色", "type": "color", "value": "#ff6600"},
   {"key": "badge", "label": "标号", "type": "badge", "value": "#1"},
   {"key": "title", "label": "标题", "type": "title", "value": "节点名"},
   {"key": "desc", "label": "详细说明", "type": "textarea", "value": "一句说明"},
   {"label": "副标题", "type": "text", "value": "任意新增属性"},
   {"key": "category", "label": "分类", "type": "category", "value": "任意分类名"}]}],
 "edges": [{"from": "1", "to": "2", "label": "通过", "color": "#059669", "style": "dashed", "width": 3, "arrow": true,
            "fromAnchor": {"side": "bottom", "ratio": 0.3}, "toAnchor": {"side": "top", "ratio": 0.7}}]}
```
- `type`: `flowchart` 流程图 / `mindmap` 思维导图 / `org` 组织图 / `graph` 关系图。
- 节点必填 `id`；`shape` 可选：rect 矩形（默认）/rounded 圆角矩形/square 正方形/diamond 菱形（判断）/circle 圆形/ellipse 椭圆形（起止）/hexagon 六边形，编辑器里点「节点」选形状后点击画布放置，面板可改形状，锚点贴形状边界。属性统一用 `props` 有序数组 `[{id?,key?,label,type,value}]`，`type` ∈ title/badge/text/textarea/tag/category/color/link/note。**全部属性同等地位**：预设的标号/标题/说明/标签/分类/色条/链接/备注与自定义属性一样，面板里每项都是独立属性字段，名称与值默认直接可编辑（输入即改、即时上卡+自动保存），只保留删除按钮、无编辑模式、无上下排序；新增属性真自定义：只填属性名+属性值（不选预设类型），确认后成为独立字段，卡片以「名称：值」展示，值是颜色值（#hex/rgba）自动带色块。卡片按 props 顺序动态渲染（标题大字、色条渲染为色条、链接可点、其余标签:值），删掉标题/色条也不崩、降级渲染。标号默认按创建先后自动 `#1`、`#2`…续号，可手动改。`x`/`y` 可选。标题短（≤12 字），说明一句。
- 旧格式（`title/badge/desc/owner/category/color/link/note/fields`）仍可输入，脚本与编辑器导入时自动迁移为 props；导出为新 props 格式。
- 分类属性自由文本，不预设枚举：新分类自动配色并加入面板建议（datalist）。`categories` 可选：给了可定 `label` 和 `bar` 色。分类 3–6 个为宜，同类同色。
- 边 `label` 可选，判断分支（是/否、通过/退回）要标；`color`/`style`(solid|dashed|dotted)/`width`/`arrow` 可选。`fromAnchor`/`toAnchor` 连接点位置 `{side:top|right|bottom|left, ratio:0~1}` 可选，不给走智能默认；编辑器里拖端点可沿节点四边任意滑动定位、拖到其他节点改接，节点移动时锚点跟随。
- 色条颜色属性任意颜色（`#RRGGBB` 或 `rgba(…)` 带透明度，空值=Automatic 跟随分类色）；链接/备注属性可选，有值则卡片展示。
- `theme` 可选：dots 浅色点阵（默认）/white 纯白/grid 方格纸/warm 暖纸/blueprint 浅蓝蓝图/dark 深色。

## 布局规则（脚本自动，无坐标也能用）
- flowchart/org/graph：最长路径分层，左→右推进；并行分支同层上下排、汇聚节点对齐中线；有回边（退回修改）不影响主链排布。
- mindmap：根在左、子节点向右树形展开，父节点对齐子节点中点；多根并排。
- 节点给了 `x/y` 就保留；全给坐标则完全不自动布局（复刻手工排版时用）。
- 节点宽固定 230px，列距 300、行距 175。节点 >25 个先拆图或提醒 用户 图会很宽。

## 设计语言（勿改）
v6 极简主义：中性灰阶+单一强调色（节点自定义色除外），结构即信息、去装饰。工具栏只留标题+抓手/节点/连线/主题，其余收进溢出菜单；卡片弱边框单档阴影、3px 色条、标号/标签纯文字不做色块徽章，层级靠字号字重；属性面板分区线代替盒子、标签小字灰、输入框仅底线 focus 显形；缩放控件角落小浮岛低存在感 hover 才明显；圆角/阴影只用一档，动画短而克制。默认浅色点阵画布，主题可切换（深色仅作选项，默认不用，用户 不喜欢深色/灰底）。真单文件：CSS/JS 全内联，禁止引 CDN/网络字体。Excel 色板/Colors 对话框严格原样是唯一例外。

## 编辑器功能（模板自带，勿缩水）
v8（2026-12-18 用户 反馈）：①标题原地编辑无边框（仅极淡底线）；②抓手工具——开启后拖空白才平移画布（光标抓手），自动退出连线/放置模式，选节点或点其他工具自动退出抓手，非抓手拖空白不平移；③节点形状——点「节点」弹形状选择（矩形/圆角矩形/正方形/菱形/圆形/椭圆形/六边形），选后点击画布任意处放置，SVG 轮廓渲染（边框/色条/选中态随形、内容适配居中、锚点投影到形状边界），形状入数据持久化/导出、面板可改；④连线类型——点「连线」弹类型选择（带箭头/无箭头/虚线/虚线带箭头/点线/点线带箭头）并可一起选粗细（细 1.5/中 2/粗 3，先选粗细再点类型），新连线按所选类型与粗细生成，属性面板改类型/粗细保留。
v7（2026-12-18 用户 五点反馈）：①去掉属性上下移排序；②去掉属性编辑模式，名称与值默认直接可编辑、只保留删除；③新增属性真自定义（名+值自由填写、不选预设类型，确认/取消，颜色值自动色块，已有属性名也可直接改）；④左上角标题旁保留极简保存提示，格式「HH:MM 已保存」每次保存更新；⑤图表标题左上角原地点击修改，页面 title/导出文件名/JSON title 同步并持久化。
v6（2026-12-18 用户 反馈）：极简主义重设计——工具栏极简化（溢出菜单收纳导入导出/重置/居中）、卡片去装饰、面板底线输入框、缩放小浮岛、灰阶+单强调色，功能不缩水，Excel 颜色原样保留。自动保存为每次改动即时写 localStorage，无定时间隔。
v5（2026-12-18 用户 反馈）：①节点属性完全动态化——统一 props 模型，自定义字段添加后即独立属性字段，预设属性也可删除/排序/改类型，新增属性选类型+名称确认后入列，卡片按 props 顺序渲染，旧 JSON 自动迁移；②颜色完全按 Excel、不创新——下拉色板严格 Excel 原样（Automatic/Theme Colors/Standard Colors/More Colors…），浮动定位下方不足自动上翻不被裁剪；More Colors 打开 Excel Colors 对话框原样复刻（标题栏 Colors 可拖动、Standard/Custom 页签、蜂窝六边形色盘+灰阶行、OK/Cancel、New/Current 预览、Transparency 百分比，Custom 页 RGB/十六进制）。
v4（2026-12-18 用户 反馈）：①颜色面板严格模仿 Excel 原生色板（Automatic/Theme Colors 实际色值 10 列×5 行梯度/Standard Colors/More Colors… 确定取消+透明度），不创新；②自定义字段新增/修改先编辑态，点确认/回车才生效上卡，取消/Esc 丢弃；标号默认按创建先后自动续号；③UI/UX 按原版 Matrix.html 高级感重做（工具栏/卡片/面板统一间距字号阴影圆角、SVG 图标不用 emoji、克制动画），研读 anthropics/skills 的 frontend-design 原则（克制、层级、结构即信息）；④连线连接点可放在节点四周任意位置（side+ratio 存相对位置，拖端点吸附边框最近点沿边滑动，旧数据默认锚点兼容）。
拖拽节点、连线模式（点源→点目标）、增删节点、滚轮缩放、抓手拖空白平移、居中适应、重置默认、localStorage 按标题隔离自动保存、导出/导入 JSON（含主题/颜色，旧 JSON 兼容）、导出 SVG、导出 2x PNG。
v3（2026-12-18 用户 四点反馈）：①标号 badge 独立字段可编辑（内部 id 不变）；②分类自由输入+动态自定义字段 fields（任意新增类型）；③连线点选改善（28px 命中区、悬停高亮、近距离吸附选中、选中加粗+大端点手柄）；④Excel 式色板（Automatic/Theme Colors 10列明暗梯度/Standard Colors/More Colors 自定义 RGB+透明度，节点与连线共用）。
v2（2026-12-18 用户 五点反馈）：①节点全字段展示+面板全可编辑（标题/说明/标签/分类/色条/链接/备注，改动即时上卡）；②属性面板默认隐藏，点节点/连线滑出，点空白/✕/Esc 收起；③工具栏 6 种背景主题切换并持久化；④连线点击选中编辑（标签/颜色/线型/粗细/箭头开关/反向/删除），拖两端圆点改接到其他节点；⑤节点色条与连线任意 RGB（颜色选择器+十六进制+预设色板），随 JSON 导出导入。

## 验证清单
- [ ] 脚本输出节点/连线数与输入一致
- [ ] 生成文件无 `src=/href=` 外部资源（grep https 应只有 SVG 命名空间）
- [ ] JS 语法：抽 `<script>` 跑 `node --check`
- [ ] 坐标合理：主链 x 递增、分支不重叠（打印节点坐标核对）
- [ ] 标题已注入（`<title>` 与左上角），导出文件名随标题

## 文件
- `templates/diagram.html` — 通用模板，数据注入点 `DIAGRAM_DATA`
- `scripts/make_diagram.py` — JSON → 自动布局 → HTML
- 来源：Gemini 版 `Matrix.html`（2026-12-18），泛化时去业务数据、内联 CSS 去 CDN、分类/标题数据化、localStorage 按图隔离、连线加智能锚点与标签、导出文件名随标题。
