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


---

## 🛠️ Guía para Desarrolladores / Avanzados (Build & Run from Source)

### 1. Requisitos previos (Prerequisites)
- **Python 3.11+** (se recomienda Windows)
- **Instalar dependencias**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Opcional (para desafíos JS de YouTube)**: `packaging/deno.exe` (o `deno` disponible en el `PATH` del sistema)
- **Opcional (para compilar el instalador de Windows)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Ejecutar y probar desde el código fuente
```powershell
# Ejecutar la aplicación
python main.py

# Ejecutar pruebas unitarias
pytest -v
```

### 3. Compilar por tu cuenta (EXE / Installer)
```powershell
# Ejecutable único (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Compilación en directorio (para Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Compilar instalador de Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Estructura del proyecto y archivos clave
```text
YT_DN/
├── main.py                  # Punto de entrada (bloqueo de instancia única, inicio)
├── requirements.txt         # Dependencias de ejecución, compilación y pruebas
├── assets/                  # Iconos de la app (icon.png, icon.ico) y recursos
├── src/clipdock/
│   ├── core/                # Motor de descarga (yt-dlp), cola/historial, config, actualizador
│   ├── i18n/                # Recursos de localización / traducción
│   └── ui/                  # GUI con CustomTkinter, bandeja del sistema y WebView
├── packaging/
│   ├── ClipDock.spec        # Configuración de PyInstaller (onefile / onedir)
│   ├── installer.iss        # Script del instalador de Inno Setup
│   └── build.bat / release.ps1  # Scripts auxiliares de compilación y lanzamiento
├── tests/                   # Pruebas unitarias con pytest (descargador, cola, seguridad, etc.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) y lanzamiento automático (release.yml)
```
