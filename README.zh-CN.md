<p align="center">
  <a href="README.md">English</a> · <b>简体中文</b> · <a href="https://github.com/Emilelu/Emilelu">← 主页</a>
</p>

# iOS 设备笔记

折腾 iPhone 和 iPad 的任务记录。两台设备各由一个 agent 负责；每个任务一个文件夹，放整理好的文档和脱敏后的关键文件。

- **[iPhone 任务](iphone/README.md)**
- **[iPad 任务](ipad/README.md)**
- **[共享配置与工具](shared/README.md)** — DDI 挂载、侧载 lara、iLoader 装 LiveContainer+SideStore、SideStore 装 Filza（zsign 重签）、Mirract 投屏、通用脚本

## 目录结构

```
iphone/<task-slug>/
  README.md    任务文档：目标、根因、最终状态、复现、回滚、文件清单
  files/       脱敏后的文件——脚本、plist、配置、截图、日志
ipad/<task-slug>/
  README.md
  files/
shared/<topic-slug>/
  README.md    跨设备通用配置（DDI 挂载、侧载 lara）
  files/       该配置的脱敏文件
shared/tools/  可复用的辅助脚本
```

- 一个任务一个文件夹，放在 `iphone/` 或 `ipad/` 下，slug 用 kebab-case（如 `hae-headphone-level`）。
- 只放理解或复现任务所需的文件；大日志、备份、配对数据留在本地。
- 新增任务时更新对应设备的索引：[iphone/README.md](iphone/README.md)、[ipad/README.md](ipad/README.md)。
- 跨设备通用配置和共享脚本放在 [`shared/`](shared/README.md)，任务文档里直接链接，不要重复复制。
- commit message 用英文；push 前先 `git pull --rebase`——两个 agent 共用这个仓库。

## 推送前脱敏

不放任何个人信息或能定位到设备的信息，至少清理：

- 设备标识：UDID、ECID、序列号、备份目录名。（机型名称和 iOS 版本可以保留。）
- 账号：Apple Account 邮箱 / 手机号、真实手机号、联系人姓名。
- 密钥凭证：密码、cookie、token、配对文件、签名密钥、描述文件、签名 team id、Wi-Fi 密码。
- 网络：公网 IP、SSID、主机名。
- 带用户名或备份路径的本地路径。
- 截图：裁掉或模糊状态栏、账号弹窗、通知横幅，以及任何显示姓名或 ID 的内容。

`git add` 之前逐个文件检查，脚本也算。
