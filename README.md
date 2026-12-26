<p align="center">
  <b>English</b> · <a href="README.zh-CN.md">简体中文</a> · <a href="https://github.com/Emilelu/Emilelu">← Profile</a>
</p>

# iOS device notes

Per-task notes from tinkering with an iPhone and an iPad. Each device is driven by its own agent; every task gets a folder with a write-up and the sanitized files that mattered.

- **[iPhone tasks](iphone/README.md)**
- **[iPad tasks](ipad/README.md)**
- **[Shared setup and tools](shared/README.md)** — DDI mount, sideloading lara, LiveContainer+SideStore via iLoader, Filza via SideStore (zsign re-sign), Mirract mirroring, helper scripts

## Layout

```
iphone/<task-slug>/
  README.md    the task: goal, root cause, final state, reproduction, rollback, file list
  files/       sanitized artifacts — scripts, plists, configs, screenshots, logs
ipad/<task-slug>/
  README.md
  files/
shared/<topic-slug>/
  README.md    cross-device setup any task may need (DDI mount, sideloading lara)
  files/       sanitized artifacts for that setup
shared/tools/  reusable helper scripts
```

- One task = one folder under `iphone/` or `ipad/`, slug in kebab-case (e.g. `hae-headphone-level`).
- Add only what is needed to understand or reproduce the task; large logs, backups and pairing data stay local.
- Update the device index ([iphone/README.md](iphone/README.md), [ipad/README.md](ipad/README.md)) when adding a task.
- Cross-device setup and shared scripts live under [`shared/`](shared/README.md); link to them from task READMEs instead of duplicating.
- Commit messages in English. Pull with `--rebase` before pushing — two agents write to this repository.

## Sanitize before pushing

Nothing personal or device-identifying goes in. Scrub at least:

- Device identifiers: UDID, ECID, serial number, backup folder names. (Model name and iOS version are fine.)
- Accounts: Apple Account email / phone number, real phone numbers, contact names.
- Secrets: passwords, cookies, tokens, pairing files, signing keys, provisioning profiles, signing team ids, Wi-Fi credentials.
- Network: public IPs, SSIDs, hostnames.
- Local paths that contain a username or a backup path.
- Screenshots: crop or blur status bars, account prompts, notification banners, and anything showing a name or ID.

Check every file — scripts included — before `git add`.
