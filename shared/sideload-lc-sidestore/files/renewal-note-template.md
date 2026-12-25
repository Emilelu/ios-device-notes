# SideStore 续期备忘

- **7 天到期的是 App 的 provisioning profile，不是签名证书。**
  - 刷新：LiveContainer → 左上角 SideStore → My Apps → 点每行的「7 DAYS」计数，或 Refresh All（VPN 要连着）。
  - 已设每日快捷指令「Refresh All Apps (LiveContainer)」，SideStore 自己的 Background Refresh 也会跑（iOS 决定时机）。
- **签名证书（iPhone Developer / Apple Development）约 1 年有效，由 SideStore 自己续，不用手动去开发者后台：**
  - 登录或校验账号时若证书已过期/被吊销，会弹 **Revoke Certificates** → 点 Revoke，SideStore 吊销旧证书并新建一张；
  - 随后若出现 **Signing certificate mismatch detected** → 点 **Resign Now / Revoke and Resign Now**；
  - 官方安装文档说的「tap Yes / Refresh Now」就是这一步。
  - 刷新时报 `The signing certificate used to install "…" has expired` 时，按上面重签一次即可。
- 证书管理：Settings → Advanced Settings → **Certificate Management**（列出门户/本地证书、是否带私钥、新建/吊销/导入 p12、设为 active）。**没有私钥的证书不能设为 active**；换成别的工具（AltStore/Xcode）建的证书需要先导入它的私钥。
- 登录不上时（503 / -22441 / -45063）：
  1. Settings → Advanced Settings → User Customizations → On-Device Anisette 关掉，关闭 SideStore 再打开。
  2. Settings → User Customizations → Reset adi.pb → 取消勾选 Keep header customizations → Reset & Sign Out。
  3. Settings → Anisette Servers → Enable Auto Rotation 关掉 → 选 SideStore (New)（https://new.ani.sidestore.io）。
  4. Settings → User Customizations → Anisette Client Configuration → Remote Server Sync → Fetch → Save as Overrides。
  5. 关掉 SideStore，确认 VPN 已连，重开 SideStore 再登录。
- 日历里的年度提醒只用来「看一眼状态」，不是必须做的续期步骤。
