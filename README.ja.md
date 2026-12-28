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

- **ネイティブプロセス**：Docker レイヤーなし、アプリと共に起動/停止
- **管理ページ**：設定の編集、検証、バックアップ/復元、リロード、購読のインポートをブラウザから
- **公式ダッシュボード**：sing-box 公式 Web ダッシュボード（fnOS ゲートウェイ向けに調整）を同梱
- **ウィザードインストール**：インストール時にポートを指定

## 機能

- 設定ファイル編集、保存前に `sing-box check` 実行、失敗時は書き込まない
- 保存ごとに自動バックアップ（直近 20 件）、ワンクリック復元
- サービスリロード：中央確認ダイアログ、失敗時は自動ロールバック
- 購読リスト：チェックボックス = 有効、有効なものだけ取得、編集/削除可
- 対応形式：sing-box `outbounds`、Clash / Mihomo `proxies`、base64 ノードリスト、ss / vmess / vless / trojan / hysteria2 / tuic / socks / http リンク（reality、ws、grpc、httpupgrade、obfs 対応）
- インポート生成：ノード + `auto`（urltest）+ `proxy`（selector）+ `direct`
- 公式ダッシュボード右下に「設定」フローティングボタン（fnOS アプリゲートウェイ経由時のみ表示）
- パネルアクセス案内：モバイルアプリの中継モードはパネルポートを転送しません。モバイルアプリでパネルを使うには、Cloudflare Tunnel でパネルポートを逆プロキシし、アプリ入口にそのアドレスを入力します。詳細は「情報 → Cloudflare Tunnel」

## ポート

| 項目 | 既定 | 説明 |
| --- | --- | --- |
| SOCKS | 52333 | socks5 インバウンド |
| 混合 | 52334 | HTTP + SOCKS 同一ポート |
| パネル / API | 52778 | `127.0.0.1` のみ、sing-box `services/api` + dashboard |

## ディレクトリ構成

```
.
├── x86/                    # x86_64 ソース
├── arm/                    # ARM64 ソース
├── preflight.sh            # ビルド前チェック
├── assets/                 # README 用画像
├── CHANGELOG.md
└── README.md
```

## インストール

[Releases](https://github.com/baozhididi/Sing-Box/releases) からアーキテクチャに合う `.fpk` を取得し、fnOS アプリセンターから手動インストール。ウィザードでポートを設定。

## 開発とビルド

リポジトリには上流バイナリが含まれていません。ビルド前に準備してください：

- `app/bin/sing-box`：sing-box 公式リリース（**1.14.11**）
- `app/bin/libcronet.so`：同リリースの cronet ライブラリ

```bash
cp -a x86 /tmp/singbox-build
./preflight.sh /tmp/singbox-build
cd /tmp/singbox-build && fnpack build
```

## 実行時データ

すべて `TRIM_PKGVAR`（`/vol1/@appdata/singbox/`）にあります：`cache.db`、`sing-box.log`、`ports.conf`、`subscriptions.json`、`backup/`、`dashboard/`、`.install-id`。

## 更新履歴

[CHANGELOG.md](CHANGELOG.md) を参照。
