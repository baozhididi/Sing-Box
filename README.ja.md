<p align="center">
  <img src="assets/icon.png" width="128" alt="Sing-Box">
</p>

<h1 align="center">Sing-Box</h1>

<p align="center">fnOS ネイティブアプリ Sing-Box · プロキシサーバー + 設定/サブスクリプション管理ページ + 公式 Web ダッシュボード</p>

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

[sing-box](https://github.com/SagerNet/sing-box) は汎用的なプロキシプラットフォームです。本プロジェクトはそれを fnOS ネイティブアプリとしてパッケージしています：

- **ネイティブプロセス**：公式 sing-box コア `1.14.11` を同梱（x86 / ARM64 それぞれの公式ビルド）。NAS 上で直接動作し Docker 不要、アプリと一緒に起動・停止
- **設定・サブスクリプション管理ページ**：アプリの入口。ブラウザで設定の編集・検証・バックアップ/復元・サービス再読み込み・サブスクリプションのインポートができ、SSH は不要
- **公式 Web ダッシュボード**：sing-box 公式 Web ダッシュボードを同梱し、fnOS アプリゲートウェイのパスに対応
- **セキュリティ強化**：SOCKS / mixed 入站にランダムなユーザー名・パスワード認証を設定、API にはランダムキーを設定（ゲートウェイプロキシが認証を自動補完）、デフォルトでループバック宛ての通信を拒否
- **高解像度アイコン**：アプリセンターと画面内のアイコンを 1024×1024 に統一し、モバイルでもくっきり表示

## スクリーンショット

> スクリーンショットは架空のデモデータを使用しています（ドメイン・デバイス名・キー・ログはすべて例です）。
| 設定編集 | サブスクリプションのインポート |
| --- | --- |
| ![設定編集](assets/screenshot-manage.png) | ![サブスクリプションのインポート](assets/screenshot-subscriptions.png) |

| アプリ情報 | サービスログ |
| --- | --- |
| ![アプリ情報](assets/screenshot-settings.png) | ![サービスログ](assets/screenshot-logs.png) |

| ダークテーマ | モバイル |
| --- | --- |
| ![ダークテーマ](assets/screenshot-manage-dark.png) | ![モバイル](assets/screenshot-mobile-manage.png) |

## 機能

**設定・サブスクリプション管理ページ**（アプリの入口）

- ブラウザで設定ファイルを編集。保存前に `sing-box check` を自動実行し、検証に失敗した設定は書き込みません
- 保存のたびに自動バックアップ（直近 20 件を保持）、ワンクリックで復元可能
- サービス再読み込みの前に確認。検証または再読み込みに失敗した場合は自動でロールバック
- サブスクリプション一覧：チェックで有効化、有効なものだけ取得。編集・削除に対応
- 対応形式：sing-box ネイティブ `outbounds`、Clash / Mihomo `proxies`、base64 ノードリスト、ss / vmess / vless / trojan / hysteria2 / tuic / socks / http リンク（reality、ws、grpc、httpupgrade、obfs を含む）
- インポート生成：ノード + 地域別 `urltest` グループ + `自動測速` セレクター。中国国内直結、AI ドメイン振り分け、広告ブロックルールを含みます

**公式 Web ダッシュボード**

- sing-box 公式 Web ダッシュボードを同梱し、fnOS アプリゲートウェイのパスに対応
- ゲートウェイプロキシがダッシュボードのリクエストに API 認証を自動付与するため、ブラウザからアプリ入口でそのまま開けます
- 右下のフローティング「設定」ボタンで管理ページに戻れます（fnOS アプリゲートウェイ経由のアクセス時のみ表示）
- スマホアプリでの利用方法は「ダッシュボードへのアクセス」を参照

**セキュリティと認証**

- 初回起動時に SOCKS / mixed 入站のランダムなユーザー名・パスワードとランダム API キーを生成し、`ports.conf` に保存
- 既存設定はアップグレード時に自動で入站認証と API キーを補完（変更前に自動バックアップ）
- デフォルトルートでループバック宛て（`localhost`、`127.0.0.0/8`、`::1/128`、`0.0.0.0/8`）を拒否し、LAN 端末がプロキシ経由で NAS 本機のサービスに到達するのを防止
- 管理ページの入口は管理者のみ表示（`allUsers: false`）。プロキシ認証情報は「アプリ情報」ページで確認可能

**アプリ情報ページ**

- Sing-Box コアのバージョン、更新内容、GitHub リンク
- 実行状態、ポート、プロキシ認証、設定/データのパス、ダッシュボードのディレクトリ
- `Cloudflare Tunnel` のアクセス説明ボタン

**その他**

- ライト / ダーク外観はシステムに追従、モバイル対応レイアウト
- インストールウィザードで SOCKS / mixed / パネルの 3 ポートを設定可能（既定 `52333` / `52334` / `52778`）
- インストール / 初回起動時にコアが見つからない場合は公式リリースを自動取得（`app/fetch-core`）。コア同梱のオフラインインストールには影響しません

## アーキテクチャ

```
ブラウザ / fnOS App
      │  /app/singbox/*
      ▼
fnOS ゲートウェイ (trim_http_cgi)
      │  unix socket
      ▼
app/proxy.py ── ゲートウェイのプレフィックスを除去。/manage* は manage.py、それ以外は sing-box API へ転送
      │  127.0.0.1:52778 (API + dashboard)
      ▼
app/bin/sing-box ── 既定で SOCKS 52333 / mixed 52334 を待受
```

- `/manage/*`：設定・サブスクリプション管理ページ。`manage.py` が提供（Python 標準ライブラリのみ）
- `/dashboard/*`、`/daemon.StartedService/*`：sing-box 内蔵 `services/api`（gRPC-web と公式 dashboard 静的ファイル）

## ディレクトリ構成

```
.
├── x86/                    # x86_64 ソース
├── arm/                    # ARM64 ソース
├── assets/                 # README 用画像
├── fetch-deps.sh           # sing-box 公式コアを取得（x86 / arm）
├── preflight.sh            # ビルド前セルフチェックスクリプト
├── CHANGELOG.md
├── README.md               # 简体中文
├── README.en.md            # English
├── README.zh-TW.md         # 繁體中文
└── README.ja.md            # 日本語
```

アーキテクチャごとのディレクトリ（`x86/` または `arm/`）：

```
x86/（または arm/）
├── manifest                # fnOS アプリマニフェスト（platform = x86 / arm）
├── ICON.PNG / ICON_256.PNG # アプリアイコン（1024×1024 高解像度）
├── cmd/                    # ライフサイクルスクリプトとインストール / 設定 / アップグレードコールバック
├── wizard/                 # インストール・アップグレード・設定ウィザード（ポート）
├── config/                 # 権限とリソース設定
└── app/
    ├── bin/                # sing-box コア（リポジトリには含まず、fetch-deps.sh 参照）
    ├── dashboard/          # 公式 sing-box-dashboard 静的ファイル
    ├── manage/             # 管理ページ（設定、ログ、アプリ情報）
    ├── manage.py           # 管理 API（設定、サブスクリプション、ログ、状態）
    ├── proxy.py            # fnOS ゲートウェイのリバースプロキシとローカルルート
    ├── ruleset/            # ルーティングルールセット
    ├── config.default.json # 既定設定テンプレート
    └── ui/                 # デスクトップ入口リソース
```

## インストール

**手動インストール**：[Releases](https://github.com/baozhididi/Sing-Box/releases) からアーキテクチャに合うパッケージ（`singbox_1.0.1_x86.fpk` または `singbox_1.0.1_arm.fpk`）をダウンロードし、fnOS アプリセンター → 手動インストール。

1. ウィザードで 3 つのポートを設定（既定 `52333` / `52334` / `52778`）
2. インストール後にアプリを開き、「設定とサブスクリプション」ページへ
3. 右上の「ダッシュボードを開く」から公式 Web ダッシュボードへ。プロキシ認証情報は「アプリ情報」ページで確認できます

## 設定

| 項目 | 既定値 | 説明 |
| --- | --- | --- |
| SOCKS ポート | 52333 | socks5 入站。ランダムなユーザー名・パスワード認証、「アプリ情報」ページで確認可能 |
| 混合プロキシポート | 52334 | HTTP + SOCKS 同一ポート。ランダムなユーザー名・パスワード認証 |
| パネル / API ポート | 52778 | `127.0.0.1` のみで待受、sing-box `services/api` + 公式ダッシュボード、ランダムキー |
| 設定ファイル | `/vol1/@appshare/sing-box/config.json` | 共有ディレクトリ `sing-box` |
| プロキシ認証 | 初回起動時にランダム生成 | `/vol1/@appdata/singbox/ports.conf` に保存 |

ポートの変更：アプリ設定の「設定」またはインストールウィザードから変更できます。アプリ起動時に `config.json` の入站ポートと `services/api` ポートを自動で同期し（変更前に自動バックアップ）、既存設定に入站認証と API キーを補完します。

## ダッシュボードへのアクセス

- 公式ダッシュボードは fnOS アプリゲートウェイ経由でブラウザから開けます（ゲートウェイプロキシが API 認証を自動付与）
- fnOS スマホアプリの「リレーモード」はアプリ入口のみを転送し、パネルポートや長時間接続は転送しないため、スマホアプリから直接アクセスすると拒否されます
- スマホアプリでパネルを使うには、**Cloudflare Tunnel** でパネルポート（既定 `52778`）のリバースプロキシを設定し、スマホアプリのパネル入口にそのアドレスを入力してください。Cloudflare Access の有効化を推奨します。詳細手順は設定ページ「アプリ情報 → Cloudflare Tunnel」にあります

## データの保存先

| 項目 | パス |
| --- | --- |
| 設定ファイル | `/vol1/@appshare/sing-box/config.json` |
| アプリデータ（ログ、サブスクリプション一覧、設定バックアップ、ポートと認証情報など） | `/vol1/@appdata/singbox/` |
| プログラムディレクトリ | `/vol1/@appcenter/singbox/` |
| デスクトップ入口 | `/app/singbox` |
| プロキシポート | SOCKS `52333` / mixed `52334` / パネル `52778`（ウィザードで変更可能） |

パスとポートはアプリの「アプリ情報」ページでも確認できます。

## 開発とビルド

リポジトリには上流バイナリが含まれていません。新しい環境ではまず依存関係を取得します：

```bash
# 1. sing-box 公式 Release から x86 / arm コアを取得（既定 1.14.11）
#    x86/app/bin、arm/app/bin に sing-box、libcronet.so、LICENSE を配置
bash fetch-deps.sh          # バージョン指定: SING_BOX_VERSION=1.14.11 bash fetch-deps.sh

# 2. アーキテクチャごとのディレクトリを一時作業ディレクトリにコピー
cp -a x86 /tmp/singbox-build-x86
cp -a arm /tmp/singbox-build-arm

# 3. ビルド前セルフチェック
./preflight.sh /tmp/singbox-build-x86
./preflight.sh /tmp/singbox-build-arm

# 4. fnpack でビルド（署名証明書は fnpack の設定に従う）
cd /tmp/singbox-build-x86 && fnpack build
cd /tmp/singbox-build-arm && fnpack build

# 出力: singbox_1.0.1_x86.fpk / singbox_1.0.1_arm.fpk
```

`fetch-deps.sh` はコアが既にある場合はスキップし、直接ダウンロードに失敗した場合は `SING_BOX_DL_PROXY` または docker0 ゲートウェイプロキシを試します。インストール側では `app/fetch-core` がインストール / 初回起動時にコアが見つからない場合のみ公式リリースを取得します。コア同梱のオフラインインストールには影響しません。

`x86_64` と `ARM64` の両方を提供しています（`manifest` の `platform = x86 / arm`）。`preflight.sh` は `__pycache__` / `.pyc`、実行データ、残ったコメント、プライベート用語リスト（リポジトリ外の `.private-patterns`、`SB_PATTERNS_FILE` で指定可能）、IP / メール / token 風の文字列をチェックします。

## 更新履歴

[CHANGELOG.md](CHANGELOG.md) を参照してください。

## クレジットと免責

- [SagerNet/sing-box](https://github.com/SagerNet/sing-box)：プロキシコア
- [SagerNet/sing-box-dashboard](https://github.com/SagerNet/sing-box-dashboard)：公式 Web ダッシュボード
- sing-box コア、dashboard および関連商標は各作者に帰属します。本プロジェクトはサードパーティによる fnOS ネイティブパッケージと独自管理ページであり、上流作者とは関係ありません
- リポジトリ：[github.com/baozhididi/Sing-Box](https://github.com/baozhididi/Sing-Box)
