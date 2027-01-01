<p align="center">
  <img src="assets/icon.png" width="128" alt="Sing-Box">
</p>

<h1 align="center">Sing-Box</h1>

<p align="center">飞牛 fnOS 原生应用 Sing-Box · 代理服务端 + 配置/订阅管理页 + 官方 Web 控制面板</p>

<p align="center">
  <img src="https://img.shields.io/badge/fnOS-App-0ea5e9?style=flat-square" alt="fnOS">
  <img src="https://img.shields.io/badge/platform-x86__64%20%7C%20ARM64-22c55e?style=flat-square" alt="platform">
  <img src="https://img.shields.io/badge/version-1.0.1-34d399?style=flat-square" alt="version">
  <img src="https://img.shields.io/badge/runtime-native%20process-8b5cf6?style=flat-square" alt="runtime">
</p>

<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.ja.md">日本語</a>
</p>

## 这是什么

[sing-box](https://github.com/SagerNet/sing-box) 是一个通用的代理平台。本项目把它做成了 fnOS 的原生应用：

- **原生进程**：内置 sing-box 官方内核 `1.14.11`（x86 / ARM64 使用对应架构官方发行包），直接运行在 NAS 上，无需 Docker，随应用启动/停止
- **配置与订阅管理页**：应用入口；在浏览器中编辑配置、校验、备份/恢复、重载服务、导入订阅，无需 SSH
- **官方 Web 控制面板**：内置 sing-box 官方 Web 控制面板，已适配 fnOS 应用网关路径
- **安全加固**：SOCKS / 混合入站默认启用随机用户名密码认证，API 设置随机密钥（网关代理自动补齐鉴权），默认拒绝经代理访问本机回环地址
- **高清图标**：应用中心与界面图标统一为 1024×1024 高清版本，手机端显示更清晰

## 界面预览

> 界面预览使用虚构的演示数据（域名、设备名、密钥与日志均为示例）。
| 配置编辑 | 订阅导入 |
| --- | --- |
| ![配置编辑](assets/screenshot-manage.png) | ![订阅导入](assets/screenshot-subscriptions.png) |

| 关于 | 服务日志 |
| --- | --- |
| ![关于](assets/screenshot-settings.png) | ![服务日志](assets/screenshot-logs.png) |

| 夜间模式 | 手机端 |
| --- | --- |
| ![夜间模式](assets/screenshot-manage-dark.png) | ![手机端](assets/screenshot-mobile-manage.png) |

## 功能特性

**配置与订阅管理页**（应用入口）

- 在线编辑配置文件；保存前自动执行 `sing-box check`，校验不通过不会写入
- 每次保存自动备份（保留最近 20 份），支持一键恢复
- 重载服务前确认；校验或重载失败自动回滚
- 订阅列表：勾选即启用，仅拉取已勾选的订阅；支持编辑和删除
- 订阅解析支持 sing-box 原生 `outbounds`、Clash / Mihomo `proxies`、base64 节点列表，以及 ss / vmess / vless / trojan / hysteria2 / tuic / socks / http 链接（含 reality、ws、grpc、httpupgrade、obfs）
- 导入生成：节点 + 按地区 `urltest` 分组 + `自动测速` 选择器，包含国内直连、AI 域名分流与广告拦截规则

**官方 Web 控制面板**

- 内置 sing-box 官方 Web 控制面板，已适配 fnOS 应用网关路径
- 网关代理会自动为面板请求补齐 API 鉴权，浏览器通过应用入口即可正常打开面板
- 右下角悬浮「配置」按钮可返回管理页（仅在通过 fnOS 应用网关访问时显示）
- 手机 App 中的使用方式见「面板访问」

**安全与认证**

- 首次启动自动生成 SOCKS / 混合入站的随机用户名密码与随机 API 密钥，保存在 `ports.conf`
- 旧配置升级时自动补齐入站认证与 API 密钥（修改前自动备份）
- 默认路由拒绝访问回环地址（`localhost`、`127.0.0.0/8`、`::1/128`、`0.0.0.0/8`），防止局域网设备经代理访问 NAS 本机服务
- 管理页入口仅管理员可见（`allUsers: false`）；代理认证信息可在「关于」页查看

**关于页**

- Sing-Box 内核版本、更新说明、GitHub 链接
- 运行状态、端口、代理认证、配置/数据路径、面板目录
- `Cloudflare Tunnel` 访问说明按钮

**其它**

- 日间 / 夜间外观跟随系统，移动端自适应
- 安装向导可设置 SOCKS / 混合代理 / 面板三个端口，默认 `52333` / `52334` / `52778`
- 安装 / 首启发现内核缺失时自动拉取官方发行包（`app/fetch-core`），离线安装不受影响

## 架构

```
浏览器 / fnOS App
      │  /app/singbox/*
      ▼
fnOS 网关 (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py ── 剥离网关前缀；/manage* 交给 manage.py，其余转发到 sing-box API
      │  127.0.0.1:52778 (API + dashboard)
      ▼
app/bin/sing-box ── 默认监听 SOCKS 52333 / 混合 52334
```

- `/manage/*`：配置与订阅管理页，由 `manage.py` 提供（仅使用 Python 标准库）
- `/dashboard/*`、`/daemon.StartedService/*`：sing-box 内置 `services/api`（gRPC-web 与官方 dashboard 静态文件）

## 目录结构

```
.
├── x86/                    # x86_64 源码
├── arm/                    # ARM64 源码
├── assets/                 # README 图片
├── fetch-deps.sh           # 下载 sing-box 官方内核（x86 / arm）
├── preflight.sh            # 构建前自检脚本
├── CHANGELOG.md
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
└── README.ja.md            # 日本語
```

单个架构目录（`x86/` 或 `arm/`）：

```
x86/（或 arm/）
├── manifest                # fnOS 应用清单（platform = x86 / arm）
├── ICON.PNG / ICON_256.PNG # 应用图标（1024×1024 高清）
├── cmd/                    # 生命周期脚本与安装 / 配置 / 升级回调
├── wizard/                 # 安装、升级与配置向导（端口）
├── config/                 # 权限与资源配置
└── app/
    ├── bin/                # sing-box 内核（不随仓库提供，见 fetch-deps.sh）
    ├── dashboard/          # 官方 sing-box-dashboard 静态文件
    ├── manage/             # 管理页（配置、日志、关于）
    ├── manage.py           # 管理接口（配置、订阅、日志、状态）
    ├── proxy.py            # fnOS 网关反向代理与本地路由
    ├── ruleset/            # 路由规则集
    ├── config.default.json # 默认配置模板
    └── ui/                 # 桌面入口资源
```

## 安装

**手动安装**：从 [Releases](https://github.com/baozhididi/Sing-Box/releases) 下载对应架构的安装包（`singbox_1.0.1_x86.fpk` 或 `singbox_1.0.1_arm.fpk`），在 fnOS 应用中心 → 手动安装。

1. 在向导中设置三个端口（默认 `52333` / `52334` / `52778`）
2. 安装完成后打开应用，进入「配置与订阅」页
3. 可点右上角「打开面板」进入官方 Web 控制面板；代理认证信息可在「关于」页查看

## 配置

| 项 | 默认 | 说明 |
| --- | --- | --- |
| SOCKS 端口 | 52333 | socks5 入站；随机用户名密码认证，可在「关于」页查看 |
| 混合代理端口 | 52334 | HTTP + SOCKS 同端口；随机用户名密码认证 |
| 面板 / API 端口 | 52778 | 仅监听 `127.0.0.1`，sing-box `services/api` + 官方面板，使用随机密钥 |
| 配置文件 | `/vol1/@appshare/sing-box/config.json` | 共享目录 `sing-box` |
| 代理认证 | 首次启动随机生成 | 保存在 `/vol1/@appdata/singbox/ports.conf` |

修改端口：可通过应用设置「配置」或安装向导重新设置；应用启动时会自动同步 `config.json` 中的入站与 `services/api` 端口（修改前自动备份），并为旧配置补齐入站认证与 API 密钥。

## 面板访问

- 官方面板可通过 fnOS 应用网关在浏览器中打开（网关代理自动补齐 API 鉴权）
- fnOS 手机 App 的「中继模式」只转发应用入口，不转发面板端口及长连接请求，因此在手机 App 中直接访问会被拒绝
- 如需在手机 App 中使用面板，可通过 **Cloudflare Tunnel** 为面板端口（默认 `52778`）配置反向代理，并在手机 App 的面板入口填入该地址；建议启用 Cloudflare Access。完整步骤见设置页「关于 → Cloudflare Tunnel」

## 数据位置

| 内容 | 路径 |
| --- | --- |
| 配置文件 | `/vol1/@appshare/sing-box/config.json` |
| 应用数据（日志、订阅列表、配置备份、端口与认证信息等） | `/vol1/@appdata/singbox/` |
| 程序目录 | `/vol1/@appcenter/singbox/` |
| 桌面访问入口 | `/app/singbox` |
| 代理端口 | SOCKS `52333` / 混合 `52334` / 面板 `52778`（向导可改） |

路径与端口也可在应用「关于」页查看。

## 开发与构建

仓库不包含上游二进制，新环境先一键准备依赖：

```bash
# 1. 从 sing-box 官方 Release 拉取 x86 / arm 内核（默认 1.14.11）
#    写入 x86/app/bin、arm/app/bin：sing-box、libcronet.so、LICENSE
bash fetch-deps.sh          # 可指定版本：SING_BOX_VERSION=1.14.11 bash fetch-deps.sh

# 2. 复制对应架构目录到临时工作目录
cp -a x86 /tmp/singbox-build-x86
cp -a arm /tmp/singbox-build-arm

# 3. 运行构建前自检
./preflight.sh /tmp/singbox-build-x86
./preflight.sh /tmp/singbox-build-arm

# 4. 使用 fnpack 构建（签名证书按 fnpack 配置）
cd /tmp/singbox-build-x86 && fnpack build
cd /tmp/singbox-build-arm && fnpack build

# 产物命名：singbox_1.0.1_x86.fpk / singbox_1.0.1_arm.fpk
```

`fetch-deps.sh` 已有内核时自动跳过，直连失败会尝试 `SING_BOX_DL_PROXY` 或 docker0 网关代理。安装侧也有兜底：`app/fetch-core` 会在安装/首启发现内核缺失时自动拉取官方发行包，包内自带内核时不会触发，离线安装不受影响。

同时提供 `x86_64` 与 `ARM64` 两种架构（`manifest` 中 `platform = x86 / arm`）。`preflight.sh` 检查 `__pycache__` / `.pyc`、运行数据、残留注释，以及个人信息词表（词表放在仓库外的 `.private-patterns`，可用 `SB_PATTERNS_FILE` 指定，不进仓库），并检测 IP / 邮箱 / token 类敏感串。

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)。

## 致谢与声明

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：代理内核
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：官方 Web 控制面板
- sing-box 内核、dashboard 及相关商标归各自作者所有；本项目为第三方 fnOS 原生打包与自研管理页，与上游作者无隶属关系
- 项目仓库：[github.com/baozhididi/Sing-Box](https://github.com/baozhididi/Sing-Box)
