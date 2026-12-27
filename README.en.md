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

- **Native process**: sing-box runs directly on the NAS, no Docker layer, starts/stops with the app
- **Manager page**: edit config, validate, backup/restore, reload, import subscriptions from the browser — no SSH
- **Official dashboard**: the sing-box Web dashboard bundled as-is, works in mobile browsers too
- **Wizard install**: choose your ports during install, ready to use after

## Features

**Config & subscription manager** (app entry)

- Edit the config file online; `sing-box check` runs before saving, invalid config is never written
- Automatic backups on every save (last 20 kept), one-click restore
- Reload service: centered confirm dialog, auto rollback if reload fails
- Subscription list: checkbox = enabled, only enabled ones are pulled; edit/delete per entry
- Supported formats: sing-box `outbounds`, Clash / Mihomo `proxies`, base64 node lists, ss / vmess / vless / trojan / hysteria2 / tuic / socks / http links (with reality, ws, grpc, httpupgrade, obfs)
- Import generates: nodes + `auto` (urltest) + `proxy` (selector) + `direct`, `route.final = proxy`

**Official Web dashboard**

- Bundled as-is; a floating **配置 (Config)** button at the bottom-right returns to the manager page (only shown on the fnOS app gateway path)
- Access note: the mobile app's relay mode only forwards the app entry and does not forward the panel port, so direct access is refused. Workaround: expose the panel port (default `52778`) via **Cloudflare Tunnel** and enter that address in the app. The notice appears on first open; full steps are in Settings → About
- First-run notice is shown once per installation

**About page**

- Sing-Box core version, release notes, GitHub link
- Running status, ports, config/data paths, dashboard dir
- `Cloudflare Tunnel` help button with the full guide

**Misc**

- Light/dark follows the system
- Mobile responsive
- Wizard ports: SOCKS / mixed / panel, defaults `52333` / `52334` / `52778`

## Architecture

```
Browser / fnOS App
      │  /app/com-singbox-server/*
      ▼
fnOS gateway (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py  ── strips prefix, /manage* served locally, rest forwarded to sing-box
      │  127.0.0.1:52333 socks / 52334 mixed / 52778 api+dashboard
      ▼
app/bin/sing-box ── experimental.cache_file (cache.db)
```

- `/manage/*`: manager pages (config, subscriptions, logs, about), Python standard library only
- `/dashboard/*`, `/daemon.StartedService/*`: sing-box `services/api` (gRPC-web + official dashboard static files)

## Repository layout

```
.
├── x86/                    # x86_64 sources (manifest + cmd + wizard + app + icons)
├── arm/                    # ARM64 sources (mirrors x86, differs in platform and binary)
├── preflight.sh            # pre-build check script
├── assets/                 # README images
├── CHANGELOG.md
└── README.md
```

Per-architecture directory:

```
x86/
├── manifest                # fnOS app manifest
├── ICON.PNG / ICON_256.PNG # desktop icons
├── cmd/                    # lifecycle scripts: start/stop/status
├── wizard/                 # install wizard (ports)
├── config/                 # permissions and resources
└── app/
    ├── bin/                # upstream sing-box binaries (not in repo, see below)
    ├── dashboard/          # official sing-box-dashboard build
    ├── manage/             # manager pages (index / logs / settings + common.js + styles.css)
    ├── manage.py           # manager API (config, subs, logs, status)
    ├── proxy.py            # gateway prefix proxy + local routes
    ├── config.default.json # default config template
    └── ui/                 # desktop UI resources
```

## Install

**App Center**: search "Sing-Box" and install after listing.

**Manual**: download the `.fpk` for your architecture from [Releases](https://github.com/baozhididi/Sing-Box/releases).

1. fnOS App Center → manual install → select the `.fpk`
2. Wizard ports (defaults `52333` / `52334` / `52778`)
3. Open the app → "Config & Subscriptions" page

## Configuration

| Item | Default | Notes |
| --- | --- | --- |
| SOCKS port | 52333 | socks5 inbound |
| Mixed port | 52334 | HTTP + SOCKS on one port |
| Panel / API port | 52778 | loopback only, sing-box `services/api` + dashboard |
| Config file | `/vol1/@appshare/sing-box/config.json` | shared dir `sing-box` |

To change ports, re-run the wizard. On start `manage.py sync-ports` aligns inbound and `services/api` ports in `config.json` (backed up first).

## Panel access notes (important)

- The native dashboard works in a **browser** through the fnOS app entry
- The mobile app's **relay mode** does not forward the panel port — access is refused by design
- Current workaround: configure a **Cloudflare Tunnel** reverse proxy for the panel port (default `52778`) and use that address in the app; Cloudflare Access is recommended

## Development & build

Upstream binaries are not in the repo; put them back before building:

- `app/bin/sing-box`: official release (`linux-amd64` / `linux-arm64`, this project uses **1.14.11**) from [SagerNet/sing-box releases](https://github.com/SagerNet/sing-box/releases)
- `app/bin/libcronet.so`: cronet lib from the same release if needed

```bash
# 1. copy an arch dir to a temp dir and edit there
cp -a x86 /tmp/singbox-build

# 2. self-check (must pass)
./preflight.sh /tmp/singbox-build

# 3. signed build (fnpack 1.3.x)
cd /tmp/singbox-build && fnpack build

# 4. uninstall old → install new → verify
```

`preflight.sh` checks `__pycache__` / `.pyc`, runtime data, leftover comments, and IP/email/token leaks. The private word list lives outside the repo as `.private-patterns`, passed via `BARK_PATTERNS_FILE`.

> Version is fixed at `1.0.1`; no in-place upgrades — uninstall and reinstall instead.

## Runtime data

All under `TRIM_PKGVAR` (`/vol1/@appdata/com.singbox.server/`):

| File | Purpose |
| --- | --- |
| `cache.db` | sing-box cache |
| `sing-box.log` | sing-box log |
| `proxy.log` | proxy log |
| `info.log` | startup info |
| `ports.conf` | saved ports |
| `subscriptions.json` | subscription list |
| `backup/` | config backups (last 20) |
| `dashboard/` | dashboard copy (synced from app dir on start) |
| `.install-id` | per-install id (first-run notice) |

None of these are in the repo or package.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).

## Credits

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box): core
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard): official Web dashboard
- fnOS App Center for FPK spec and tools
