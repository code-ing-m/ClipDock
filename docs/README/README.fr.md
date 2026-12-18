<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Une application Windows simple et rapide pour télécharger des vidéos YouTube en MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · **🇫🇷 Français** · [🇩🇪 Deutsch](README.de.md) · [🇧🇷 Português](README.pt.md) · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Fonctionnalités principales

| Fonctionnalité | Description |
| :--- | :--- |
| ⚡ **Collage en un clic** | Téléchargez immédiatement depuis le presse-papiers via **`Coller le lien`** ou **`Ctrl+V`** (URL multiples supportées) |
| 🎬 **Conversion Vidéo / Audio** | Exportez en **MP4, MKV, WEBM** ou extrayez l'audio en **MP3 (192kbps)** |
| 🎞️ **Choix de la qualité** | Meilleure qualité / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **File d'attente & Miniatures** | Miniatures, progression en direct, statut et onglets de filtre `Tout / Vidéo / Audio` |
| 🔄 **Réessayer & Supprimer** | Réessayez un élément échoué, retirez-le de la liste ou supprimez-le avec le fichier local |
| 📜 **Journal en temps réel** | Panneau de journalisation repliable à droite pour suivre les opérations |
| 🔔 **Mise à jour automatique** | Vous informe automatiquement au lancement lorsqu'une nouvelle version est disponible |

---

## 📦 Installation

### 1. Installateur (Recommandé)
1. Téléchargez le dernier **`ClipDock_Setup.exe`** depuis [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Exécutez l'assistant d'installation pour terminer.

> [!TIP]
> - **`ffmpeg` inclus** : La fusion 1080p+, la conversion MP3 et l'intégration des miniatures fonctionnent immédiatement sans configuration supplémentaire.
> - **Dossier par défaut** : Un dossier `Vidéos\ClipDock` est automatiquement créé pour vos téléchargements.

### 2. Version portable (Sans installation)
1. Téléchargez **`ClipDock.zip`** depuis [Releases](https://github.com/code-ing-m/ClipDock/releases) et extrayez-le dans le dossier de votre choix.
2. Lancez **`ClipDock.exe`**.

---

## ▶ Utilisation

1. Copiez un lien de **vidéo**, **playlist** ou **chaîne** YouTube.
2. Appuyez sur **`Ctrl+V`** dans l'application ou cliquez sur **`Coller le lien`** en haut.

> [!NOTE]
> - **Saisie multiple** : Pour télécharger plusieurs liens à la fois, cliquez sur **`Saisie manuelle`** et entrez une URL par ligne.
> - **Détection intelligente** : Lorsque vous copiez un lien et activez la fenêtre, une **bannière de lien détecté** apparaît automatiquement en haut.

---

## ⚠️ Remarques

- **Droits d'auteur** : Veuillez utiliser cet outil uniquement pour un archivage personnel et un visionnage hors ligne.
- **Vidéos avec limite d'âge** : Pour les vidéos nécessitant une connexion, ClipDock tente automatiquement d'utiliser les cookies de votre navigateur **Edge** ou **Chrome** connecté.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Contribuer (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Captures d'écran

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ et dépannage

- Si FFmpeg est manquant, utilisez ClipDock_Setup.exe ou placez fmpeg.exe à côté de ClipDock.exe. Les mises à jour échouées sont restaurées automatiquement via .bak.


---

## 🛠️ Guide Développeur / Avancé (Build & Run from Source)

### 1. Prérequis (Prerequisites)
- **Python 3.11+** (Windows recommandé)
- **Installer les dépendances** :
  ```powershell
  pip install -r requirements.txt
  ```
- **Optionnel (pour les défis JS YouTube)** : `packaging/deno.exe` (ou `deno` dans le `PATH` système)
- **Optionnel (pour compiler l'installateur Windows)** : [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Exécuter et tester depuis les sources
```powershell
# Lancer l'application
python main.py

# Lancer les tests unitaires
pytest -v
```

### 3. Compiler soi-même (EXE / Installer)
```powershell
# Exécutable unique (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Compilation en dossier (pour Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Compiler l'installateur Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Structure du projet et fichiers clés
```text
YT_DN/
├── main.py                  # Point d'entrée (verrou d'instance unique, lancement)
├── requirements.txt         # Dépendances d'exécution, de compilation et de test
├── assets/                  # Icônes de l'application (icon.png, icon.ico) et ressources
├── src/clipdock/
│   ├── core/                # Moteur de téléchargement (yt-dlp), file/historique, config, mise à jour
│   ├── i18n/                # Ressources de traduction / localisation
│   └── ui/                  # Interface CustomTkinter, barre des tâches et WebView
├── packaging/
│   ├── ClipDock.spec        # Configuration PyInstaller (onefile / onedir)
│   ├── installer.iss        # Script d'installation Inno Setup
│   └── build.bat / release.ps1  # Scripts locaux de compilation et de publication
├── tests/                   # Tests unitaires pytest (téléchargeur, file, sécurité, etc.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) et publication auto (release.yml)
```
