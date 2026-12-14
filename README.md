# 321 Code

**321 Code** is a purple-and-black terminal AI development workspace for Windows. It runs inside CMD as a keyboard-driven TUI; it does not open a separate desktop window and this project is not distributed as an EXE.

## Start

1. Install Python 3.10 or newer.
2. Open CMD in this repository.
3. Run `321-Code.bat` or:
   ```bat
   python -m pip install -r requirements.txt
   python main.py
   ```

## First launch: choose one AI source

- **Local GGUF** — choose a local `.gguf` file and the `llama-server.exe` runtime.
- **API** — enter a connection name, OpenAI-compatible Base URL, model name and API key.
- **Hugging Face** — paste a model repository/file link; choose the GGUF file when the repository contains multiple GGUF files.

The setup performs a quick connection/repository preflight with a two-second network timeout. This is a quick availability check, not a guarantee that a large model has finished loading or can generate a full answer in two seconds. Downloading a model from Hugging Face and loading a local GGUF can take longer depending on file size, hardware and network speed. The main workspace opens after a successful setup path.

## Main workspace

The terminal UI contains Chat, Agent, Code, Projects, Models, Terminal, Settings and History tabs. Chat supports attaching files and folders. Text/code attachments can be read into the prompt; binary files such as EXE and ZIP are listed as attachments but are not unpacked or executed.

## Local model notes

GGUF files require a compatible inference runtime such as llama.cpp. A GGUF file alone is not an executable model server. The local server is configured to listen on `127.0.0.1:8080`.

## Safety and privacy

- AI-generated code is not executed automatically.
- The initial Terminal tab only permits a small allowlist of inspection commands.
- API credentials are stored in the user's local configuration file; never commit API keys to GitHub.
- Use only model files and runtime binaries from sources you trust.

## Current MVP limitations

Agent automation, full code editing workflows, robust archive inspection, and multi-provider-specific API adapters are not complete yet. The initial API chat supports OpenAI-compatible chat-completions endpoints.
