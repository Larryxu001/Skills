---
name: html-diagram-editor
description: 生成单文件交互式图表 HTML（思维导图/流程图/组织图/关系图）。浅色点阵画布、白卡片节点、分类色条，可拖拽/连线/双击编辑/缩放平移，localStorage 自动保存，可导出 JSON/SVG/PNG。零外部依赖、离线可用。
---

# 单文件交互式图表（html-diagram-editor）

## 触发
用户要画思维导图、流程图、组织图、关系图、架构图，或说「画个图/做个流程图 HTML」时用本 skill，交付**一个 .html 文件**，双击即开、可继续手动编辑。

## 做法（两步）
1. 把内容整理成 JSON（结构见下），存 /tmp 或 workspace。
2. 跑生成脚本：
```bash
python3 <skill目录>/scripts/make_diagram.py 输入.json -o <图名>.html
```
交付该 HTML 文件链接，附一句话说明可拖拽编辑、导出 PNG/SVG/JSON。

## 输入 JSON
```json
{"title": "图标题", "type": "flowchart",
 "categories": {"idea": {"label": "选题"}},
 "nodes": [{"id": "1", "title": "节点名", "desc": "一句说明", "owner": "负责人/标签", "category": "idea"}],
 "edges": [{"from": "1", "to": "2", "label": "通过"}]}
```
- `type`: `flowchart` 流程图 / `mindmap` 思维导图 / `org` 组织图 / `graph` 关系图。
- 节点必填 `id`+`title`；`desc`/`owner`/`category`/`x`/`y` 可选。标题短（≤12 字），说明一句。
- `categories` 可选：不给则按分类名自动配色；给了可定 `label` 和 `bar` 色。分类 3–6 个为宜，同类同色。
- 边 `label` 可选，判断分支（是/否、通过/退回）要标。

## 布局规则（脚本自动，无坐标也能用）
- flowchart/org/graph：最长路径分层，左→右推进；并行分支同层上下排、汇聚节点对齐中线；有回边（退回修改）不影响主链排布。
- mindmap：根在左、子节点向右树形展开，父节点对齐子节点中点；多根并排。
- 节点给了 `x/y` 就保留；全给坐标则完全不自动布局（复刻手工排版时用）。
- 节点宽固定 230px，列距 300、行距 175。节点 >25 个先拆图或提醒用户图会很宽。

## 设计语言（勿改）
浅色点阵画布 `#f8fafc`、白卡片圆角 12px、顶部 6px 分类色条、分类徽章、顶部工具栏、右侧检查器、贝塞尔连线带箭头。**不用深色/灰底**。真单文件：CSS/JS 全内联，禁止引 CDN/网络字体。

## 编辑器功能（模板自带，勿缩水）
拖拽节点、连线模式（点源→点目标）、点连线删除、双击编辑、右侧面板改标题/说明/标签/分类、增删节点、滚轮缩放、拖空白平移、居中适应、重置默认、localStorage 按标题隔离自动保存、导出/导入 JSON、导出 SVG、导出 2x PNG。

## 验证清单
- [ ] 脚本输出节点/连线数与输入一致
- [ ] 生成文件无 `src=/href=` 外部资源（grep https 应只有 SVG 命名空间）
- [ ] JS 语法：抽 `<script>` 跑 `node --check`
- [ ] 坐标合理：主链 x 递增、分支不重叠（打印节点坐标核对）
- [ ] 标题已注入（`<title>` 与左上角），导出文件名随标题

## 文件
- `templates/diagram.html` — 通用模板，数据注入点 `DIAGRAM_DATA`
- `scripts/make_diagram.py` — JSON → 自动布局 → HTML
- 设计要点：CSS/JS 全内联去 CDN、分类/标题数据化、localStorage 按图隔离、连线智能锚点与标签、导出文件名随标题。
