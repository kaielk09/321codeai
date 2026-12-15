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

The local server receives up to 180 seconds to start and a model response test receives up to 90 seconds. Optional API connection tests use a 15-second timeout. Large GGUF files can still require more time or more memory than the computer has available. Hugging Face metadata checks and downloads can take longer depending on network speed and model size.

## Workspace

The TUI includes:

- Chat with file and folder attachments, with local conversation history.
- Project-aware coding agent that proposes complete file changes and waits for approval before writing.
- Project-scoped code editor with atomic saves.
- Project folder browser.
- GGUF model library.
- API connection settings and test.
- Controlled terminal with an allowlist of inspection commands.
- Settings and persistent local chat history (latest 80 messages).

Text and source-code attachments can be read into a prompt. Folder attachments are scanned recursively with file-count, size, and ignored-directory limits. Binary attachments are not automatically decoded. ZIP archives are not automatically unpacked. AI-generated code is never executed automatically.

## Local GGUF

A GGUF file needs an inference runtime; the GGUF itself is not an executable. 321 Code downloads and manages the official Windows x64 CPU llama.cpp runtime on first local setup, then starts its server on `127.0.0.1:8080`. You do not need to install or operate Ollama or manually browse for `llama-server.exe`.

## Security and privacy

- API keys and settings are stored locally in the user's AppData folder; do not commit secrets to GitHub.
- The private runtime and support data are kept outside the project folder.
- The app does not run generated programs automatically.
- The terminal initially allows only a small set of inspection commands.

## Uninstall

Run `powershell -NoProfile -ExecutionPolicy Bypass -File uninstall.ps1` from the extracted project folder. This removes the private runtime and command aliases, but does not delete model files stored elsewhere or your project folders.

## Current MVP limitations

The Agent tab can read a bounded set of project source files and ask the configured model for a JSON file-change proposal. It validates relative paths, blocks environment files and symlinks, shows a file list, and requires explicit approval before writing. Existing files are backed up under `.321code-backups`; generated code is not executed. Advanced visual diff/patch editing, archive inspection, and richer provider adapters remain future work. The built-in llama.cpp runtime currently selects the Windows x64 CPU package; GPU-specific runtime selection is a future improvement. The API chat currently supports OpenAI-compatible chat-completions endpoints.
