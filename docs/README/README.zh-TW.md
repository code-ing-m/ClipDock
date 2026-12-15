<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**一款簡潔高效的 Windows 桌面應用程式，輕鬆將 YouTube 影片下載為 MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · **🇹🇼 繁體中文** · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ 主要功能

| 功能 | 說明 |
| :--- | :--- |
| ⚡ **一鍵貼上** | 點擊頂部 `貼上連結` 按鈕或按 `Ctrl+V` 立即從剪貼簿下載（支援多個 URL） |
| 🎬 **影片 / 音訊轉換** | 支援匯出 **MP4、MKV、WEBM** 高畫質影片及擷取 **MP3 (192kbps)** 音訊 |
| 🎞️ **彈性畫質選擇** | 自由選擇最高畫質 / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **下載佇列與縮圖** | 顯示縮圖、即時進度、狀態指示，支援 `全部 / 影片 / 音訊` 篩選分頁 |
| 🔄 **失敗重試與刪除** | 支援單項 `重試`、僅從清單移除或連同本機檔案一起刪除 |
| 📜 **即時執行日誌** | 右側日誌面板支援摺疊/展開，清晰掌握下載進度 |
| 🔔 **自動更新** | 發布新版本時，啟動應用程式即可自動收到更新通知 |

---

## 📦 安裝方法

### 1. 使用安裝精靈（建議）
1. 前往 [Releases](https://github.com/code-ing-m/ClipDock/releases) 下載最新的 **`ClipDock_Setup.exe`**。
2. 執行安裝精靈完成安裝。

> [!TIP]
> - **內建 `ffmpeg`**：無需額外安裝其他程式，開箱即支援 1080p+ 高畫質合併、MP3 轉換與縮圖嵌入。
> - **預設儲存資料夾**：自動建立 `影片\ClipDock` 資料夾作為預設下載目錄。

### 2. 免安裝可攜版
1. 前往 [Releases](https://github.com/code-ing-m/ClipDock/releases) 下載 **`ClipDock.zip`** 並解壓縮至任意資料夾。
2. 執行 **`ClipDock.exe`** 即可使用。

---

## ▶ 使用方法

1. 複製 YouTube **影片**、**播放清單** 或 **頻道** 連結。
2. 在應用程式中按下 **`Ctrl+V`** 或點擊頂部的 **`貼上連結`** 按鈕。

> [!NOTE]
> - **批次輸入**：若要一次下載多個連結，可點擊 **`手動輸入`** 按鈕，每行輸入一個連結。
> - **智慧剪貼簿偵測**：複製連結後切換回應用程式視窗，頂部會自動顯示 **已偵測到連結橫幅**。

---

## ⚠️ 注意事項

- **版權聲明**：請僅用於個人收藏與離線觀看。
- **年齡限制影片**：對於需要登入的影片，應用程式會自動嘗試讀取已登入的 **Edge** 或 **Chrome** 瀏覽器 Cookie 進行下載。

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [參與貢獻 (Contributing)](CONTRIBUTING.en.md)

</div>


---

## 截圖

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## 常見問題與疑難排解

- 如果找不到 FFmpeg，請使用 ClipDock_Setup.exe 或將 fmpeg.exe 放在 ClipDock.exe 同層資料夾。更新失敗時會自動從 .bak 備份回滾。
