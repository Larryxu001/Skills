---
name: html-diagram-editor
description: 生成单文件交互式图表 HTML（思维导图/流程图/组织图/关系图）。高级感浅色 UI、白卡片节点、6 种背景主题、严格模仿 Excel 的色板（Automatic/Theme Colors/Standard Colors/More Colors），属性面板点击才滑出，标号自动续号可改、分类自由输入、自定义字段确认后生效，连线锚点可沿节点四边任意定位、近距离吸附点选，localStorage 自动保存，可导出 JSON/SVG/PNG。零外部依赖、离线可用。
---

# 单文件交互式图表（html-diagram-editor）

## 触发
Larry 要画思维导图、流程图、组织图、关系图、架构图，或说「画个图/做个流程图 HTML」时用本 skill，交付**一个 .html 文件**，双击即开、可继续手动编辑。

## 做法（两步）
1. 把内容整理成 JSON（结构见下），存 /tmp 或 workspace。
2. 跑生成脚本：
```bash
python3 ~/workspace/custom-skills/html-diagram-editor/scripts/make_diagram.py 输入.json -o ~/workspace/your_files/<图名>.html
```
交付该 HTML 文件链接，附一句话说明可拖拽编辑、导出 PNG/SVG/JSON。

## 输入 JSON
```json
{"title": "图标题", "type": "flowchart", "theme": "dots",
 "categories": {"idea": {"label": "选题"}},
 "nodes": [{"id": "1", "badge": "#1", "title": "节点名", "desc": "一句说明", "owner": "负责人/标签",
            "category": "任意分类名", "color": "#ff6600", "link": "https://…", "note": "备注",
            "fields": [{"label": "副标题", "value": "…"}, {"label": "状态", "value": "进行中"}]}],
 "edges": [{"from": "1", "to": "2", "label": "通过", "color": "#059669", "style": "dashed", "width": 3, "arrow": true,
            "fromAnchor": {"side": "bottom", "ratio": 0.3}, "toAnchor": {"side": "top", "ratio": 0.7}}]}
```
- `type`: `flowchart` 流程图 / `mindmap` 思维导图 / `org` 组织图 / `graph` 关系图。
- 节点必填 `id`+`title`；`badge` 标号（默认按创建先后自动 `#1`、`#2`…续号，删除不重排，可手动改，改后不被自动覆盖）/`desc`/`owner`/`category`/`x`/`y` 可选。标题短（≤12 字），说明一句。
- `fields` 动态自定义字段 `[{label,value}]`：任意字段名（副标题/负责人/日期/状态…），卡片按序展示，面板可新增/改名/改值/删除，预先不定死。
- `category` 自由文本，不预设枚举：新分类自动配色并加入面板建议（datalist）。`categories` 可选：给了可定 `label` 和 `bar` 色。分类 3–6 个为宜，同类同色。
- 边 `label` 可选，判断分支（是/否、通过/退回）要标；`color`/`style`(solid|dashed|dotted)/`width`/`arrow` 可选。`fromAnchor`/`toAnchor` 连接点位置 `{side:top|right|bottom|left, ratio:0~1}` 可选，不给走智能默认；编辑器里拖端点可沿节点四边任意滑动定位、拖到其他节点改接，节点移动时锚点跟随。
- 节点 `color` 色条任意颜色（`#RRGGBB` 或 `rgba(…)` 带透明度，不给跟随分类色）；`link`/`note` 可选，有则卡片展示。
- `theme` 可选：dots 浅色点阵（默认）/white 纯白/grid 方格纸/warm 暖纸/blueprint 浅蓝蓝图/dark 深色。

## 布局规则（脚本自动，无坐标也能用）
- flowchart/org/graph：最长路径分层，左→右推进；并行分支同层上下排、汇聚节点对齐中线；有回边（退回修改）不影响主链排布。
- mindmap：根在左、子节点向右树形展开，父节点对齐子节点中点；多根并排。
- 节点给了 `x/y` 就保留；全给坐标则完全不自动布局（复刻手工排版时用）。
- 节点宽固定 230px，列距 300、行距 175。节点 >25 个先拆图或提醒 Larry 图会很宽。

## 设计语言（勿改）
默认浅色点阵画布 `#f8fafc`、白卡片圆角 12px、顶部 6px 色条、分类徽章、顶部工具栏、贝塞尔连线带箭头。主题可切换（深色仅作选项，默认不用，Larry 不喜欢深色/灰底）。真单文件：CSS/JS 全内联，禁止引 CDN/网络字体。

## 编辑器功能（模板自带，勿缩水）
v4（2026-12-18 Larry 反馈）：①颜色面板严格模仿 Excel 原生色板（Automatic/Theme Colors 实际色值 10 列×5 行梯度/Standard Colors/More Colors… 确定取消+透明度），不创新；②自定义字段新增/修改先编辑态，点确认/回车才生效上卡，取消/Esc 丢弃；标号默认按创建先后自动续号；③UI/UX 按原版 Matrix.html 高级感重做（工具栏/卡片/面板统一间距字号阴影圆角、SVG 图标不用 emoji、克制动画），研读 anthropics/skills 的 frontend-design 原则（克制、层级、结构即信息）；④连线连接点可放在节点四周任意位置（side+ratio 存相对位置，拖端点吸附边框最近点沿边滑动，旧数据默认锚点兼容）。
拖拽节点、连线模式（点源→点目标）、增删节点、滚轮缩放、拖空白平移、居中适应、重置默认、localStorage 按标题隔离自动保存、导出/导入 JSON（含主题/颜色，旧 JSON 兼容）、导出 SVG、导出 2x PNG。
v3（2026-12-18 Larry 四点反馈）：①标号 badge 独立字段可编辑（内部 id 不变）；②分类自由输入+动态自定义字段 fields（任意新增类型）；③连线点选改善（28px 命中区、悬停高亮、近距离吸附选中、选中加粗+大端点手柄）；④Excel 式色板（Automatic/Theme Colors 10列明暗梯度/Standard Colors/More Colors 自定义 RGB+透明度，节点与连线共用）。
v2（2026-12-18 Larry 五点反馈）：①节点全字段展示+面板全可编辑（标题/说明/标签/分类/色条/链接/备注，改动即时上卡）；②属性面板默认隐藏，点节点/连线滑出，点空白/✕/Esc 收起；③工具栏 6 种背景主题切换并持久化；④连线点击选中编辑（标签/颜色/线型/粗细/箭头开关/反向/删除），拖两端圆点改接到其他节点；⑤节点色条与连线任意 RGB（颜色选择器+十六进制+预设色板），随 JSON 导出导入。

## 验证清单
- [ ] 脚本输出节点/连线数与输入一致
- [ ] 生成文件无 `src=/href=` 外部资源（grep https 应只有 SVG 命名空间）
- [ ] JS 语法：抽 `<script>` 跑 `node --check`
- [ ] 坐标合理：主链 x 递增、分支不重叠（打印节点坐标核对）
- [ ] 标题已注入（`<title>` 与左上角），导出文件名随标题

## 文件
- `templates/diagram.html` — 通用模板，数据注入点 `DIAGRAM_DATA`
- `scripts/make_diagram.py` — JSON → 自动布局 → HTML
- 来源：Larry 上传的 Gemini 版 `Matrix.html`（2026-12-18），泛化时去业务数据、内联 CSS 去 CDN、分类/标题数据化、localStorage 按图隔离、连线加智能锚点与标签、导出文件名随标题。
