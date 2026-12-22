# 从零搭建

完成后的线路：

```
浏览器 ──读 PAC──┬─ 名单里的网站 → 127.0.0.1:1081 (SOCKS) ─┐
                 └─ 其他网站     → 直连或原有代理            ├─ SSH 隧道 → 你的服务器 → 网站
git / gh / 其他命令行 ─────────→ 127.0.0.1:1083 (HTTP) ────┘
```

| 端口 | 位置 | 用途 |
|---|---|---|
| 1081 | 电脑，仅本机 | SOCKS 代理，浏览器用 |
| 1082 | 电脑，仅本机 | 提供 PAC 文件 |
| 1083 | 电脑，仅本机 | HTTP 代理，给不支持 SOCKS 的工具用 |
| 8888 | 服务器，仅本机 | tinyproxy，1083 的另一端 |

**这些端口都不要对公网开放。** 服务器对外只需要 SSH。

标"用户做"的步骤涉及账号、密钥或系统设置，由用户自己操作，Claude 只给出命令并检查结果。

## 1. 准备服务器（用户做）

在 Oracle Cloud 创建一台 Ubuntu 虚拟机（Always Free 的 ARM 机型即可），或用任何能 SSH 登录的 Ubuntu/Debian 服务器。

- 地区决定网站看到的国家，创建后不方便改，先想好。
- 在电脑上生成密钥，创建虚拟机时填入 `.pub` 文件的内容：
  ```powershell
  ssh-keygen -t ed25519 -f "$HOME\.ssh\oracle_ed25519"
  ```
  隧道在后台运行，无法输入密码。如果给密钥设了密码，要另外配置 ssh-agent。
- 私钥只留在电脑上，不要发到聊天里或提交到仓库。

## 2. 确认 SSH 能连

```powershell
ssh -i "$HOME\.ssh\oracle_ed25519" ubuntu@服务器IP
```

第一次连接会显示服务器指纹，由用户核对后输入 `yes`。

- **能登录**：跳到第 4 步。
- **连接被重置或超时**：先检查 Oracle 的安全列表是否放行 22 端口。确认服务器没问题、只是当前网络连不上 22 端口，再做第 3 步。

## 3. SSH 连不上时：经 Cloudflare Tunnel（可选，用户做）

需要一个托管在 Cloudflare 的域名。

1. 在 Cloudflare Zero Trust 后台新建 Tunnel，按页面给的命令在服务器上安装 `cloudflared`。此时可用 Oracle 网页里的 Cloud Shell 登录服务器。
2. 给 Tunnel 加一个公开主机名，例如 `ssh.example.com`，服务填 `ssh://localhost:22`。如果 `cloudflared` 跑在 Docker 里，`localhost` 指的是容器本身，要改用能访问宿主机的地址。
3. 这个主机名任何人都能访问，所以服务器必须关闭 SSH 密码登录，最好再加一条 Cloudflare Access 规则。检查：
   ```bash
   sudo sshd -T | grep passwordauthentication
   ```
   结果应为 `no`。
4. 在电脑上从 Cloudflare 官方的 GitHub 发布页下载 Windows 版 `cloudflared.exe`，第 5 步用 `-Cloudflared` 指定它的位置。

## 4. 配置服务器

把脚本传到服务器运行，它只安装 tinyproxy，并限制为仅本机可访问：

```powershell
scp -i "$HOME\.ssh\oracle_ed25519" <skill 目录>\scripts\setup-server.sh ubuntu@服务器IP:
ssh -i "$HOME\.ssh\oracle_ed25519" ubuntu@服务器IP "sudo bash setup-server.sh"
```

走 Cloudflare 的，先做第 5 步的 `install`，再用 `scp ... oracle:` 和 `ssh oracle ...` 执行这一步。

最后应显示 `port 8888 listens on: 127.0.0.1:8888` 和 `proxy test: ok`。只想给浏览器用，可以跳过这一步，但 1083 会不可用。

## 5. 配置电脑

以下 `setup` 代表：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File <skill 目录>\scripts\setup-client.ps1
```

1. **安装文件**，按情况选一条：
   ```
   setup install -HostName 服务器IP -KeyFile "$HOME\.ssh\oracle_ed25519"
   setup install -HostName ssh.example.com -KeyFile ... -Cloudflared C:\路径\cloudflared.exe
   setup install -Alias 已有的SSH别名
   ```
   它会在 `~/.ssh/config` 加一个 `oracle` 别名（先备份），并把脚本放到 `%USERPROFILE%\bin`。已经装过时会停止，不会覆盖。

   不在名单里的网站默认直连。如果电脑原来通过本地代理上网，加上 `-DefaultRoute "PROXY 127.0.0.1:端口; DIRECT"`，否则那些网站会改为直连。

2. **手动登录一次**：运行 `ssh oracle`，核对指纹，确认不用输入密码就能登录，然后 `exit`。
3. **启动**：`setup start`
4. **启用（用户做）**：`setup enable`。它会设置登录后自动启动，并把 Windows 的自动配置脚本指向 PAC，原来的设置会保存下来。
5. **检查**：`setup status`。`exit country via socks` 和 `http` 应该是服务器所在国家。

## 6. 加第一个网站

回到 SKILL.md 的"加网站"。加完后在 Chrome 打开 `chrome://net-internals/#proxy`，点 **Re-apply settings**。

## 7. 命令行工具（可选）

命令行程序不看 PAC，要单独设置。

git 只让 GitHub 走隧道：

```powershell
git config --global http.https://github.com.proxy http://127.0.0.1:1083
```

其他程序，在启动它的窗口里设置，只对这个窗口有效：

```powershell
$env:HTTPS_PROXY = 'http://127.0.0.1:1083'; $env:HTTP_PROXY = 'http://127.0.0.1:1083'
```

程序如果已在后台运行，要完全退出再从这个窗口启动，否则仍走旧线路。

## 与其他代理软件共存

v2rayN 一类的软件要设为"不改变系统代理"。设为"自动配置系统代理"时，它会清掉 PAC 设置，名单里的网站就全部打不开了。

## 停用

`setup disable` 取消自动启动，并恢复原来的 PAC 设置。隧道会运行到注销为止，文件保留。设过 git 代理的，再运行：

```powershell
git config --global --unset http.https://github.com.proxy
```

## 出问题时

| 现象 | 检查 |
|---|---|
| `start` 报 tunnel: False | 看 `%USERPROFILE%\bin\oracle-tunnel.log`；多半是没核对过指纹、密钥有密码或连不上服务器 |
| 报端口已被占用 | 用 `-SocksPort`、`-HttpPort`、`-PacPort` 换端口，之后 `setup` 和 `site-route.ps1` 都要带上相同的端口 |
| socks 正常，http 失败 | 服务器上的 tinyproxy：`bash setup-server.sh --check` |
| 用一段时间就断 | 睡眠或换网络后会自动重连，等十几秒；仍不行看日志 |
