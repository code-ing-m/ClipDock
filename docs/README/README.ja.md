<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**YouTube動画を MP4 · MP3 · MKV · WEBM 形式で手軽に保存できる Windows デスクトップアプリ**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · **🇯🇵 日本語** · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ 主な機能

| 機能 | 説明 |
| :--- | :--- |
| ⚡ **ワンクリック貼り付け** | 上部の `リンクを貼り付け` ボタンまたは `Ctrl+V` でクリップボードのURLを即座にダウンロード（複数URL対応） |
| 🎬 **動画 / 音声変換** | **MP4, MKV, WEBM** 高画質動画および **MP3 (192kbps)** 音声抽出 |
| 🎞️ **柔軟な画質選択** | 最高画質 / `1080p` / `720p` / `480p` / `360p` から選択可能 |
| 🖼️ **ダウンロードキュー & サムネイル** | サムネイル、リアルタイム進捗、ステータス表示および `すべて / 動画 / 音声` フィルタータブ |
| 🔄 **再試行 & 削除** | 失敗した項目の個別 `再試行`、リストからのみ削除、またはローカルファイルを含めて削除 |
| 📜 **リアルタイム実行ログ** | 右側のログパネルの折りたたみ/展開に対応し、作業状況をすっきり確認 |
| 🔔 **自動アップデート** | 新バージョン公開時、アプリ起動時に自動でアップデート通知を表示 |

---

## 📦 インストール方法

### 1. インストーラーを使用（推奨）
1. [Releases](https://github.com/code-ing-m/ClipDock/releases) から最新の **`ClipDock_Setup.exe`** をダウンロードします。
2. セットアップウィザードを実行してインストールを完了します。

> [!TIP]
> - **`ffmpeg` 同梱**: 追加ソフトのインストールなしで、1080p以上の高画質結合、MP3変換、サムネイル埋め込みがすぐに動作します。
> - **自動保存フォルダ**: デフォルトの保存先として `ビデオ\ClipDock` フォルダが自動作成されます。

### 2. ポータブル版（インストール不要）
1. [Releases](https://github.com/code-ing-m/ClipDock/releases) から **`ClipDock.zip`** をダウンロードし、任意のフォルダに展開します。
2. **`ClipDock.exe`** を実行します。

---

## ▶ 使い方

1. YouTubeの **動画**、**再生リスト**、または **チャンネル** のリンクをコピーします。
2. アプリ上で **`Ctrl+V`** を押すか、上部の **`リンクを貼り付け`** ボタンをクリックします。

> [!NOTE]
> - **複数リンク入力**: 一度に複数のリンクをダウンロードするには、**`直接入力`** ボタンを押して改行区切りで入力します。
> - **スマートクリップボード検出**: リンクをコピーした状態でアプリウィンドウを選択すると、上部に **コピーされたリンク検出バナー** が自動表示されます。

---

## ⚠️ 注意事項

- **著作権**: 個人での保存およびオフライン視聴の目的でのみご使用ください。
- **年齢制限動画**: ログインが必要な動画は、**Edge** または **Chrome** にログインした状態で自動的にCookieを連携してダウンロードを試みます。

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [貢献する (Contributing)](CONTRIBUTING.en.md)

</div>


---

## スクリーンショット

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ・トラブルシューティング

- FFmpegが見つからない場合は ClipDock_Setup.exe を使用するか、ClipDock.exe と同じフォルダに fmpeg.exe を配置してください。アップデート失敗時は .bak から自動ロールバックされます。


---

## 🛠️ 開発者・上級者向けガイド (Build & Run from Source)

### 1. 事前準備 (Prerequisites)
- **Python 3.11+** (Windows 推奨)
- **依存パッケージのインストール**:
  ```powershell
  pip install -r requirements.txt
  ```
- **オプション (YouTube JS チャレンジ対応)**: `packaging/deno.exe` (またはシステム `PATH` に `deno` をインストール)
- **オプション (Windows インストーラーのビルド時)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. ソースからの実行・テスト
```powershell
# アプリの起動
python main.py

# ユニットテストの実行
pytest -v
```

### 3. ビルド方法 (EXE / Installer)
```powershell
# 単一実行ファイル (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# ディレクトリ形式ビルド (Inno Setup 用)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Windows インストーラーのビルド (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. フォルダ構成と主なファイル
```text
YT_DN/
├── main.py                  # アプリケーションのエントリポイント (単一インスタンスロック、起動)
├── requirements.txt         # ランタイム・ビルド・テスト用依存パッケージ一覧
├── assets/                  # アプリアイコン (icon.png, icon.ico) およびリソース
├── src/clipdock/
│   ├── core/                # ダウンロードエンジン (yt-dlp)、キュー/履歴、設定、アップデータ
│   ├── i18n/                # 多言語翻訳リソース
│   └── ui/                  # CustomTkinter ベースの GUI、トレイ、WebView 連携
├── packaging/
│   ├── ClipDock.spec        # PyInstaller ビルド設定 (onefile / onedir)
│   ├── installer.iss        # Inno Setup インストーラースクリプト
│   └── build.bat / release.ps1  # ローカルビルド・リリース補助スクリプト
├── tests/                   # pytest ユニットテスト (ダウンローダー、キュー、セキュリティ等)
└── .github/workflows/       # GitHub Actions CI (ci.yml) および自動リリース (release.yml)
```
