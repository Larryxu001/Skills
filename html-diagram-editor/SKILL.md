---
name: html-diagram-editor
description: 生成单文件交互式图表 HTML（思维导图/流程图/组织图/关系图）。白卡片节点、6 种背景主题、节点/连线任意 RGB 颜色，属性面板点击才滑出，节点全字段可编辑、连线可改标签/线型/箭头/拖端点改接，localStorage 自动保存，可导出 JSON/SVG/PNG。零外部依赖、离线可用。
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
 "nodes": [{"id": "1", "title": "节点名", "desc": "一句说明", "owner": "负责人/标签", "category": "idea",
            "color": "#ff6600", "link": "https://…", "note": "备注"}],
 "edges": [{"from": "1", "to": "2", "label": "通过", "color": "#059669", "style": "dashed", "width": 3, "arrow": true}]}
```
- `type`: `flowchart` 流程图 / `mindmap` 思维导图 / `org` 组织图 / `graph` 关系图。
- 节点必填 `id`+`title`；`desc`/`owner`/`category`/`x`/`y` 可选。标题短（≤12 字），说明一句。
- `categories` 可选：不给则按分类名自动配色；给了可定 `label` 和 `bar` 色。分类 3–6 个为宜，同类同色。
- 边 `label` 可选，判断分支（是/否、通过/退回）要标；`color`/`style`(solid|dashed|dotted)/`width`/`arrow` 可选。
- 节点 `color` 色条任意 RGB（不给跟随分类色）；`link`/`note` 可选，有则卡片展示。
- `theme` 可选：dots 浅色点阵（默认）/white 纯白/grid 方格纸/warm 暖纸/blueprint 浅蓝蓝图/dark 深色。

## 布局规则（脚本自动，无坐标也能用）
- flowchart/org/graph：最长路径分层，左→右推进；并行分支同层上下排、汇聚节点对齐中线；有回边（退回修改）不影响主链排布。
- mindmap：根在左、子节点向右树形展开，父节点对齐子节点中点；多根并排。
- 节点给了 `x/y` 就保留；全给坐标则完全不自动布局（复刻手工排版时用）。
- 节点宽固定 230px，列距 300、行距 175。节点 >25 个先拆图或提醒 Larry 图会很宽。

## 设计语言（勿改）
默认浅色点阵画布 `#f8fafc`、白卡片圆角 12px、顶部 6px 色条、分类徽章、顶部工具栏、贝塞尔连线带箭头。主题可切换（深色仅作选项，默认不用，Larry 不喜欢深色/灰底）。真单文件：CSS/JS 全内联，禁止引 CDN/网络字体。

## 编辑器功能（模板自带，勿缩水）
拖拽节点、连线模式（点源→点目标）、增删节点、滚轮缩放、拖空白平移、居中适应、重置默认、localStorage 按标题隔离自动保存、导出/导入 JSON（含主题/颜色，旧 JSON 兼容）、导出 SVG、导出 2x PNG。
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
