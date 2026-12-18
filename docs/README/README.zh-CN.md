<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**一款简洁高效的 Windows 桌面应用，轻松将 YouTube 视频下载为 MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · **🇨🇳 简体中文** · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ 主要功能

| 功能 | 说明 |
| :--- | :--- |
| ⚡ **一键粘贴** | 点击顶部 `粘贴链接` 按钮或按 `Ctrl+V` 立即从剪贴板下载（支持多个 URL） |
| 🎬 **视频 / 音频转换** | 支持导出 **MP4、MKV、WEBM** 高清视频及提取 **MP3 (192kbps)** 音频 |
| 🎞️ **灵活画质选择** | 自由选择最高画质 / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **下载队列与缩略图** | 显示缩略图、实时进度、状态指示，支持 `全部 / 视频 / 音频` 筛选标签 |
| 🔄 **失败重试与删除** | 支持单项 `重试`、仅从列表移除或连同本地文件一起删除 |
| 📜 **实时运行日志** | 右侧日志面板支持折叠/展开，清晰掌握下载进度 |
| 🔔 **自动更新** | 发布新版本时，启动应用即可自动收到更新提醒 |

---

## 📦 安装方法

### 1. 使用安装向导（推荐）
1. 前往 [Releases](https://github.com/code-ing-m/ClipDock/releases) 下载最新的 **`ClipDock_Setup.exe`**。
2. 运行安装向导完成安装。

> [!TIP]
> - **内置 `ffmpeg`**：无需额外安装其他程序，开箱即支持 1080p+ 高清合并、MP3 转换与缩略图嵌入。
> - **默认保存路径**：自动创建 `视频\ClipDock` 文件夹作为默认下载目录。

### 2. 免安装便携版
1. 前往 [Releases](https://github.com/code-ing-m/ClipDock/releases) 下载 **`ClipDock.zip`** 并解压到任意文件夹。
2. 运行 **`ClipDock.exe`** 即可使用。

---

## ▶ 使用方法

1. 复制 YouTube **视频**、**播放列表** 或 **频道** 链接。
2. 在应用中按下 **`Ctrl+V`** 或点击顶部的 **`粘贴链接`** 按钮。

> [!NOTE]
> - **批量输入**：如需一次下载多个链接，可点击 **`手动输入`** 按钮，每行输入一个链接。
> - **智能剪贴板检测**：复制链接后切换回应用窗口，顶部会自动显示 **已检测到链接横幅**。

---

## ⚠️ 注意事项

- **版权声明**：请仅用于个人收藏与离线观看。
- **年龄限制视频**：对于需要登录的视频，应用会自动尝试读取已登录的 **Edge** 或 **Chrome** 浏览器 Cookie 进行下载。

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [参与贡献 (Contributing)](CONTRIBUTING.en.md)

</div>


---

## 截图

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## 常见问题与故障排除

- 如果找不到 FFmpeg，请使用 ClipDock_Setup.exe 或将 fmpeg.exe 放在 ClipDock.exe 同级目录。更新失败时会自动从 .bak 备份回滚。


---

## 🛠️ 开发者 / 高级指南 (Build & Run from Source)

### 1. 环境准备 (Prerequisites)
- **Python 3.11+** (推荐 Windows)
- **安装依赖**:
  ```powershell
  pip install -r requirements.txt
  ```
- **可选 (应对 YouTube JS 验证)**: `packaging/deno.exe` (或在系统 `PATH` 中安装 `deno`)
- **可选 (构建 Windows 安装包)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. 从源码运行与测试
```powershell
# 运行应用
python main.py

# 运行单元测试
pytest -v
```

### 3. 本地构建 (EXE / Installer)
```powershell
# 单文件可执行程序 (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# 目录模式构建 (用于 Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# 构建 Windows 安装包 (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. 目录结构与核心文件
```text
YT_DN/
├── main.py                  # 应用入口 (单实例锁、启动应用)
├── requirements.txt         # 运行时、构建与测试依赖列表
├── assets/                  # 应用图标 (icon.png, icon.ico) 与资源
├── src/clipdock/
│   ├── core/                # 下载引擎 (yt-dlp)、队列/历史、配置、更新器
│   ├── i18n/                # 多语言翻译资源
│   └── ui/                  # 基于 CustomTkinter 的 GUI、托盘与 WebView 集成
├── packaging/
│   ├── ClipDock.spec        # PyInstaller 构建配置 (onefile / onedir)
│   ├── installer.iss        # Inno Setup 安装包脚本
│   └── build.bat / release.ps1  # 本地构建与发布辅助脚本
├── tests/                   # pytest 单元测试 (下载器、队列、安全、更新器等)
└── .github/workflows/       # GitHub Actions CI (ci.yml) 与自动发布 (release.yml)
```
