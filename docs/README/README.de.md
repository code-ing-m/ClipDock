<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Eine schlanke, schnelle Windows-Desktop-App zum Herunterladen von YouTube-Videos in MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · **🇩🇪 Deutsch** · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Hauptfunktionen

| Funktion | Beschreibung |
| :--- | :--- |
| ⚡ **Ein-Klick-Einfügen** | Direkt aus der Zwischenablage per **`Link einfügen`** oder **`Ctrl+V`** herunterladen (mehrere URLs unterstützt) |
| 🎬 **Video- / Audio-Konvertierung** | Export als **MP4, MKV, WEBM** oder **MP3 (192kbps)** Audioextraktion |
| 🎞️ **Qualitätsauswahl** | Beste Qualität / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Warteschlange & Vorschaubilder** | Vorschaubilder, Live-Fortschritt, Statusanzeige und `Alle / Video / Audio`-Filtertabs |
| 🔄 **Wiederholen & Löschen** | Fehlgeschlagene Downloads einzeln wiederholen, aus der Liste entfernen oder samt Datei löschen |
| 📜 **Echtzeit-Protokoll** | Einklappbares Protokoll-Panel auf der rechten Seite für klare Übersicht |
| 🔔 **Automatisches Update** | Benachrichtigt beim Start automatisch, sobald eine neue Version verfügbar ist |

---

## 📦 Installation

### 1. Installer (Empfohlen)
1. Lade die neueste **`ClipDock_Setup.exe`** unter [Releases](https://github.com/code-ing-m/ClipDock/releases) herunter.
2. Führe den Installationsassistenten aus.

> [!TIP]
> - **Integriertes `ffmpeg`**: 1080p+-Zusammenführung, MP3-Konvertierung und Thumbnail-Einbettung funktionieren sofort ohne zusätzliche Einrichtung.
> - **Standardordner**: Der Download-Ordner `Videos\ClipDock` wird automatisch erstellt.

### 2. Portabel (Ohne Installation)
1. Lade **`ClipDock.zip`** unter [Releases](https://github.com/code-ing-m/ClipDock/releases) herunter und entpacke das Archiv in einen beliebigen Ordner.
2. Starte **`ClipDock.exe`**.

---

## ▶ Verwendung

1. Kopiere einen YouTube-Link (**Video**, **Playlist** oder **Kanal**).
2. Drücke **`Ctrl+V`** in der App oder klicke oben auf **`Link einfügen`**.

> [!NOTE]
> - **Mehrere Links**: Um mehrere Links gleichzeitig herunterzuladen, klicke auf **`Manuelle Eingabe`** und füge jede URL in eine neue Zeile ein.
> - **Intelligente Zwischenablage**: Wenn du einen Link kopierst und das App-Fenster aktivierst, erscheint oben automatisch ein **Banner für erkannte Links**.

---

## ⚠️ Hinweise

- **Urheberrecht**: Bitte nur für die persönliche Archivierung und Offline-Wiedergabe verwenden.
- **Altersbeschränkte Videos**: Bei Videos, die eine Anmeldung erfordern, versucht ClipDock automatisch, Cookies aus deinem angemeldeten **Edge**- oder **Chrome**-Browser zu verwenden.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Mitwirken (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Screenshots

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ & Fehlerbehebung

- Falls FFmpeg fehlt, verwenden Sie ClipDock_Setup.exe oder legen Sie fmpeg.exe neben ClipDock.exe. Fehlgeschlagene Updates werden automatisch über .bak zurückgesetzt.


---

## 🛠️ Entwickler- & Experten-Leitfaden (Build & Run from Source)

### 1. Voraussetzungen (Prerequisites)
- **Python 3.11+** (Windows empfohlen)
- **Abhängigkeiten installieren**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Optional (für YouTube-JS-Challenges)**: `packaging/deno.exe` (oder `deno` im System-`PATH`)
- **Optional (für den Windows-Installer)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Aus dem Quellcode ausführen & testen
```powershell
# Anwendung starten
python main.py

# Unit-Tests ausführen
pytest -v
```

### 3. Selbst kompilieren (EXE / Installer)
```powershell
# Einzelne ausführbare Datei (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Verzeichnis-Build (für Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Windows-Installer erstellen (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Projektstruktur & wichtige Dateien
```text
YT_DN/
├── main.py                  # Einstiegspunkt (Single-Instance-Lock, App-Start)
├── requirements.txt         # Laufzeit-, Build- und Test-Abhängigkeiten
├── assets/                  # App-Icons (icon.png, icon.ico) und Ressourcen
├── src/clipdock/
│   ├── core/                # Download-Engine (yt-dlp), Warteschlange/Verlauf, Config, Updater
│   ├── i18n/                # Lokalisierungs- / Übersetzungsressourcen
│   └── ui/                  # CustomTkinter-GUI, System-Tray und WebView-Integration
├── packaging/
│   ├── ClipDock.spec        # PyInstaller-Build-Konfiguration (onefile / onedir)
│   ├── installer.iss        # Inno Setup Installer-Skript
│   └── build.bat / release.ps1  # Lokale Build- und Release-Hilfsskripte
├── tests/                   # pytest-Unit-Tests (Downloader, Queue, Sicherheit, Updater usw.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) und Auto-Release (release.yml)
```
