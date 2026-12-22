# add-site-via-oracle

让指定的网站走你自己的甲骨文服务器，其他网站不受影响。包含从零搭建和日常管理两部分，适用于 Windows，不需要管理员权限。

## 能做什么

- **从零搭建**：配置服务器、SSH 隧道、PAC 分流、断线重连、开机启动，见 [references/setup.md](references/setup.md)
- **管理名单**：加入、移出、查看、测试和验证网站
- **排查问题**：网站加了还是打不开时，逐项检查

服务器不限于甲骨文，任何能 SSH 登录的 Ubuntu/Debian 服务器都可以。

## 安装

```bash
npx skills add Larryxu001/Skills --skill add-site-via-oracle
```

或把整个文件夹复制到 `%USERPROFILE%\.claude\skills\`。

## 使用

直接对 Claude 说：

- 在这台电脑上从零搭一套甲骨文分流
- 把 https://www.example.com/ 加到甲骨文
- 现在哪些网站走甲骨文？
- 从甲骨文名单里删掉 example.com

## 内容

- `SKILL.md`：日常管理和排查
- `references/setup.md`：从零搭建的完整步骤
- `scripts/setup-server.sh`：配置服务器
- `scripts/setup-client.ps1`：配置电脑
- `scripts/site-route.ps1`：管理名单
- `assets/oracle-tunnel.template.ps1`：隧道和 PAC 脚本的模板

公司电脑或公司网络上使用前，请先确认得到许可。
