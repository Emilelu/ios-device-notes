# Dual-VPN auto-refresh shortcut (hide.me IKEv2 + LocalDevVPN)

2026-12-27 field note. Source guide: <https://github.com/zaiplanet/livecontainer-sidestore-autorefresh> ("LiveContainer + SideStore Auto-Refresh Shortcut", iOS 26.4).

## Why two VPNs

The iOS 26.4 lockdown change broke SideStore's normal refresh path; the community workaround connects a first VPN (originally VPN Super via IKEv2), then LocalDevVPN, then runs the SideStore refresh. On both of our devices this is implemented as a 14-action Shortcut named **Refresh All Apps** (same name as the old 7-step one).

## Free IKEv2 VPN used

VPN Super was paid only in our region, so the first VPN is **hide.me VPN** (App Store id 953040671, bundle `com.eventur.Hide.me`), free 10 GB/month, which supports IKEv2.

1. Install hide.me VPN from the App Store → allow notifications / WLAN & cellular data → choose the **Free** plan → start the free VPN → Settings → Protocol → **IKEv2** → iOS asks to add a VPN configuration → Allow → device passcode.
2. In hide.me VPN → Location → **Netherlands - Free** (荷兰 - 無料) → Connect. The iOS VPN list then shows the IKEv2 configuration as **hide.me VPN** under パーソナル VPN (alongside an older `hide.me VPN iOS Wireguard` entry under デバイス VPN).
3. Verified IP 45.144.196.107 when connected to the Netherlands - Free node.

GoldenNugget: the v12 preset had `com.apple.racoon: false` (IKEv2 daemon disabled). The v13 preset re-enables it — see `ipad/goldennugget-tweak-fix/files/goldennugget-vpn-ikev2-fix-v13.yaml` (167/181 disabled, applied on iPad).

Also turn **LocalDevVPN → On Demand (オンデマンド接続) OFF** on both devices: the shortcut does all the connecting itself. Path: Settings → VPN → LocalDevVPN ⓘ → オンデマンド接続 off.

## The 14-step shortcut (final)

1. 「VPN “hide.me VPN” に接続」 (Set VPN → hide.me VPN → On)
2. 3 秒待機
3. 「VPN “hide.me VPN” に接続」 (duplicate — works around the iOS VPN switching bug)
4. 5 秒待機
5. 「Enable LocalDevVPN」 (LocalDevVPN action, operation Enable)
6. 5 秒待機
7. 「LiveContainer を開く」 (Open App → LiveContainer)
8. 4 秒待機
9. 「sidestore:// を開く」 (Open URLs → sidestore://)
10. 6 秒待機
11. 「Refresh All Apps」 (LiveContainer action; make sure **Show When Run is OFF**)
12. 45 秒待機
13. 「VPN “LocalDevVPN” から接続解除」 (Set VPN → LocalDevVPN → Off)
14. 「VPN “hide.me VPN” から接続解除」 (Set VPN → hide.me VPN → Off)

Share link (created on iPad via Shortcuts → Share → Copy iCloud Link): <https://www.icloud.com/shortcuts/81789cb25391451589ff285c49c60994>
On the second device: open the link in Safari → ショートカットを入手 → 開く → ショートカットを追加 → 置き換え (same name replaces the old version). The 14-step version imported this way was confirmed on iPhone.

## Running it (field notes)

- iPad (iPadOS 26.7.5): tap ▶ in the editor → runs through all 14 steps unattended (allow the first-time prompts).
- iPhone (iOS 18.7): first run shows two extra privacy prompts — 「“Refresh All Apps” が “LocalDevVPN” からアクションを実行することを許可しますか？」 and 「“Refresh All Apps” が “LiveContainer” を開くことを許可しますか？」 → 許可.
- iPhone iOS 18.7 then suspends Shortcuts when LiveContainer opens: the run stops at the 4 秒待機 step. Go home → Spotlight → ショートカット to bring Shortcuts back to the foreground — the shortcut resumes, reaches 45 秒待機 → both VPNs disconnect → finish. Then the VPN page shows 未接続 for both sections.
- Final state after a clean run: VPN line shows 未接続 (both デバイス VPN and パーソナル VPN), no VPN badge in status bar.