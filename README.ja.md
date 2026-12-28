<p align="center">
  <img src="assets/icon.png" width="128" alt="Sing-Box">
</p>

<h1 align="center">Sing-Box</h1>

<p align="center">飛牛 fnOS ネイティブアプリ Sing-Box · プロキシサーバー + 設定/購読管理ページ + 公式 Web ダッシュボード</p>

<p align="center">
  <img src="https://img.shields.io/badge/fnOS-App-0ea5e9?style=flat-square" alt="fnOS">
  <img src="https://img.shields.io/badge/platform-x86__64%20%7C%20ARM64-22c55e?style=flat-square" alt="platform">
  <img src="https://img.shields.io/badge/version-1.0.1-34d399?style=flat-square" alt="version">
  <img src="https://img.shields.io/badge/runtime-native%20process-8b5cf6?style=flat-square" alt="runtime">
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.en.md">English</a> · <a href="README.zh-TW.md">繁體中文</a> · <b>日本語</b>
</p>

## これは何か

[sing-box](https://github.com/SagerNet/sing-box) は汎用プロキシプラットフォームです。本プロジェクトはそれを fnOS のネイティブアプリにしたものです。

- **ネイティブプロセス**：sing-box は NAS 上で直接動作し、Docker は不要。アプリと共に起動/停止
- **管理ページ**：ブラウザで設定の編集、検証、バックアップ/復元、リロード、購読のインポートが可能。SSH 不要
- **公式ダッシュボード**：sing-box 公式 Web ダッシュボードを同梱し、fnOS アプリゲートウェイ向けに調整
- **ウィザードインストール**：インストール時にポートを設定でき、すぐに使い始められる

## 機能

**設定・購読管理ページ**（アプリのエントリーページ）

- 設定ファイルをオンラインで編集。保存前に `sing-box check` を実行し、検証に失敗した場合は書き込まない
- 保存ごとに自動バックアップ（直近 20 件を保持）、ワンクリック復元
- リロード前に確認。検証またはリロードに失敗した場合は自動ロールバック
- 購読リスト：チェックボックスで有効/無効を切り替え、有効なもののみ取得。項目ごとに編集・削除が可能
- 対応形式：sing-box ネイティブ `outbounds`、Clash / Mihomo `proxies`、base64 ノードリスト、ss / vmess / vless / trojan / hysteria2 / tuic / socks / http リンク（reality、ws、grpc、httpupgrade、obfs を含む）
- インポートで生成される構成：ノード + 地域別 `urltest` グループ + `自动测速`（自動選択）セレクター。中国国内の直接接続、AI ドメインの振り分け、広告ブロックを含む

**公式 Web ダッシュボード**

- sing-box 公式 Web ダッシュボードを同梱し、fnOS アプリゲートウェイのパスに対応
- 右下のフローティング「配置」ボタンで管理ページに戻れる（fnOS アプリゲートウェイ経由時のみ表示）
- ブラウザから利用可能。モバイルアプリでの利用方法は「パネルへのアクセス」を参照

**情報ページ**

- Sing-Box コアのバージョン、リリースノート、GitHub リンク
- 実行状態、ポート、設定/データのパス、ダッシュボードのディレクトリ
- `Cloudflare Tunnel` アクセス案内ボタン

**その他**

- ライト/ダークテーマはシステム設定に追従
- モバイル向けレスポンシブ対応
- インストールウィザードで SOCKS / 混合 / パネルの 3 ポートを設定可能（既定値 `52333` / `52334` / `52778`）

## アーキテクチャ

```
ブラウザ / fnOS アプリ
      │  /app/singbox/*
      ▼
fnOS ゲートウェイ (trim_http_cgi)
      │  Unix ソケット
      ▼
app/proxy.py  ── ゲートウェイの接頭辞を除去。/manage* は manage.py へ、その他は sing-box API へ転送
      │  127.0.0.1:52778（API + dashboard）
      ▼
app/bin/sing-box  ── SOCKS 52333 / 混合 52334（既定）
```

- `/manage/*`：設定・購読管理ページ。`manage.py` が提供（Python 標準ライブラリのみ使用）
- `/dashboard/*`、`/daemon.StartedService/*`：sing-box 内蔵 `services/api`（gRPC-web と公式 dashboard の静的ファイル）

## ディレクトリ構成

```
.
├── x86/                    # x86_64 ソース
├── arm/                    # ARM64 ソース
├── preflight.sh            # ビルド前チェックスクリプト
├── assets/                 # README 用画像
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
├── README.ja.md            # 日本語
└── CHANGELOG.md
```

アーキテクチャごとのディレクトリ（`x86/` または `arm/`）：

```
x86/
├── manifest                # fnOS アプリマニフェスト
├── ICON.PNG / ICON_256.PNG # アイコン
├── cmd/                    # ライフサイクルおよびインストール/設定/アップグレード用コールバック
├── wizard/                 # インストール/アップグレード/設定ウィザード（ポート）
├── config/                 # 権限とリソース設定
└── app/
    ├── bin/                # sing-box バイナリ（リポジトリには含まれません。「開発とビルド」を参照）
    ├── dashboard/          # 公式 sing-box-dashboard の静的ファイル
    ├── manage/             # 管理ページ（設定、ログ、情報）
    ├── manage.py           # 管理 API（設定、購読、ログ、状態）
    ├── proxy.py            # fnOS ゲートウェイのリバースプロキシとローカルルーティング
    ├── ruleset/            # ルーティングルールセット
    ├── config.default.json # 既定の設定テンプレート
    └── ui/                 # デスクトップエントリ用リソース
```

## インストール

**手動インストール**：[Releases](https://github.com/baozhididi/Sing-Box/releases) からアーキテクチャに合う `.fpk` をダウンロードします。

1. fnOS アプリセンター → 手動インストール → `.fpk` を選択
2. ウィザードで 3 つのポートを設定（既定値 `52333` / `52334` / `52778`）
3. インストール後にアプリを開き、「設定と購読」ページへ

## 設定

| 項目 | 既定値 | 説明 |
| --- | --- | --- |
| SOCKS ポート | 52333 | socks5 インバウンド |
| 混合ポート | 52334 | HTTP + SOCKS を同一ポートで提供 |
| パネル / API ポート | 52778 | `127.0.0.1` のみ。sing-box `services/api` と dashboard |
| 設定ファイル | `/vol1/@appshare/sing-box/config.json` | 共有ディレクトリ `sing-box` |

ポートを変更するには、アプリ設定またはインストールウィザードから再設定します。アプリ起動時、`config.json` のインバウンドと `services/api` のポートを自動的に同期します（変更前にバックアップを作成）。

## パネルへのアクセス

- 公式ダッシュボードは、fnOS アプリゲートウェイ経由でブラウザから開けます。
- fnOS モバイルアプリの「中継モード」はアプリの入口のみを転送し、パネルポートや持続的な接続は転送しません。そのため、モバイルアプリから直接アクセスすると拒否されます。
- モバイルアプリでパネルを使うには、Cloudflare Tunnel でパネルポート（既定 `52778`）のリバースプロキシを設定し、モバイルアプリのパネル入口にそのアドレスを入力します。そのアドレスには Cloudflare Access を有効にすることを推奨します。詳しい手順は設定ページの「情報 → Cloudflare Tunnel」にあります。

## 開発とビルド

リポジトリには上流バイナリが含まれていません。ビルド前に以下を準備してください：

- `app/bin/sing-box`：sing-box 公式リリース（`linux-amd64` / `linux-arm64`、本バージョンは **1.14.11**）。[SagerNet/sing-box releases](https://github.com/SagerNet/sing-box/releases) から取得
- `app/bin/libcronet.so`：同じリリースの cronet ライブラリ（必要な場合）

```bash
# 1. アーキテクチャのディレクトリを一時作業ディレクトリへコピー
cp -a x86 /tmp/singbox-build

# 2. ビルド前チェックを実行
./preflight.sh /tmp/singbox-build

# 3. fnpack 1.3.4 でビルド（署名証明書は fnpack の設定に従う）
cd /tmp/singbox-build && fnpack build

# 4. テスト環境にインストールし、ページを確認
```

## データの保存場所

| 内容 | パス |
| --- | --- |
| 設定ファイル | `/vol1/@appshare/sing-box/config.json` |
| アプリデータ（ログ、購読リスト、設定バックアップなど） | `/vol1/@appdata/singbox/` |

パスはアプリの「情報」ページでも確認できます。

## 更新履歴

[CHANGELOG.md](CHANGELOG.md) を参照。

## 謝辞

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：プロキシコア
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：公式 Web ダッシュボード
