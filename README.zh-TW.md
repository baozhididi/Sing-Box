<p align="center">
  <img src="assets/icon.png" width="128" alt="Sing-Box">
</p>

<h1 align="center">Sing-Box</h1>

<p align="center">飛牛 fnOS 原生應用 Sing-Box · 代理伺服器 + 設定/訂閱管理頁 + 官方 Web 控制面板</p>

<p align="center">
  <img src="https://img.shields.io/badge/fnOS-App-0ea5e9?style=flat-square" alt="fnOS">
  <img src="https://img.shields.io/badge/platform-x86__64%20%7C%20ARM64-22c55e?style=flat-square" alt="platform">
  <img src="https://img.shields.io/badge/version-1.0.1-34d399?style=flat-square" alt="version">
  <img src="https://img.shields.io/badge/runtime-native%20process-8b5cf6?style=flat-square" alt="runtime">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <b>繁體中文</b> · <a href="README.ja.md">日本語</a>
</p>

## 這是什麼

[sing-box](https://github.com/SagerNet/sing-box) 是通用代理平台。本專案把它做成 fnOS 的原生應用：

- **原生程序**：sing-box 直接跑在 NAS 上，沒有 Docker 層，隨應用啟動/停止
- **管理頁**：線上編輯設定、校驗、備份/還原、重載服務、匯入訂閱，不用 SSH
- **官方面板**：內建 sing-box 官方 Web 控制面板（已針對 fnOS 閘道適配），桌面與手機瀏覽器皆可使用
- **嚮導安裝**：安裝時自訂連接埠

## 功能特性

- 設定檔編輯，儲存前自動執行 `sing-box check`，不通過不落地
- 每次儲存自動備份（保留最近 20 份），可一鍵還原
- 重載服務：置中確認對話框，失敗自動回滾
- 訂閱列表：勾選 = 啟用，只拉取勾選項；可編輯 / 刪除
- 支援格式：sing-box `outbounds`、Clash / Mihomo `proxies`、base64 節點列表、ss / vmess / vless / trojan / hysteria2 / tuic / socks / http 連結（含 reality、ws、grpc、httpupgrade、obfs）
- 匯入生成：節點 + `auto`（urltest）+ `proxy`（selector）+ `direct`
- 官方 dashboard 右下角有懸浮「設定」按鈕返回管理頁（僅 fnOS 應用閘道路徑顯示）
- 面板存取說明：手機 App 中繼模式不轉發面板埠；如需在手機 App 使用面板，可透過 Cloudflare Tunnel 反向代理面板埠並在 App 入口填入該地址，詳見「關於 → Cloudflare Tunnel」

## 連接埠

| 項 | 預設 | 說明 |
| --- | --- | --- |
| SOCKS | 52333 | socks5 入站 |
| 混合 | 52334 | HTTP + SOCKS 同埠 |
| 面板 / API | 52778 | 僅 `127.0.0.1`，sing-box `services/api` + dashboard |

## 目錄結構

```
.
├── x86/                    # x86_64 原始碼
├── arm/                    # ARM64 原始碼
├── preflight.sh            # 建置前自檢腳本
├── assets/                 # README 用圖
├── CHANGELOG.md
└── README.md
```

## 安裝

從 [Releases](https://github.com/baozhididi/Sing-Box/releases) 下載對應架構 `.fpk`，在 fnOS 應用中心手動安裝，嚮導填埠號。

## 開發與建置

倉庫不包含上游二進位，建置前需準備：

- `app/bin/sing-box`：sing-box 官方 release（**1.14.11**）
- `app/bin/libcronet.so`：同 release 的 cronet 庫

```bash
cp -a x86 /tmp/singbox-build
./preflight.sh /tmp/singbox-build
cd /tmp/singbox-build && fnpack build
```

## 運行資料

都在 `TRIM_PKGVAR`（`/vol1/@appdata/singbox/`）：`cache.db`、`sing-box.log`、`ports.conf`、`subscriptions.json`、`backup/`、`dashboard/`、`.install-id`。

## 更新日誌

見 [CHANGELOG.md](CHANGELOG.md)。
