# html-diagram-editor

单文件交互式图表编辑器 skill：生成思维导图 / 流程图 / 组织图 / 关系图的**单个 HTML 文件**，双击即开、离线可用、零外部依赖。

浅色点阵画布、白卡片节点、分类色条，支持拖拽、连线、双击编辑、缩放平移、localStorage 自动保存，导出 JSON / SVG / PNG。

## 安装

```bash
npx skills add Larryxu001/Skills --skill html-diagram-editor
```

或手动把本仓文件放进对应模型的 skill 目录：

| 模型 | 目录 |
| --- | --- |
| Claude Code | `~/.claude/skills/html-diagram-editor/` |
| Codex | `~/.agents/skills/html-diagram-editor/` |
| Gemini CLI | `~/.gemini/skills/html-diagram-editor/` |

## 用法

对你的 AI agent 说「画个流程图 / 思维导图」，它会按 `SKILL.md` 把内容整理成 JSON 并生成 HTML。也可以手动跑：

```bash
python3 scripts/make_diagram.py 输入.json -o 图名.html
```

输入 JSON 示例：

```json
{"title": "发布流程", "type": "flowchart",
 "nodes": [{"id": "1", "title": "选题"}, {"id": "2", "title": "写作"}, {"id": "3", "title": "发布"}],
 "edges": [{"from": "1", "to": "2"}, {"from": "2", "to": "3", "label": "通过"}]}
```

`type` 支持 `flowchart`（流程图）/ `mindmap`（思维导图）/ `org`（组织图）/ `graph`（关系图），无坐标自动布局。

## 文件

- `SKILL.md` — skill 说明（触发、布局规则、设计语言、验证清单）
- `templates/diagram.html` — 通用编辑器模板
- `scripts/make_diagram.py` — JSON → 自动布局 → 单文件 HTML
