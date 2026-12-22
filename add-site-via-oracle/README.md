# add-site-via-oracle

把网站加入"走甲骨文服务器"的分流名单：测试、改 PAC 规则、重启隧道、验证。

## 使用前提

这个 skill 只管理名单，不负责搭建隧道。电脑上需要已经有：

- Windows，自带 PowerShell 5.1 和 `curl.exe`
- 一个隧道脚本，默认 `%USERPROFILE%\bin\oracle-tunnel.ps1`，它负责：
  - 用 `ssh -D 127.0.0.1:1081` 建立 SOCKS 代理
  - 在 `http://localhost:1082/proxy.pac` 提供 PAC 文件，里面有 `var viaOracle = ["example.com", ...];`
- 一个守护脚本 `oracle-tunnel-keepalive.cmd`，在隧道退出后自动重新启动它
- 系统代理的自动配置地址指向上面的 PAC

服务器不限于甲骨文，任何能 SSH 登录的服务器都可以。

## 安装

```bash
npx skills add Larryxu001/Skills --skill add-site-via-oracle
```

或把整个文件夹复制到 `%USERPROFILE%\.claude\skills\`。

## 使用

直接对 Claude 说：

- 把 https://www.example.com/ 加到甲骨文
- 现在哪些网站走甲骨文？
- 从甲骨文名单里删掉 example.com

也可以自己运行脚本：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\.claude\skills\add-site-via-oracle\scripts\site-route.ps1" list
```

改完名单后，要在 Chrome 打开 `chrome://net-internals/#proxy`，点 **Re-apply settings**。
