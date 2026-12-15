<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Una aplicación de escritorio para Windows rápida y sencilla para descargar videos de YouTube en MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · **🇪🇸 Español** · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Características principales

| Característica | Descripción |
| :--- | :--- |
| ⚡ **Pegado en un clic** | Descarga al instante desde el portapapeles con **`Pegar enlace`** o **`Ctrl+V`** (admite múltiples URL) |
| 🎬 **Conversión Video / Audio** | Exporta a **MP4, MKV, WEBM** o extrae audio **MP3 (192kbps)** |
| 🎞️ **Selección de calidad** | Elige entre Mejor calidad / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Cola y miniaturas** | Miniaturas, progreso en vivo, estado y pestañas de filtro `Todo / Video / Audio` |
| 🔄 **Reintentar y eliminar** | Reintenta elementos fallidos, quítalos solo de la lista o elimínalos junto con el archivo local |
| 📜 **Registro en tiempo real** | Panel lateral de registro plegable para supervisar las descargas |
| 🔔 **Actualización automática** | Te avisa automáticamente al iniciar cuando hay una nueva versión disponible |

---

## 📦 Instalación

### 1. Instalador (Recomendado)
1. Descarga el último **`ClipDock_Setup.exe`** desde [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Ejecuta el asistente de instalación para completar el proceso.

> [!TIP]
> - **`ffmpeg` integrado**: La fusión en 1080p+, conversión a MP3 e incrustación de miniaturas funcionan de inmediato sin configuración adicional.
> - **Carpeta predeterminada**: Se crea automáticamente la carpeta `Videos\ClipDock` para guardar tus descargas.

### 2. Portátil (Sin instalación)
1. Descarga **`ClipDock.zip`** desde [Releases](https://github.com/code-ing-m/ClipDock/releases) y extráelo en cualquier carpeta.
2. Ejecuta **`ClipDock.exe`**.

---

## ▶ Cómo usar

1. Copia un enlace de **video**, **lista de reproducción** o **canal** de YouTube.
2. Presiona **`Ctrl+V`** en la aplicación o haz clic en el botón **`Pegar enlace`** en la parte superior.

> [!NOTE]
> - **Entrada múltiple**: Para descargar varios enlaces a la vez, haz clic en **`Ingreso manual`** e introduce cada URL en una línea nueva.
> - **Detección inteligente**: Al copiar un enlace y enfocar la ventana, aparecerá automáticamente un **banner de enlace detectado** en la parte superior.

---

## ⚠️ Notas

- **Derechos de autor**: Úsalo únicamente para archivo personal y visualización sin conexión.
- **Videos con restricción de edad**: Para videos que requieren inicio de sesión, ClipDock intenta usar automáticamente las cookies de **Edge** o **Chrome** si tienes sesión iniciada.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Contribuir (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Capturas de pantalla

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## Preguntas frecuentes y solución de problemas

- Si falta FFmpeg, use ClipDock_Setup.exe o coloque fmpeg.exe junto a ClipDock.exe. Las actualizaciones fallidas se revierten automáticamente desde .bak.
