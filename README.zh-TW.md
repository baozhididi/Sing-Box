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

[sing-box](https://github.com/SagerNet/sing-box) 是通用代理平台。本專案將它封裝為 fnOS 原生應用：

- **原生程序**：sing-box 直接執行於 NAS，無須 Docker，隨應用啟動/停止
- **管理頁**：在瀏覽器中編輯設定、校驗、備份/還原、重載服務與匯入訂閱，無須 SSH
- **官方面板**：內建 sing-box 官方 Web 控制面板，已適配 fnOS 應用閘道
- **嚮導安裝**：安裝時可自訂連接埠，安裝完成即可使用

## 功能特性

**設定與訂閱管理頁**（應用入口）

- 線上編輯設定檔；儲存前自動執行 `sing-box check`，校驗不通過不會寫入
- 每次儲存自動備份（保留最近 20 份），支援一鍵還原
- 重載服務前確認；校驗或重載失敗時自動回滾
- 訂閱列表：勾選即啟用，僅拉取已勾選的訂閱；可個別編輯或刪除
- 訂閱解析支援 sing-box 原生 `outbounds`、Clash / Mihomo `proxies`、base64 節點列表，以及 ss / vmess / vless / trojan / hysteria2 / tuic / socks / http 連結（含 reality、ws、grpc、httpupgrade、obfs）
- 匯入生成：節點 + 依地區建立的 `urltest` 分組 + `自动测速` 選擇器，包含國內直連、AI 網域分流與廣告封鎖規則

**官方 Web 控制面板**

- 內建 sing-box 官方 Web 控制面板，已適配 fnOS 應用閘道路徑
- 右下角懸浮「設定」按鈕可返回管理頁（僅透過 fnOS 應用閘道存取時顯示）
- 可透過瀏覽器存取；手機 App 中的使用方式見「面板存取」

**關於頁**

- Sing-Box 核心版本與更新說明、GitHub 連結
- 執行狀態、連接埠、設定/資料路徑、面板目錄
- `Cloudflare Tunnel` 存取說明按鈕

**其他**

- 日間 / 夜間外觀跟隨系統
- 行動裝置自適應
- 安裝嚮導可設定 SOCKS / 混合代理 / 面板三個連接埠，預設 `52333` / `52334` / `52778`

## 架構

```
瀏覽器 / fnOS App
      │  /app/singbox/*
      ▼
fnOS 閘道 (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py ── 移除閘道前綴；/manage* 交由 manage.py，其餘轉發至 sing-box API
      │  127.0.0.1:52778（API + dashboard）
      ▼
app/bin/sing-box ── 預設 SOCKS 52333 / 混合 52334
```

- `/manage/*`：設定與訂閱管理頁，由 `manage.py` 提供（僅使用 Python 標準庫）
- `/dashboard/*`、`/daemon.StartedService/*`：轉發至 sing-box 內建 `services/api`（gRPC-web 與官方 dashboard 靜態檔案）

## 目錄結構

```
.
├── x86/                    # x86_64 原始碼
├── arm/                    # ARM64 原始碼
├── preflight.sh            # 建置前自檢腳本
├── assets/                 # README 圖片
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
├── README.ja.md            # 日本語
└── CHANGELOG.md
```

單一架構目錄（`x86/` 或 `arm/`）：

```
x86/
├── manifest                # fnOS 應用清單
├── ICON.PNG / ICON_256.PNG # 圖示
├── cmd/                    # 生命週期及安裝/設定/升級回呼腳本
├── wizard/                 # 安裝、升級與設定嚮導（連接埠）
├── config/                 # 權限與資源設定
└── app/
    ├── bin/                # sing-box 二進位檔（不隨倉庫提供，見「開發與建置」）
    ├── dashboard/          # 官方 sing-box-dashboard 靜態檔案
    ├── manage/             # 管理頁（設定、日誌、關於）
    ├── manage.py           # 管理介面（設定、訂閱、日誌、狀態）
    ├── proxy.py            # fnOS 閘道反向代理與本機路由
    ├── ruleset/            # 路由規則集
    ├── config.default.json # 預設設定範本
    └── ui/                 # 桌面入口資源
```

## 安裝

**手動安裝**：從 [Releases](https://github.com/baozhididi/Sing-Box/releases) 下載對應架構（`x86` / `arm`）的 `.fpk`。

1. fnOS 應用中心 → 手動安裝，選擇 `.fpk`
2. 在嚮導中設定三個連接埠（預設 `52333` / `52334` / `52778`）
3. 安裝完成後開啟應用，進入「設定與訂閱」頁

## 設定

| 項目 | 預設 | 說明 |
| --- | --- | --- |
| SOCKS 連接埠 | 52333 | socks5 入站 |
| 混合代理連接埠 | 52334 | HTTP + SOCKS 同連接埠 |
| 面板 / API 連接埠 | 52778 | 僅 `127.0.0.1`，sing-box `services/api` + 官方面板 |
| 設定檔 | `/vol1/@appshare/sing-box/config.json` | 共享目錄 `sing-box` |

修改連接埠：可透過應用設定「設定」或安裝嚮導重新設定；應用啟動時會自動同步 `config.json` 中的入站與 `services/api` 連接埠（修改前自動備份）。

## 面板存取

- 官方面板可透過 fnOS 應用閘道在瀏覽器中開啟
- fnOS 手機 App 的「中繼模式」只轉發應用入口，不轉發面板連接埠及長連線請求，因此在手機 App 中直接存取會被拒絕
- 如需在手機 App 中使用面板，可透過 Cloudflare Tunnel 為面板連接埠（預設 `52778`）設定反向代理，並在手機 App 的面板入口填入該位址。建議為該位址啟用 Cloudflare Access；完整步驟見設定頁「關於 → Cloudflare Tunnel」

## 開發與建置

倉庫不包含上游二進位檔，建置前需準備：

- `app/bin/sing-box`：sing-box 官方 release（`linux-amd64` / `linux-arm64`，本版本使用 **1.14.11**），來自 [SagerNet/sing-box releases](https://github.com/SagerNet/sing-box/releases)
- `app/bin/libcronet.so`：同 release 的 cronet 函式庫（如需）

```bash
# 1. 複製一個架構目錄到暫存工作目錄
cp -a x86 /tmp/singbox-build

# 2. 執行建置前檢查
./preflight.sh /tmp/singbox-build

# 3. 使用 fnpack 1.3.4 建置（簽章憑證依 fnpack 說明設定）
cd /tmp/singbox-build && fnpack build

# 4. 在測試環境安裝新套件並驗證頁面
```

## 資料位置

| 內容 | 路徑 |
| --- | --- |
| 設定檔 | `/vol1/@appshare/sing-box/config.json` |
| 應用資料（日誌、訂閱列表、設定備份等） | `/vol1/@appdata/singbox/` |

路徑也可在應用「關於」頁查看。

## 更新日誌

見 [CHANGELOG.md](CHANGELOG.md)。

## 致謝

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：代理核心
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：官方 Web 控制面板
