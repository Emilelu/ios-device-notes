# SideStore 证书续期

- 免费 Apple 账号的签名有效期 7 天，需要每 7 天刷新一次（SideStore 会在后台自动刷新，但 iOS 决定时机，不能当闹钟用）。
- 手动续期（VN 必须连着）：
  1. 确认 LocalDevVPN 已连接（设置 → VPN → LocalDevVPN → 连接；建议开 Connect On Demand）。
  2. 打开 LiveContainer → 左上角 SideStore → My Apps → Refresh All。
  3. 等刷新结束；退出 SideStore，回 LiveContainer。
- 快捷指令：Shortcuts 里已建每日自动化「Refresh All Apps (LiveContainer)」，每天会自动跑一次。
- 登录不上时（503 / -22441 / -45063）：
  1. Settings → Advanced Settings → User Customizations → On-Device Anisette 关掉，关闭 SideStore 再打开。
  2. Settings → User Customizations → Reset adi.pb → 取消勾选 Keep header customizations → Reset & Sign Out。
  3. Settings → Anisette Servers → Enable Auto Rotation 关掉 → 选 SideStore (New)（https://new.ani.sidestore.io）。
  4. Settings → User Customizations → Anisette Client Configuration → Remote Server Sync → Fetch → Save as Overrides。
  5. 关掉 SideStore，确认 VPN 已连，重开 SideStore 再登录。
- 到期前提醒：日历里每年重复的提醒（提前 3 天），到那时检查一次证书状态。
