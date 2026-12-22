---
name: add-site-via-oracle
description: 从零搭建"指定网站走自己的甲骨文服务器"的分流，并管理网站名单：配置服务器、SSH 隧道、PAC、开机启动，以及加入、移出、查看和排查网站。只要用户说"把某网站加到甲骨文"、"某网址通过甲骨文服务器走"、"某网站打不开，走甲骨文"、"现在哪些网站走甲骨文"、"从甲骨文名单删掉某网站"、"在新电脑上搭一套甲骨文分流"、"从零搭建甲骨文代理"，就使用这个 skill。适用于 Windows，不需要管理员权限。
---

# 网站走甲骨文

浏览器通过 PAC 文件决定每个网站走哪条线路。名单里的网站走 SSH 隧道，从你自己的服务器出去，其他网站不受影响。

## 先判断要做什么

- `%USERPROFILE%\bin\oracle-tunnel.ps1` **不存在**：还没搭建。读 [references/setup.md](references/setup.md)，按顺序做完，再回来加网站。
- **已存在**：直接看下面的"加网站"。不要重新安装。

## 管理名单

所有操作都用本 skill 的 `scripts/site-route.ps1`，不要手工改名单：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <skill 目录>\scripts\site-route.ps1 <动作> -Domain a.com,b.com
```

| 动作 | 作用 |
|---|---|
| `list` | 列出当前名单 |
| `test` | 比较直连和走隧道的结果，不改任何东西 |
| `add` / `remove` | 改名单，改前自动备份为 `.bak` |
| `reload` | 重启隧道，让新名单生效 |
| `verify` | 确认新名单已生效，且走隧道能连上 |

### 三种规则

`add` 用 `-Mode` 选择，不写就是 `all`：

| 模式 | 范围 | 什么时候用 |
|---|---|---|
| `all` | 域名和所有子域名 | 默认，绝大多数网站 |
| `subdomains` | 只有子域名，不含主域名和 `www` | 登录、应用等子域名要走服务器，但首页从国外访问会跳到国际版 |
| `exact` | 只有这一个主机名 | 大网站里只有个别服务打不开，其余要留在原线路，例如只加 `mail.example.com` |

默认值：隧道脚本 `%USERPROFILE%\bin\oracle-tunnel.ps1`，SOCKS 端口 1081，PAC `http://localhost:1082/proxy.pac`。不同时，用 `-TunnelScript`、`-SocksPort`、`-PacUrl`、`-Keepalive` 指定。

## 加网站

1. **先看名单。** 运行 `list`。已经在名单里还打不开，就不是分流问题，跳到"还是打不开"。
2. **测试。** 运行 `test`，看 `exit` 的值：
   - 直连失败、隧道 `exit=0`：适合加。
   - 两边都是 `exit=0`：网络是通的。告诉用户，确认他要的是换出口地区，再加。
   - 隧道也失败：先查隧道，不要加。
   - `http=403` 不等于不通，有的网站只是拒绝 curl 或机房 IP，要用浏览器确认。
3. **找全相关域名。** 只加主域名，常会出现页面能开但没有图片、样式或无法登录。打开网站，从网络请求里找出它自己的静态资源、图片和登录域名。
   - 只加确认属于这个网站的域名。
   - 不要加公共服务（如 `googleapis.com`、`cloudflare.com`、`run.app`、`cloudfront.net`）和广告统计域名，那会影响别的网站。
   - 没有证据的域名不要猜着加。
4. **加入并生效。** 依次运行 `add`、`reload`、`verify`。`reload` 会让隧道断开约半分钟，正在走隧道的下载会中断，先告诉用户。
5. **请用户刷新 Chrome 的代理设置。** Chrome 会缓存旧名单，而 `chrome://` 页面只能由用户自己打开：在地址栏输入 `chrome://net-internals/#proxy`，点 **Re-apply settings**，再刷新网站。
6. **汇报。** 写明加了哪些域名、`verify` 的结果，以及浏览器里是否确认能打开。用户没确认之前，不要说"已经能打开"。

删除网站用 `remove`，之后同样要 `reload` 和刷新 Chrome。

## 还是打不开

按顺序检查：

1. `verify` 是否通过。
2. 用户是否点了 **Re-apply settings**。
3. 系统的 PAC 设置是否还在。其他代理软件切到"自动配置系统代理"时会把它清掉：
   ```powershell
   (Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings').AutoConfigURL
   ```
   为空就告诉用户原因和恢复命令，由用户自己执行。
4. 是否漏了域名。看浏览器网络请求里失败的是哪个。
5. 网站是否拒绝机房 IP 或所在地区。这种情况换线路规则没有用，如实告诉用户。

## 规则

- 只加用户要求的网站。电脑或网络归公司管理时，用户应已获得许可。
- PAC 只对浏览器等遵守系统代理的程序有效。命令行工具要单独设置代理。
- `reload` 报告找不到守护进程时，不要自己结束或启动隧道，把情况告诉用户。没有守护循环，隧道停了不会自动恢复。
- 不要关闭或绕过安全软件，也不要替用户修改系统代理或开机启动项。
- 不要把服务器地址、密钥或个人网站名单写进这个 skill 或提交到仓库。
