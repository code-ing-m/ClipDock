<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Простое и быстрое настольное приложение для Windows для загрузки видео с YouTube в форматах MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · **🇷🇺 Русский** · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Основные возможности

| Функция | Описание |
| :--- | :--- |
| ⚡ **Вставка в один клик** | Мгновенная загрузка из буфера обмена через **`Вставить ссылку`** или **`Ctrl+V`** (поддержка нескольких URL) |
| 🎬 **Видео / Аудио конвертация** | Экспорт в **MP4, MKV, WEBM** или извлечение аудио **MP3 (192kbps)** |
| 🎞️ **Выбор качества** | Лучшее качество / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Очередь и миниатюры** | Миниатюры, прогресс в реальном времени, статусы и вкладки `Все / Видео / Аудио` |
| 🔄 **Повтор и удаление** | Повтор неудачных загрузок, удаление только из списка или вместе с локальным файлом |
| 📜 **Журнал в реальном времени** | Сворачиваемая панель логов справа для удобного контроля |
| 🔔 **Автообновление** | Автоматическое уведомление при запуске о выходе новой версии |

---

## 📦 Установка

### 1. Установщик (Рекомендуется)
1. Скачайте актуальный **`ClipDock_Setup.exe`** со страницы [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Запустите мастер установки и завершите процесс.

> [!TIP]
> - **Встроенный `ffmpeg`**: Склейка 1080p+, конвертация в MP3 и встраивание миниатюр работают сразу без дополнительной настройки.
> - **Папка по умолчанию**: Папка `Видео\ClipDock` создается автоматически для сохранения загрузок.

### 2. Портативная версия (Без установки)
1. Скачайте **`ClipDock.zip`** со страницы [Releases](https://github.com/code-ing-m/ClipDock/releases) и распакуйте в любую папку.
2. Запустите **`ClipDock.exe`**.

---

## ▶ Как использовать

1. Скопируйте ссылку на **видео**, **плейлист** или **канал** YouTube.
2. Нажмите **`Ctrl+V`** в приложении или кнопку **`Вставить ссылку`** вверху.

> [!NOTE]
> - **Пакетный ввод**: Чтобы скачать несколько ссылок сразу, нажмите **`Ввести вручную`** и укажите каждый URL с новой строки.
> - **Умный буфер обмена**: При копировании ссылки и переключении на окно приложения вверху автоматически появится **баннер обнаруженной ссылки**.

---

## ⚠️ Примечания

- **Авторские права**: Используйте только для личного архивирования и офлайн-просмотра.
- **Видео с возрастным ограничением**: Для видео, требующих входа, ClipDock автоматически пытается использовать cookies из вашего авторизованного браузера **Edge** или **Chrome**.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Участвовать в разработке (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Скриншоты

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ и устранение неполадок

- Если FFmpeg отсутствует, используйте ClipDock_Setup.exe или поместите fmpeg.exe рядом с ClipDock.exe. Неудачные обновления автоматически откатываются из .bak.


---

## 🛠️ Руководство для разработчиков и опытных пользователей (Build & Run from Source)

### 1. Предварительные требования (Prerequisites)
- **Python 3.11+** (рекомендуется Windows)
- **Установка зависимостей**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Опционально (для JS-проверок YouTube)**: `packaging/deno.exe` (или `deno` в системном `PATH`)
- **Опционально (для сборки установщика Windows)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Запуск и тестирование из исходников
```powershell
# Запуск приложения
python main.py

# Запуск модульных тестов
pytest -v
```

### 3. Самостоятельная сборка (EXE / Installer)
```powershell
# Один исполняемый файл (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Сборка в папку (для Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Сборка установщика Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Структура проекта и ключевые файлы
```text
YT_DN/
├── main.py                  # Точка входа (блокировка единственного экземпляра, запуск)
├── requirements.txt         # Зависимости для запуска, сборки и тестирования
├── assets/                  # Иконки приложения (icon.png, icon.ico) и ресурсы
├── src/clipdock/
│   ├── core/                # Движок загрузки (yt-dlp), очередь/история, настройки, апдейтер
│   ├── i18n/                # Ресурсы локализации и переводов
│   └── ui/                  # GUI на CustomTkinter, системный трей и интеграция WebView
├── packaging/
│   ├── ClipDock.spec        # Конфигурация PyInstaller (onefile / onedir)
│   ├── installer.iss        # Скрипт установщика Inno Setup
│   └── build.bat / release.ps1  # Вспомогательные скрипты сборки и релиза
├── tests/                   # Модульные тесты pytest (загрузчик, очередь, безопасность и др.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) и авторелиз (release.yml)
```
