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

- **Native process**: sing-box runs directly on the NAS, no Docker required, starts and stops with the app
- **Manager page**: edit the config, validate, back up/restore, reload the service and import subscriptions from the browser — no SSH
- **Official dashboard**: the official sing-box Web dashboard, adapted for the fnOS app gateway
- **Wizard install**: set ports during installation, ready to use afterwards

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
- Floating **配置 (Config)** button at bottom-right returns to the manager page (shown only when accessed through the fnOS app gateway)
- Opens in a browser; see [Panel access](#panel-access) for mobile app usage

**About page**

- Sing-Box core version, release notes, GitHub link
- Running status, ports, config/data paths, dashboard directory
- `Cloudflare Tunnel` help button

**Misc**

- Light/dark appearance follows the system
- Mobile responsive
- Wizard ports: SOCKS / mixed / panel, defaults `52333` / `52334` / `52778`

## Architecture

```
Browser / fnOS App
      │  /app/singbox/*
      ▼
fnOS gateway (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py  ── strips gateway prefix; /manage* is handled by manage.py, the rest is forwarded to sing-box API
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
├── preflight.sh            # pre-build check script
├── assets/                 # README images
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
├── README.ja.md            # 日本語
└── CHANGELOG.md
```

Per-architecture directory:

```
x86/
├── manifest                # fnOS app manifest
├── ICON.PNG / ICON_256.PNG # icons
├── cmd/                    # lifecycle and install/config/upgrade callback scripts
├── wizard/                 # install, upgrade and config wizard (ports)
├── config/                 # permissions and resources
└── app/
    ├── bin/                # sing-box binaries (not included; see Development & build)
    ├── dashboard/          # official sing-box-dashboard static files
    ├── manage/             # manager pages (config, logs, about)
    ├── manage.py           # manager API (config, subscriptions, logs, status)
    ├── proxy.py            # fnOS gateway reverse proxy and local routes
    ├── ruleset/            # routing rule sets
    ├── config.default.json # default config template
    └── ui/                 # desktop entry resources
```

## Install

**Manual**: download the `.fpk` for your architecture from [Releases](https://github.com/baozhididi/Sing-Box/releases).

1. fnOS App Center → manual install → select the `.fpk`
2. Set the three ports in the wizard (defaults `52333` / `52334` / `52778`)
3. Open the app and go to the "Config & Subscriptions" page

## Configuration

| Item | Default | Notes |
| --- | --- | --- |
| SOCKS port | 52333 | socks5 inbound |
| Mixed port | 52334 | HTTP + SOCKS on one port |
| Panel / API port | 52778 | loopback only, sing-box `services/api` + dashboard |
| Config file | `/vol1/@appshare/sing-box/config.json` | shared dir `sing-box` |

To change ports, use the app's "Config" settings or rerun the install wizard. On start, the app automatically aligns the inbound and `services/api` ports in `config.json` (backed up first).

## Panel access

- The official dashboard opens in a browser through the fnOS app gateway.
- The fnOS mobile app's **Relay mode** forwards only the app entry, not the panel port or long-lived connections, so direct access from the mobile app is refused.
- To use the panel in the fnOS mobile app, expose the panel port (default `52778`) through a **Cloudflare Tunnel** reverse proxy and enter that address in the app's panel entry. Enable Cloudflare Access for that address. Full steps are in Settings → About → Cloudflare Tunnel.

## Development & build

Upstream binaries are not included in the repository; prepare them before building:

- `app/bin/sing-box`: official release (`linux-amd64` / `linux-arm64`, this version uses **1.14.11**) from [SagerNet/sing-box releases](https://github.com/SagerNet/sing-box/releases)
- `app/bin/libcronet.so`: cronet lib from the same release if needed

```bash
# 1. copy an arch dir to a temp working dir
cp -a x86 /tmp/singbox-build

# 2. run pre-build check
./preflight.sh /tmp/singbox-build

# 3. build with fnpack 1.3.4 (configure the signing certificate in fnpack)
cd /tmp/singbox-build && fnpack build

# 4. install in a test environment and verify the pages
```

## Data locations

| Item | Path |
| --- | --- |
| Config file | `/vol1/@appshare/sing-box/config.json` |
| App data (logs, subscription list, config backups, etc.) | `/vol1/@appdata/singbox/` |

Paths are also shown on the app's About page.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Credits

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box): core
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard): official Web dashboard
