# Skills

Reusable Agent Skills maintained by `jackiexu001`.

Each skill is stored once in its own folder and follows the open [Agent Skills specification](https://agentskills.io/specification). The same source can be installed by different AI coding agents that support `SKILL.md`; there are no separate Codex and Claude copies.

## Available skills

| Skill | Purpose |
| --- | --- |
| `aichainmapui` | Builds editorial research pages, knowledge maps, industry-chain explainers, and content libraries with an AIChainMap-inspired visual system. |
| `handoff` | Saves project context and safely commits/pushes task changes to the confirmed GitHub work branch. |
| `resume` | Verifies Git and CURRENT.md, restores context, and continues development. |
| `wise-etf-ui` | Builds polished ETF and fund research interfaces with dense market data, sortable tables, comparison workflows, and responsive product navigation. |

## Project handoff

Say **handoff** before leaving a project; say **resume** in the same project on the receiving device or agent. Install both skills globally once on each device. The first handoff creates `.handoff/CURRENT.md` automatically. See [usage and installation](docs/ai-project-handoff.md).

## Install

### Codex

Ask Codex:

```text
Use $skill-installer to install aichainmapui from
https://github.com/jackiexu001/Skills/tree/main/aichainmapui
```

Replace `aichainmapui` with `wise-etf-ui` for the second skill. Restart Codex if a newly installed skill does not appear.

### Claude Code

Copy or link the required skill folder into either:

```text
~/.claude/skills/          # available to the current user
.claude/skills/           # available only in the current project
```

### Other agents

Download the required folder and place it in the product's documented Agent Skills location. A compatible agent must be able to discover and read `SKILL.md`. Products without Agent Skills support can still use `SKILL.md` as a manual project instruction.

## Repository conventions

- One skill per lowercase folder.
- Every folder contains a valid `SKILL.md` with the same `name` as the folder.
- Supporting documentation lives in `references/`; reusable output files live in `assets/`; deterministic helpers live in `scripts/`.
- Internal links use relative paths. Skills must not contain passwords, API keys, cookies, or machine-specific absolute paths.
- Core instructions remain product-neutral. Environment requirements belong in the `compatibility` field.
- Third-party sites may inform general design principles, but their source code, trademarks, and copyrighted assets are not redistributed here.

## License

The original instructions and reference materials in this repository are released under the MIT License. Third-party names remain the property of their respective owners and are used only to identify design references.
