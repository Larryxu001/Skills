# Skills

Reusable Agent Skills maintained by `Larryxu001`. 每个 skill 一个文件夹，遵循开放的 [Agent Skills specification](https://agentskills.io/specification)，Claude Code、Codex、Gemini CLI 等支持 `SKILL.md` 的 agent 都可单独安装调用。

## Available skills（12）

| Skill | 用途 | 安装 |
| --- | --- | --- |
| [`add-site-via-oracle`](add-site-via-oracle/) | 让指定网站走自己的甲骨文服务器：从零搭建 SSH 隧道与 PAC 分流，并管理网站名单（Windows） | `npx skills add Larryxu001/Skills --skill add-site-via-oracle` |
| [`aichainmapui`](aichainmapui/) | 编辑型研究页、知识地图、产业链解读与内容库的视觉系统 | `npx skills add Larryxu001/Skills --skill aichainmapui` |
| [`agent-feishu-onboarding`](agent-feishu-onboarding/) | AI 员工飞书入职：工作群/全员群、桥接唤醒、汇报路由 | `npx skills add Larryxu001/Skills --skill agent-feishu-onboarding` |
| [`agent-operating-rules`](agent-operating-rules/) | 多 agent 协作通用操作规则 | `npx skills add Larryxu001/Skills --skill agent-operating-rules` |
| [`ai-office-3d`](ai-office-3d/) | 3D 办公室场景与参数化家具（Forma） | `npx skills add Larryxu001/Skills --skill ai-office-3d` |
| [`handoff`](handoff/) | 项目交接：保存上下文并安全提交推送 | `npx skills add Larryxu001/Skills --skill handoff` |
| [`html-diagram-editor`](html-diagram-editor/) | 单文件交互式思维导图/流程图编辑器 HTML，零依赖离线可用 | `npx skills add Larryxu001/Skills --skill html-diagram-editor` |
| [`resume`](resume/) | 项目接力恢复：校验 Git 与 CURRENT.md 后继续开发 | `npx skills add Larryxu001/Skills --skill resume` |
| [`us-stock-earnings-factsheet`](us-stock-earnings-factsheet/) | 美股财报一图看懂规范 | `npx skills add Larryxu001/Skills --skill us-stock-earnings-factsheet` |
| [`us-stock-earnings-pipeline`](us-stock-earnings-pipeline/) | 美股财报全流程：核实、索引、全文、解读 | `npx skills add Larryxu001/Skills --skill us-stock-earnings-pipeline` |
| [`wise-etf-ui`](wise-etf-ui/) | ETF/基金研究界面设计系统 | `npx skills add Larryxu001/Skills --skill wise-etf-ui` |
| [`youtube-caption-archive`](youtube-caption-archive/) | YouTube 字幕归档与本地观看页 | `npx skills add Larryxu001/Skills --skill youtube-caption-archive` |

## Install

单独装一个（推荐）：

```bash
npx skills add Larryxu001/Skills --skill html-diagram-editor
```

把 `html-diagram-editor` 换成上表任意 skill 名；加 `-a claude-code` / `-a codex` / `-a gemini-cli` 指定目标 agent，加 `-g` 全局安装。

手动安装：把 skill 文件夹复制到对应目录——Claude Code `~/.claude/skills/`、Codex `~/.agents/skills/`、Gemini CLI `~/.gemini/skills/`。

## Project handoff

离开项目前说 **handoff**，在另一台设备/agent 上说 **resume**。详见 [usage and installation](docs/ai-project-handoff.md)。

## Repository conventions

- One skill per lowercase folder; every folder contains a valid `SKILL.md` whose `name` matches the folder.
- Supporting docs in `references/`, reusable files in `assets/`/`templates/`, helpers in `scripts/`.
- Skills must not contain passwords, API keys, cookies, or machine-specific absolute paths.

## License

MIT License. Third-party names remain the property of their respective owners.
