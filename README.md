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

- **原生进程**：sing-box 直接跑在 NAS 上，没有 Docker 层，随应用启动/停止
- **管理页**：编辑配置、校验、备份/恢复、重载服务，导入订阅都在网页里点，不用 SSH 改文件
- **官方面板**：内置 sing-box 官方 Web 控制面板（原样打包），手机浏览器也能用
- **向导安装**：装的时候自己定端口，装完即用

## 功能特性

**配置与订阅管理页**（应用入口）

- 配置文件在线编辑，保存前自动跑 `sing-box check`，不通过不落盘
- 每次保存自动备份（保留最近 20 份），可一键恢复
- 重载服务：居中确认弹窗，重载失败自动回滚
- 订阅列表：勾选框 = 启用，拉取只拉勾选的；每条可编辑 / 删除
- 订阅解析支持：sing-box 原生 `outbounds`、Clash / Mihomo `proxies`、base64 节点列表、ss / vmess / vless / trojan / hysteria2 / tuic / socks / http 链接（含 reality、ws、grpc、httpupgrade、obfs）
- 导入生成：节点 + `auto`（urltest）+ `proxy`（selector）+ `direct`，`route.final = proxy`

**官方 Web 控制面板**

- 官方 dashboard 原样内置，右下角有一个悬浮的「配置」按钮返回管理页（仅在 fnOS 应用网关路径下显示）
- 访问方式说明：手机 App 的「中继模式」只转发应用入口，不转发面板端口，直接访问会被拒绝连接；解决办法是用 Cloudflare Tunnel 把面板端口（默认 `52778`）反代出来，在 App 里填那个地址。首次打开管理页会弹出提示，设置页「关于」里也有完整步骤
- 首次打开的提示弹窗按「每次安装」只弹一次

**关于页**

- 当前 Sing-Box 内核版本、更新说明、GitHub 仓库入口
- 运行状态、端口、配置/数据路径、面板目录
- `Cloudflare Tunnel` 访问说明按钮

**其它**

- 日间 / 夜间自动跟随系统
- 移动端自适应
- 安装向导三个端口（SOCKS / 混合代理 / 面板）都可改，默认 `52333` / `52334` / `52778`

## 架构

```
浏览器 / fnOS App
      │  /app/com-singbox-server/*
      ▼
fnOS 网关 (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py  ── 剥前缀，本地 /manage* 交给 manage.py，其余转发给 sing-box
      │  127.0.0.1:52333 socks / 52334 mixed / 52778 api+dashboard
      ▼
app/bin/sing-box ── experimental.cache_file（cache.db）
```

- `/manage/*`：管理页（配置编辑、订阅导入、日志、关于），本地 Python 标准库实现
- `/dashboard/*`、`/daemon.StartedService/*`：sing-box 内置 `services/api`（gRPC-web + 官方面板静态页）

## 目录结构

```
.
├── x86/                    # x86_64 源码（manifest + cmd + wizard + app + 图标）
├── arm/                    # ARM64 源码（与 x86 同步，仅 platform 与二进制不同）
├── preflight.sh            # 构建前自检脚本
├── assets/                 # README 用图
├── CHANGELOG.md
└── README.md
```

单个架构目录（`x86/` 或 `arm/`）：

```
x86/
├── manifest                # fnOS 应用清单（版本、端口、维护者）
├── ICON.PNG / ICON_256.PNG # 桌面图标
├── cmd/                    # 生命周期脚本：start/stop/status
├── wizard/                 # 安装向导（端口）
├── config/                 # 权限与资源配置
└── app/
    ├── bin/                # 上游 sing-box 二进制（不入库，见下）
    ├── dashboard/          # 官方 sing-box-dashboard 构建产物
    ├── manage/             # 管理页（index / logs / settings + common.js + styles.css）
    ├── manage.py           # 管理接口（配置、订阅、日志、状态）
    ├── proxy.py            # 网关前缀反代 + 本地路由
    ├── config.default.json # 默认配置模板
    └── ui/                 # 桌面 UI 资源
```

## 安装

**应用中心**：上架后直接搜索「Sing-Box」安装。

**手动安装**：从 [Releases](https://github.com/baozhididi/Sing-Box/releases) 下载对应架构（`x86` / `arm`）的 `.fpk`。

1. fnOS 应用中心 → 手动安装，选择 `.fpk`
2. 向导填三个端口（默认 `52333` / `52334` / `52778`）
3. 装完打开应用，进入「配置与订阅」页

## 配置

| 项 | 默认 | 说明 |
| --- | --- | --- |
| SOCKS 端口 | 52333 | socks5 入站 |
| 混合代理端口 | 52334 | HTTP + SOCKS 同端口 |
| 面板 / API 端口 | 52778 | 仅 `127.0.0.1`，sing-box `services/api` + 官方面板 |
| 配置文件 | `/vol1/@appshare/sing-box/config.json` | 共享目录 `sing-box` |

改端口：重新走一遍安装/配置向导；启动时 `manage.py sync-ports` 会把 `config.json` 里的入站与 `services/api` 端口对齐（改前自动备份）。

## 面板访问说明（重要）

- 原生面板（官方 dashboard）通过 fnOS 应用入口在**浏览器 Web 页面**里打开是正常的
- 手机 App 的**中继模式**不转发面板端口，直接访问会被拒绝连接 —— 这是通道限制，不是故障
- 当前方案：用 **Cloudflare Tunnel** 为面板端口（默认 `52778`）配置一条反向代理地址，在 App 的面板入口填这个地址即可；建议给该地址加 Cloudflare Access 校验

## 开发与构建

上游二进制不入库，构建前先放回去：

- `app/bin/sing-box`：sing-box 官方 release（`linux-amd64` / `linux-arm64`，本项目用 **1.14.11**），来自 [SagerNet/sing-box releases](https://github.com/SagerNet/sing-box/releases)
- `app/bin/libcronet.so`：同 release 里的 cronet 库（如需）

```bash
# 1. 复制一个架构目录到临时目录，在副本里改，不要直接改基线
cp -a x86 /tmp/singbox-build

# 2. 自检（必须通过）
./preflight.sh /tmp/singbox-build

# 3. 签名打包（fnpack 1.3.x）
cd /tmp/singbox-build && fnpack build

# 4. 卸载旧版 → 安装新版 → 打开面板验证
```

`preflight.sh` 检查：`__pycache__` / `.pyc`、运行数据（`cache.db`、`ports.conf`、各种日志、pid、socket 等）、残留注释，以及 IP / 邮箱 / token 类敏感串；个人信息词表放在仓库外的 `.private-patterns`，用 `BARK_PATTERNS_FILE` 指定，不进仓库。

> 版本号固定 `1.0.1`，不走升级，改代码就卸载重装（个人用法）。

## 运行时数据

都在 `TRIM_PKGVAR`（`/vol1/@appdata/com.singbox.server/`）：

| 文件 | 用途 |
| --- | --- |
| `cache.db` | sing-box 缓存 |
| `sing-box.log` | sing-box 日志 |
| `proxy.log` | 代理/网关日志 |
| `info.log` | 启动信息 |
| `ports.conf` | 保存的端口 |
| `subscriptions.json` | 订阅列表 |
| `backup/` | 配置备份（最近 20 份） |
| `dashboard/` | 面板静态文件副本（启动时从应用目录同步） |
| `.install-id` | 本次安装的唯一 id（用于首次提示弹窗只弹一次） |

源码和仓库里不会包含这些数据。

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)。

## 致谢

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：代理内核
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：官方 Web 控制面板
- fnOS 应用中心提供的 FPK 规范与打包工具
