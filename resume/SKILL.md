---
name: resume
description: 当用户说 resume、接手或恢复项目开发时，核验 GitHub 与 CURRENT.md，恢复上下文并继续下一步。
---

# resume — 通用 AI 项目接力

适用于任意业务与技术栈的项目；完整代码同步以 GitHub 为权威源。全局安装一次，不要求各项目先安装技能或手动写规则。

1. 以用户当前工作目录定位目标项目/Git 根目录；不要把此技能的安装目录当成业务项目。目标不明确时先定位，不能在其他仓库执行操作。
2. 读取此 SKILL.md 同目录的 [references/WORKFLOW.md](references/WORKFLOW.md)，执行“共通约束”“项目适配”和“resume”部分。支持文件路径相对本 SKILL.md；项目状态路径相对目标项目根目录。
3. 当前状态固定为项目内 `.handoff/CURRENT.md`。handoff 首次使用时依据 [assets/CURRENT.template.md](assets/CURRENT.template.md) 创建它；resume 没有快照时按实际仓库恢复有限上下文，不能编造旧会话决策。
4. 不迁移或提交真实 .env、API Key、Secret、Token；不改写用户已有项目规则。只读需要的安全项目文件。

用户主动说 handoff 即请求本次任务的完整安全交接（包括已明确分支的提交推送）；说 resume 即请求核验并继续。只在真实冲突、信息或权限缺失时询问，不要求用户每次写长提示词。
