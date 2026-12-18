# agent-feishu-onboarding

把 AI agent 当员工接入飞书的入职全流程 skill：一员工一应用一目录，
建工作群、进全员群报到、长连接桥接唤醒、通知改道工作群、每日汇总错峰。
附多员工行为对齐十项标准与可直接用的长连接桥接参考实现
（@规则、@_all 文本兜底、持久化去重、卡片回调校验、pending 看门狗）。

适用于一人公司/小团队运营多个 AI agent 员工、想在飞书里对话派活的场景。

## 安装

```bash
npx skills add Larryxu001/Skills --skill agent-feishu-onboarding
```

## 内容

- `SKILL.md` — 入职六步流程 + 汇报规范 + 验证清单
- `behavior-alignment.md` — 多员工行为对齐十项标准与验收方式
- `template/` — 桥接参考实现 `feishu_bridge.py`、config 示例、docker-compose 示例
