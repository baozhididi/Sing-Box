<p align="center">
  <img src="assets/icon.png" width="128" alt="Sing-Box">
</p>

<h1 align="center">Sing-Box</h1>

<p align="center">Native fnOS app Sing-Box · proxy server + config/subscription manager + official Web dashboard</p>

<p align="center">
  <img src="https://img.shields.io/badge/fnOS-App-0ea5e9?style=flat-square" alt="fnOS">
  <img src="https://img.shields.io/badge/platform-x86__64%20%7C%20ARM64-22c55e?style=flat-square" alt="platform">
  <img src="https://img.shields.io/badge/version-1.0.1-34d399?style=flat-square" alt="version">
  <img src="https://img.shields.io/badge/runtime-native%20process-8b5cf6?style=flat-square" alt="runtime">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a>
</p>

## What is this

[sing-box](https://github.com/SagerNet/sing-box) is a universal proxy platform. This project packages it as a native fnOS app:

- **Native process**: bundles the official sing-box core `1.14.11` (official builds for x86 / ARM64), runs directly on the NAS without Docker, and starts/stops with the app
- **Config & subscription manager**: the app entry; edit the config, validate, back up/restore, reload the service and import subscriptions from the browser — no SSH
- **Official Web dashboard**: the official sing-box Web dashboard, adapted for the fnOS app gateway path
- **Security hardening**: SOCKS / mixed inbounds get random username/password authentication, the API gets a random secret (the gateway proxy injects it automatically), and loopback targets are denied by default
- **Hi-res icon**: app center and in-app icons are unified at 1024×1024 for crisp display on mobile

## Screenshots

> Screenshots use fictional demo data (domains, device names, keys and logs are examples).
| Config editor | Subscription import |
| --- | --- |
| ![Config editor](assets/screenshot-manage.png) | ![Subscription import](assets/screenshot-subscriptions.png) |

| About | Service logs |
| --- | --- |
| ![About](assets/screenshot-settings.png) | ![Service logs](assets/screenshot-logs.png) |

| Dark theme | Mobile |
| --- | --- |
| ![Dark theme](assets/screenshot-manage-dark.png) | ![Mobile](assets/screenshot-mobile-manage.png) |

## Features

**Config & subscription manager** (app entry)

- Edit the config in the browser; `sing-box check` runs before saving, invalid config is not written
- Automatic backup on every save (last 20 kept), with one-click restore
- Confirmation before reloading; automatic rollback if validation or reload fails
- Subscription list: tick to enable, only enabled entries are fetched; edit or delete each entry
- Supported formats: sing-box `outbounds`, Clash / Mihomo `proxies`, base64 node lists, and ss / vmess / vless / trojan / hysteria2 / tuic / socks / http links (with reality, ws, grpc, httpupgrade, obfs)
- Import builds: nodes + per-region `urltest` groups + an auto-select selector (`自动测速`), with direct routing for China, AI domain routing and ad blocking

**Official Web dashboard**

- Includes the official sing-box Web dashboard, adapted for the fnOS app gateway path
- The gateway proxy automatically adds API authorization for dashboard requests, so the dashboard opens normally through the app entry in a browser
- Floating “配置” (Config) button at bottom-right returns to the manager page (shown only when accessed through the fnOS app gateway)
- See [Panel access](#panel-access) for mobile app usage

**Security & authentication**

- On first start, random SOCKS / mixed inbound credentials and a random API secret are generated and saved in `ports.conf`
- Existing configs are migrated automatically on upgrade to add inbound auth and the API secret (backed up first)
- The default route rejects loopback targets (`localhost`, `127.0.0.0/8`, `::1/128`, `0.0.0.0/8`) so LAN devices cannot reach NAS-local services through the proxy
- The manager entry is visible to administrators only (`allUsers: false`); proxy credentials are shown on the About page

**About page**

- Sing-Box core version, release notes, GitHub link
- Running status, ports, proxy credentials, config/data paths, dashboard directory
- `Cloudflare Tunnel` help button

**Misc**

- Light/dark appearance follows the system; responsive on mobile
- Wizard ports: SOCKS / mixed / panel, defaults `52333` / `52334` / `52778`
- `app/fetch-core` automatically fetches the official release if the core is missing during install/first start; offline installs with a bundled core are unaffected

## Architecture

```
Browser / fnOS App
      │  /app/singbox/*
      ▼
fnOS gateway (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py  ── strips gateway prefix; /manage* goes to manage.py, the rest to the sing-box API
      │  127.0.0.1:52778 (API + dashboard)
      ▼
app/bin/sing-box ── SOCKS 52333 / mixed 52334 (defaults)
```

- `/manage/*`: config & subscription manager, served by `manage.py` (Python standard library only)
- `/dashboard/*`, `/daemon.StartedService/*`: sing-box built-in `services/api` (gRPC-web and official dashboard static files)

## Repository layout

```
.
├── x86/                    # x86_64 sources
├── arm/                    # ARM64 sources
├── assets/                 # README images
├── fetch-deps.sh           # download the official sing-box core (x86 / arm)
├── preflight.sh            # pre-build check script
├── CHANGELOG.md
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
└── README.ja.md            # 日本語
```

Per-architecture directory (`x86/` or `arm/`):

```
x86/ (or arm/)
├── manifest                # fnOS app manifest (platform = x86 / arm)
├── ICON.PNG / ICON_256.PNG # app icons (1024×1024 HD)
├── cmd/                    # lifecycle and install/config/upgrade callback scripts
├── wizard/                 # install, upgrade and config wizard (ports)
├── config/                 # permissions and resources
└── app/
    ├── bin/                # sing-box core (not in repo; see fetch-deps.sh)
    ├── dashboard/          # official sing-box-dashboard static files
    ├── manage/             # manager pages (config, logs, about)
    ├── manage.py           # manager API (config, subscriptions, logs, status)
    ├── proxy.py            # fnOS gateway reverse proxy and local routes
    ├── ruleset/            # routing rule sets
    ├── config.default.json # default config template
    └── ui/                 # desktop entry resources
```

## Installation

**Manual install**: download the package for your architecture (`singbox_1.0.1_x86.fpk` or `singbox_1.0.1_arm.fpk`) from [Releases](https://github.com/baozhididi/Sing-Box/releases), then use fnOS App Center → manual install.

1. Set the three ports in the wizard (defaults `52333` / `52334` / `52778`)
2. Open the app and go to the “Config & Subscriptions” page
3. Use “Open dashboard” (top right) to reach the official Web dashboard; proxy credentials are shown on the About page

## Configuration

| Item | Default | Notes |
| --- | --- | --- |
| SOCKS port | 52333 | socks5 inbound; random username/password authentication, shown on the About page |
| Mixed port | 52334 | HTTP + SOCKS on one port; random username/password authentication |
| Panel / API port | 52778 | Loopback only, sing-box `services/api` + official dashboard, random secret |
| Config file | `/vol1/@appshare/sing-box/config.json` | Shared dir `sing-box` |
| Proxy credentials | Random on first start | Saved in `/vol1/@appdata/singbox/ports.conf` |

To change ports, use the app's “Config” settings or rerun the install wizard. On start, the app automatically aligns the inbound and `services/api` ports in `config.json` (backed up first) and migrates old configs to add inbound auth and the API secret.

## Panel access

- The official dashboard opens in a browser through the fnOS app gateway (the gateway proxy adds API authorization automatically).
- The fnOS mobile app's **Relay mode** forwards only the app entry, not the panel port or long-lived connections, so direct access from the mobile app is refused.
- To use the panel in the fnOS mobile app, expose the panel port (default `52778`) through a **Cloudflare Tunnel** reverse proxy and enter that address in the app's panel entry. Enable Cloudflare Access for that address. Full steps are in Settings → About → Cloudflare Tunnel.

## Data locations

| Item | Path |
| --- | --- |
| Config file | `/vol1/@appshare/sing-box/config.json` |
| App data (logs, subscription list, config backups, ports and credentials, etc.) | `/vol1/@appdata/singbox/` |
| Program directory | `/vol1/@appcenter/singbox/` |
| Desktop entry | `/app/singbox` |
| Proxy ports | SOCKS `52333` / mixed `52334` / panel `52778` (changeable in the wizard) |

Paths and ports are also shown on the app's About page.

## Development & build

Upstream binaries are not included in the repository; prepare the dependencies first:

```bash
# 1. Fetch the x86 / arm core from the official sing-box release (default 1.14.11)
#    into x86/app/bin and arm/app/bin: sing-box, libcronet.so, LICENSE
bash fetch-deps.sh          # or pick a version: SING_BOX_VERSION=1.14.11 bash fetch-deps.sh

# 2. Copy each architecture directory to a temp working directory
cp -a x86 /tmp/singbox-build-x86
cp -a arm /tmp/singbox-build-arm

# 3. Run the pre-build self-check
./preflight.sh /tmp/singbox-build-x86
./preflight.sh /tmp/singbox-build-arm

# 4. Build with fnpack (configure the signing certificate in fnpack)
cd /tmp/singbox-build-x86 && fnpack build
cd /tmp/singbox-build-arm && fnpack build

# Output: singbox_1.0.1_x86.fpk / singbox_1.0.1_arm.fpk
```

`fetch-deps.sh` skips cores that already exist and falls back to `SING_BOX_DL_PROXY` or the docker0 gateway proxy if a direct download fails. On the install side, `app/fetch-core` fetches the official release if the core is missing during install/first start; bundled cores are used as-is and offline installs are unaffected.

Both `x86_64` and `ARM64` are provided (`platform = x86 / arm` in the manifest). `preflight.sh` checks for `__pycache__` / `.pyc`, runtime data, leftover comments, a private-terms list (kept outside the repo as `.private-patterns`, selectable with `SB_PATTERNS_FILE`), and IP / email / token-like strings.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Credits & disclaimer

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box): proxy core
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard): official Web dashboard
- The sing-box core, dashboard and related trademarks belong to their respective authors; this is a third-party fnOS package with a custom manager page and is not affiliated with the upstream authors
- Repository: [github.com/baozhididi/Sing-Box](https://github.com/baozhididi/Sing-Box)
