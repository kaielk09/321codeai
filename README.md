# 321 Code

**321 Code** is a purple-and-black AI development workspace that runs inside Windows CMD as a terminal UI (TUI). It uses a compact left navigation rail and a focused workspace area inspired by modern coding tools. It does not open a separate desktop window and does not require an EXE build.

## Install once

1. Download the repository as a ZIP and extract it, or clone it with Git.
2. Make sure Python 3.10+ is installed.
3. Double-click `install.bat`.

The installer creates a private Python environment under `%LOCALAPPDATA%\321Code\runtime`, installs Textual and the app dependencies there, and adds a small command folder to your user PATH. It does **not** install packages into your global Python environment. App settings and model metadata are stored under the hidden `%LOCALAPPDATA%\321Code\data` folder.

Close and reopen CMD after installation. Then start the app with either command:

```cmd
321 CODE
```

or

```cmd
321CODE
```

Useful commands:

- `321 --version` — show the installed version.
- `321 --doctor` — check the installation.
- `321 --reset-setup` — show the AI setup wizard again.

## First launch: choose an AI source

1. **Local GGUF** — select a `.gguf` file already on your computer. 321 Code downloads and prepares its local inference runtime automatically.
2. **Hugging Face** — paste a model repository or file link. If the repository contains multiple GGUF files, enter the exact filename. The selected GGUF is downloaded to your computer.
3. **Optional API** — an advanced, optional connection to an OpenAI-compatible endpoint. It is not needed for local use.

Local GGUF inference runs on your computer through the llama.cpp runtime that 321 Code manages for you. On first local setup, it downloads the Windows x64 CPU runtime from the official llama.cpp GitHub releases and stores it under `%LOCALAPPDATA%\\321Code\\runtime`. You do not need to install, configure, or open a separate model-hosting app. The model itself also runs locally; inference does not send prompts to a cloud AI service. Internet is needed only to download the runtime or a model from Hugging Face. The optional API connection is separate and is used only if you deliberately configure it.

The local server receives up to 180 seconds to start and the first generation test receives up to 30 seconds. Large GGUF files can still require more time or more memory than the computer has available. Hugging Face metadata checks and downloads can take longer depending on network speed and model size.

## Workspace

The TUI includes:

- Chat with file and folder attachments.
- Agent workspace and permission settings.
- Code editor.
- Project folder browser.
- GGUF model library.
- API connection settings and test.
- Controlled terminal with an allowlist of inspection commands.
- Settings and session history.

Text and source-code attachments can be read into a prompt. Binary attachments are listed but are not automatically executed. ZIP archives are not automatically unpacked. AI-generated code is never executed automatically.

## Local GGUF

A GGUF file needs a compatible inference runtime such as llama.cpp. The GGUF itself is not an executable. 321 Code can start the selected `llama-server.exe` on `127.0.0.1:8080`.

## Security and privacy

- API keys and settings are stored locally in the user's AppData folder; do not commit secrets to GitHub.
- The private runtime and support data are kept outside the project folder.
- The app does not run generated programs automatically.
- The terminal initially allows only a small set of inspection commands.

## Uninstall

Run `powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1` from the extracted project folder. This removes the private runtime and command aliases, but does not delete model files stored elsewhere or your project folders.

## Current MVP limitations

The Agent tab is currently a workspace placeholder; autonomous multi-file editing, advanced diff review, full archive inspection, and provider-specific API adapters still need implementation. The built-in llama.cpp runtime currently uses the Windows x64 CPU package; GPU-specific runtime selection is a future improvement. The API chat currently supports OpenAI-compatible chat-completions endpoints.
