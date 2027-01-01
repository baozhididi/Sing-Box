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

[sing-box](https://github.com/SagerNet/sing-box) 是一個通用的代理平台。本專案把它做成 fnOS 的原生應用：

- **原生行程**：內建 sing-box 官方核心 `1.14.11`（x86 / ARM64 使用對應架構官方發行包），直接執行在 NAS 上，無需 Docker，隨應用啟動/停止
- **設定與訂閱管理頁**：應用入口；在瀏覽器中編輯設定、校驗、備份/還原、重載服務、匯入訂閱，無需 SSH
- **官方 Web 控制面板**：內建 sing-box 官方 Web 控制面板，已適配 fnOS 應用閘道路徑
- **安全加固**：SOCKS / 混合入站預設啟用隨機使用者名稱與密碼認證，API 設定隨機金鑰（閘道代理自動補齊鑑權），預設拒絕經代理存取本機回環位址
- **高清圖示**：應用中心與介面圖示統一為 1024×1024 高清版本，手機端顯示更清晰

## 介面預覽

> 介面預覽使用虛構的示範資料（網域、裝置名稱、金鑰與日誌均為範例）。
| 設定編輯 | 訂閱匯入 |
| --- | --- |
| ![設定編輯](assets/screenshot-manage.png) | ![訂閱匯入](assets/screenshot-subscriptions.png) |

| 關於 | 服務日誌 |
| --- | --- |
| ![關於](assets/screenshot-settings.png) | ![服務日誌](assets/screenshot-logs.png) |

| 夜間模式 | 手機端 |
| --- | --- |
| ![夜間模式](assets/screenshot-manage-dark.png) | ![手機端](assets/screenshot-mobile-manage.png) |

## 功能特色

**設定與訂閱管理頁**（應用入口）

- 線上編輯設定檔；儲存前自動執行 `sing-box check`，校驗不通過不會寫入
- 每次儲存自動備份（保留最近 20 份），支援一鍵還原
- 重載服務前確認；校驗或重載失敗自動回滾
- 訂閱清單：勾選即啟用，僅拉取已勾選的訂閱；支援編輯與刪除
- 訂閱解析支援 sing-box 原生 `outbounds`、Clash / Mihomo `proxies`、base64 節點清單，以及 ss / vmess / vless / trojan / hysteria2 / tuic / socks / http 連結（含 reality、ws、grpc、httpupgrade、obfs）
- 匯入產生：節點 + 按地區 `urltest` 分組 + `自動測速` 選擇器，包含國內直連、AI 網域分流與廣告封鎖規則

**官方 Web 控制面板**

- 內建 sing-box 官方 Web 控制面板，已適配 fnOS 應用閘道路徑
- 閘道代理會自動為面板請求補齊 API 鑑權，瀏覽器透過應用入口即可正常開啟面板
- 右下角懸浮「設定」按鈕可返回管理頁（僅在透過 fnOS 應用閘道存取時顯示）
- 手機 App 中的使用方式見「面板存取」

**安全與認證**

- 首次啟動自動產生 SOCKS / 混合入站的隨機使用者名稱密碼與隨機 API 金鑰，儲存在 `ports.conf`
- 舊設定升級時自動補齊入站認證與 API 金鑰（修改前自動備份）
- 預設路由拒絕存取回環位址（`localhost`、`127.0.0.0/8`、`::1/128`、`0.0.0.0/8`），防止區網裝置經代理存取 NAS 本機服務
- 管理頁入口僅管理員可見（`allUsers: false`）；代理認證資訊可在「關於」頁查看

**關於頁**

- Sing-Box 核心版本、更新說明、GitHub 連結
- 執行狀態、埠號、代理認證、設定/資料路徑、面板目錄
- `Cloudflare Tunnel` 存取說明按鈕

**其他**

- 日間 / 夜間外觀跟隨系統，行動裝置自適應
- 安裝精靈可設定 SOCKS / 混合代理 / 面板三個埠號，預設 `52333` / `52334` / `52778`
- 安裝 / 首次啟動發現核心缺失時自動拉取官方發行包（`app/fetch-core`），離線安裝不受影響

## 架構

```
瀏覽器 / fnOS App
      │  /app/singbox/*
      ▼
fnOS 閘道 (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py ── 剝離閘道前綴；/manage* 交給 manage.py，其餘轉發到 sing-box API
      │  127.0.0.1:52778 (API + dashboard)
      ▼
app/bin/sing-box ── 預設監聽 SOCKS 52333 / 混合 52334
```

- `/manage/*`：設定與訂閱管理頁，由 `manage.py` 提供（僅使用 Python 標準函式庫）
- `/dashboard/*`、`/daemon.StartedService/*`：sing-box 內建 `services/api`（gRPC-web 與官方 dashboard 靜態檔案）

## 目錄結構

```
.
├── x86/                    # x86_64 原始碼
├── arm/                    # ARM64 原始碼
├── assets/                 # README 圖片
├── fetch-deps.sh           # 下載 sing-box 官方核心（x86 / arm）
├── preflight.sh            # 建置前自我檢查腳本
├── CHANGELOG.md
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
└── README.ja.md            # 日本語
```

單一架構目錄（`x86/` 或 `arm/`）：

```
x86/（或 arm/）
├── manifest                # fnOS 應用清單（platform = x86 / arm）
├── ICON.PNG / ICON_256.PNG # 應用圖示（1024×1024 高清）
├── cmd/                    # 生命週期腳本與安裝 / 設定 / 升級回呼
├── wizard/                 # 安裝、升級與設定精靈（埠號）
├── config/                 # 權限與資源設定
└── app/
    ├── bin/                # sing-box 核心（不隨倉庫提供，見 fetch-deps.sh）
    ├── dashboard/          # 官方 sing-box-dashboard 靜態檔案
    ├── manage/             # 管理頁（設定、日誌、關於）
    ├── manage.py           # 管理介面（設定、訂閱、日誌、狀態）
    ├── proxy.py            # fnOS 閘道反向代理與本機路由
    ├── ruleset/            # 路由規則集
    ├── config.default.json # 預設設定範本
    └── ui/                 # 桌面入口資源
```

## 安裝

**手動安裝**：從 [Releases](https://github.com/baozhididi/Sing-Box/releases) 下載對應架構的安裝包（`singbox_1.0.1_x86.fpk` 或 `singbox_1.0.1_arm.fpk`），在 fnOS 應用中心 → 手動安裝。

1. 在精靈中設定三個埠號（預設 `52333` / `52334` / `52778`）
2. 安裝完成後開啟應用，進入「設定與訂閱」頁
3. 可點右上角「開啟面板」進入官方 Web 控制面板；代理認證資訊可在「關於」頁查看

## 設定

| 項目 | 預設 | 說明 |
| --- | --- | --- |
| SOCKS 埠號 | 52333 | socks5 入站；隨機使用者名稱密碼認證，可在「關於」頁查看 |
| 混合代理埠號 | 52334 | HTTP + SOCKS 同埠號；隨機使用者名稱密碼認證 |
| 面板 / API 埠號 | 52778 | 僅監聽 `127.0.0.1`，sing-box `services/api` + 官方面板，使用隨機金鑰 |
| 設定檔 | `/vol1/@appshare/sing-box/config.json` | 共享目錄 `sing-box` |
| 代理認證 | 首次啟動隨機產生 | 儲存在 `/vol1/@appdata/singbox/ports.conf` |

修改埠號：可透過應用設定「設定」或安裝精靈重新設定；應用啟動時會自動同步 `config.json` 中的入站與 `services/api` 埠號（修改前自動備份），並為舊設定補齊入站認證與 API 金鑰。

## 面板存取

- 官方面板可透過 fnOS 應用閘道在瀏覽器中開啟（閘道代理自動補齊 API 鑑權）
- fnOS 手機 App 的「中繼模式」只轉發應用入口，不轉發面板埠號及長連線請求，因此在手機 App 中直接存取會被拒絕
- 如需在手機 App 中使用面板，可透過 **Cloudflare Tunnel** 為面板埠號（預設 `52778`）設定反向代理，並在手機 App 的面板入口填入該位址；建議啟用 Cloudflare Access。完整步驟見設定頁「關於 → Cloudflare Tunnel」

## 資料位置

| 內容 | 路徑 |
| --- | --- |
| 設定檔 | `/vol1/@appshare/sing-box/config.json` |
| 應用資料（日誌、訂閱清單、設定備份、埠號與認證資訊等） | `/vol1/@appdata/singbox/` |
| 程式目錄 | `/vol1/@appcenter/singbox/` |
| 桌面存取入口 | `/app/singbox` |
| 代理埠號 | SOCKS `52333` / 混合 `52334` / 面板 `52778`（精靈可改） |

路徑與埠號也可在應用「關於」頁查看。

## 開發與建置

倉庫不包含上游二進位，新環境先一鍵準備依賴：

```bash
# 1. 從 sing-box 官方 Release 拉取 x86 / arm 核心（預設 1.14.11）
#    寫入 x86/app/bin、arm/app/bin：sing-box、libcronet.so、LICENSE
bash fetch-deps.sh          # 可指定版本：SING_BOX_VERSION=1.14.11 bash fetch-deps.sh

# 2. 複製對應架構目錄到暫存工作目錄
cp -a x86 /tmp/singbox-build-x86
cp -a arm /tmp/singbox-build-arm

# 3. 執行建置前自我檢查
./preflight.sh /tmp/singbox-build-x86
./preflight.sh /tmp/singbox-build-arm

# 4. 使用 fnpack 建置（簽章憑證依 fnpack 設定）
cd /tmp/singbox-build-x86 && fnpack build
cd /tmp/singbox-build-arm && fnpack build

# 產物命名：singbox_1.0.1_x86.fpk / singbox_1.0.1_arm.fpk
```

`fetch-deps.sh` 已有核心時自動跳過，直連失敗會嘗試 `SING_BOX_DL_PROXY` 或 docker0 閘道代理。安裝側也有兜底：`app/fetch-core` 會在安裝/首次啟動發現核心缺失時自動拉取官方發行包，包內自帶核心時不會觸發，離線安裝不受影響。

同時提供 `x86_64` 與 `ARM64` 兩種架構（`manifest` 中 `platform = x86 / arm`）。`preflight.sh` 檢查 `__pycache__` / `.pyc`、執行資料、殘留註解，以及個人資訊詞表（詞表放在倉庫外的 `.private-patterns`，可用 `SB_PATTERNS_FILE` 指定，不進倉庫），並偵測 IP / 信箱 / token 類敏感字串。

## 更新日誌

見 [CHANGELOG.md](CHANGELOG.md)。

## 致謝與聲明

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：代理核心
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：官方 Web 控制面板
- sing-box 核心、dashboard 及相關商標歸各自作者所有；本專案為第三方 fnOS 原生打包與自研管理頁，與上游作者無隸屬關係
- 專案倉庫：[github.com/baozhididi/Sing-Box](https://github.com/baozhididi/Sing-Box)
