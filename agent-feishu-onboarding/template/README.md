# 飞书员工桥接模板

对齐的是能否稳定对话派活、及时回复，不是命名。本模板定版 AI 员工
桥接的**形态与配置**；行为标准见 `../behavior-alignment.md` 十项，
两份文件一起执行。新员工入职直接按本模板建。

## 1. 传输层：长连接（推荐）

- 飞书事件订阅选「使用长连接接收事件」，桥接用 lark-oapi WebSocket 客户端
  收 `im.message.receive_v1` + `card.action.trigger`。无需公网回调地址、
  无入站端口、无 webhook 鉴权令牌问题。
- 同一应用长连接只能单实例：从 webhook 迁移时先停 webhook 桥接，再起
  长连接桥接，不得双跑（双跑 = 重复 ack/重复入箱）。

### webhook → 长连接迁移步骤

1. 飞书开放平台：事件订阅改「使用长连接接收事件」，确认两个事件都在，
   创建新版本并发布（不发布不生效）。
2. 以本目录 `feishu_bridge.py` 为母版替换桥接：保留自己的 inbox 字段约定、
   发送工具与 config 路径；classify、@_all 文本兜底、去重、看门狗、
   卡片校验直接用母版实现，不再自研分叉。
3. config 按 `config.example.json` 补齐，无空值。
4. 停旧 webhook 容器 → 起长连接容器 → 看日志确认 WebSocket connected。
5. 模拟自测十项关键行为（见 behavior-alignment 验收方式）；真实四场景
   等老板发消息实测，不代发冒充。

## 2. 目录结构：一员工一目录

```
~/feishu-pilot/<slug>/          # slug 连字符小写，如 agent-1
├── bridge/                     # 桥接代码、config.json(600)、inbox.jsonl、
│                               # message-seen.json、pending-alerted.json
├── home/                       # 独立 HOME（CLI 登录态隔离；常驻型可空置）
├── workspace/                  # 员工说明文件（CLAUDE.md/AGENTS.md）与工作文件
└── scripts/                    # 汇总、健康检查等定时脚本
```

## 3. config 键

字段名与语义以 `config.example.json` 为准：

| 键 | 语义 |
|---|---|
| employee_name | 员工名（ack/告警文案取此） |
| app_id / app_secret | 飞书应用凭证；文件权限 600，值不入仓不进聊天 |
| verification_token | 事件订阅 token 登记（长连接不作入口鉴权，仍建议填） |
| bot_open_id | 本机器人 open_id（防自环、识别 @自己） |
| owner_open_id | 老板 open_id（message/mention 分类、卡片校验） |
| all_hands_chat_id | 全员群 chat_id |
| work_chat_id | 本人工作群 chat_id |

如需任务池多维表格、日历、SOP 文档等集成，自行在 config 中扩展键。

## 4. bridge 参考实现

`feishu_bridge.py`（员工名读 config.employee_name；无任何真实凭证/
chat_id/open_id）。已含：classify 十项行为（@规则、@_all token 兜底、
message/mention 分类）、持久化去重（message-seen.json 最近 5000）、
卡片回调老板校验+去重、pending 看门狗、ack 回原会话。
镜像：`python:3.12-slim` + `pip install lark-oapi`，
`CMD ["python3", "/bridge/feishu_bridge.py"]`，环境变量 `FEISHU_DIR=/bridge`。

- 常驻型员工：桥接只入箱+ack，agent 运行时 hook 轮询唤醒（间隔数秒）。
- CLI 型员工：桥接可改为直唤 CLI，行为语义与母版一致，不另立标准。
- 改桥接代码后必须重启容器并看日志确认新代码在跑。

## 5. watchdog

- 语义：pending（排队+处理）超 **180 秒**告警**一次**，持久化已告警
  集合防重复（含重启后），告警回工作群/原会话，文案含等待时长与来源；
  发送失败下轮重试。唤醒轮询停摆时这是唯一服务器侧防线。
- 形态：推荐**桥接内置线程**（随桥接生死，母版已含）；cron 每分钟脚本
  行为等价也可。

## 6. 容器与命名

- 容器名 `feishu-bridge-<slug>`，`restart: unless-stopped`，只挂自己
  bridge 目录（见 `docker-compose.example.yml`）。
- CLI 型容器必须非 root（部分 CLI 的免确认模式拒绝 root）。
