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

1. **Local GGUF** — select a local `.gguf` file and a compatible `llama-server.exe`.
2. **API** — enter a connection name, OpenAI-compatible Base URL, model name and API key.
3. **Hugging Face** — paste a model repository or file link. If the repository contains multiple GGUF files, enter the exact filename.

321 Code does **not** require or install Ollama. For local GGUF inference it can launch `llama-server` from llama.cpp directly; llama.cpp is the inference runtime, not an AI provider. The API option connects to the compatible endpoint you configure. A separate hosted 321 Code AI service/backend is not bundled in this terminal client yet.

The API test sends a short generation request with a two-second network timeout. Local models are checked through the local server and a short generation request; a large model that cannot start or answer within the short test window will show an error instead of being marked as connected. Hugging Face metadata checks are quick, but downloading a model can take much longer and depends on its size and your connection.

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

The Agent tab is currently a workspace placeholder; autonomous multi-file editing, advanced diff review, full archive inspection, and provider-specific API adapters still need implementation. The API chat currently supports OpenAI-compatible chat-completions endpoints.
