<div align="center">

<img src="../../assets/icon.png" alt="ClipDock Logo" width="128" />

# ClipDock

**Um aplicativo desktop para Windows rápido e simples para baixar vídeos do YouTube em MP4 · MP3 · MKV · WEBM**

[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/code-ing-m/ClipDock/releases)
[![Release](https://img.shields.io/github/v/release/code-ing-m/ClipDock?style=for-the-badge&color=ff0000&logo=github)](https://github.com/code-ing-m/ClipDock/releases)
[![License](https://img.shields.io/github/license/code-ing-m/ClipDock?style=for-the-badge&color=2ea44f)](../LICENSE)

[🇰🇷 한국어](README.ko.md) · [🇺🇸 English](README.en.md) · [🇯🇵 日本語](README.ja.md) · [🇨🇳 简体中文](README.zh-CN.md) · [🇹🇼 繁體中文](README.zh-TW.md) · [🇪🇸 Español](README.es.md) · [🇫🇷 Français](README.fr.md) · [🇩🇪 Deutsch](README.de.md) · **🇧🇷 Português** · [🇷🇺 Русский](README.ru.md) · [🇻🇳 Tiếng Việt](README.vi.md) · [🇮🇩 Bahasa Indonesia](README.id.md)

</div>

---

## ✨ Principais Recursos

| Recurso | Descrição |
| :--- | :--- |
| ⚡ **Colar com um clique** | Baixe imediatamente da área de transferência com **`Colar Link`** ou **`Ctrl+V`** (suporta múltiplas URLs) |
| 🎬 **Conversão Vídeo / Áudio** | Exporte para **MP4, MKV, WEBM** ou extraia áudio **MP3 (192kbps)** |
| 🎞️ **Seleção de qualidade** | Escolha entre Melhor qualidade / `1080p` / `720p` / `480p` / `360p` |
| 🖼️ **Fila e Miniaturas** | Miniaturas, progresso em tempo real, indicadores de status e abas `Tudo / Vídeo / Áudio` |
| 🔄 **Tentar novamente e Excluir** | Tente novamente itens com falha, remova apenas da lista ou exclua junto com o arquivo local |
| 📜 **Log em tempo real** | Painel de log retrátil à direita para acompanhar o progresso |
| 🔔 **Atualização automática** | Notifica automaticamente ao iniciar quando uma nova versão está disponível |

---

## 📦 Instalação

### 1. Instalador (Recomendado)
1. Baixe o **`ClipDock_Setup.exe`** mais recente em [Releases](https://github.com/code-ing-m/ClipDock/releases).
2. Execute o assistente de instalação para concluir.

> [!TIP]
> - **`ffmpeg` integrado**: Mesclagem 1080p+, conversão MP3 e incorporação de miniaturas funcionam imediatamente sem configuração extra.
> - **Pasta padrão**: A pasta `Vídeos\ClipDock` é criada automaticamente para seus downloads.

### 2. Portátil (Sem instalação)
1. Baixe **`ClipDock.zip`** em [Releases](https://github.com/code-ing-m/ClipDock/releases) e extraia em qualquer pasta.
2. Execute **`ClipDock.exe`**.

---

## ▶ Como Usar

1. Copie o link de um **vídeo**, **playlist** ou **canal** do YouTube.
2. Pressione **`Ctrl+V`** no aplicativo ou clique no botão **`Colar Link`** no topo.

> [!NOTE]
> - **Entrada múltipla**: Para baixar vários links de uma vez, clique em **`Entrada manual`** e insira uma URL por linha.
> - **Detecção inteligente**: Ao copiar um link e focar a janela do aplicativo, um **banner de link detectado** aparecerá automaticamente no topo.

---

## ⚠️ Observações

- **Direitos autorais**: Use apenas para arquivamento pessoal e visualização offline.
- **Vídeos com restrição de idade**: Para vídeos que exigem login, o ClipDock tenta usar automaticamente os cookies do seu navegador **Edge** ou **Chrome** conectado.

---

<div align="center">

Made with ❤️ for simple & fast offline viewing · [Contribuir (Contributing)](CONTRIBUTING.en.md)

</div>


---

## Capturas de tela

| | | |
| :---: | :---: | :---: |
| ![Main](../public/images/main_screenshot.png) | ![Downloaded](../public/images/downloaded_screenshot.png) | ![Playlist](../public/images/playlist-downloaded_screenshot.png) |
| ![Settings](../public/images/setting_screenshot.png) | ![Theme](../public/images/setting-color_screenshot.png) | ![Shortcuts](../public/images/key_screenshot.png) |

## FAQ e Solução de Problemas

- Se o FFmpeg estiver ausente, use ClipDock_Setup.exe ou coloque fmpeg.exe ao lado de ClipDock.exe. Atualizações com falha são revertidas automaticamente via .bak.


---

## 🛠️ Guia do Desenvolvedor / Avançado (Build & Run from Source)

### 1. Pré-requisitos (Prerequisites)
- **Python 3.11+** (Windows recomendado)
- **Instalar dependências**:
  ```powershell
  pip install -r requirements.txt
  ```
- **Opcional (para desafios JS do YouTube)**: `packaging/deno.exe` (ou `deno` no `PATH` do sistema)
- **Opcional (para compilar o instalador do Windows)**: [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`ISCC.exe`)

### 2. Executar e testar a partir do código-fonte
```powershell
# Executar o aplicativo
python main.py

# Executar testes unitários
pytest -v
```

### 3. Compilar por conta própria (EXE / Installer)
```powershell
# Executável único (dist/ClipDock.exe)
pyinstaller --noconfirm packaging/ClipDock.spec

# Compilação em diretório (para Inno Setup)
$env:CLIPDOCK_ONEDIR = "1"
pyinstaller --noconfirm packaging/ClipDock.spec

# Compilar instalador do Windows (dist/ClipDock_Setup.exe)
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" packaging/installer.iss
```

### 4. Estrutura do projeto e arquivos principais
```text
YT_DN/
├── main.py                  # Ponto de entrada (trava de instância única, inicialização)
├── requirements.txt         # Dependências de execução, compilação e testes
├── assets/                  # Ícones do app (icon.png, icon.ico) e recursos
├── src/clipdock/
│   ├── core/                # Motor de download (yt-dlp), fila/histórico, config, atualizador
│   ├── i18n/                # Recursos de localização / tradução
│   └── ui/                  # GUI CustomTkinter, bandeja do sistema e integração WebView
├── packaging/
│   ├── ClipDock.spec        # Configuração PyInstaller (onefile / onedir)
│   ├── installer.iss        # Script do instalador Inno Setup
│   └── build.bat / release.ps1  # Scripts auxiliares de compilação e lançamento
├── tests/                   # Testes unitários pytest (downloader, fila, segurança, etc.)
└── .github/workflows/       # GitHub Actions CI (ci.yml) e lançamento automático (release.yml)
```
