# 321 Code

A purple-and-black AI coding workspace for Windows. The first MVP includes:
- Chat with an OpenAI-compatible API (including local servers such as llama.cpp or Ollama-compatible endpoints).
- Import and organize local GGUF model files.
- Optional llama.cpp server launcher (you select the `llama-server.exe` binary).
- Project folder selection.
- Local settings for API endpoint, model, limits and approval preferences.

## Requirements
- Windows 10/11 (also usable on other desktop platforms with Python and Qt).
- Python 3.10+
- Internet only if you choose a remote API or need to install Python packages.

## Run from source
1. Install Python 3.10 or newer.
2. Open CMD in this repository.
3. Run:
   ```bat
   python -m pip install -r requirements.txt
   python main.py
   ```

Or double-click `321-Code.bat`.

## GGUF models
Open **Models → Import GGUF** to register a local `.gguf` file. To run it locally, obtain a trusted llama.cpp build yourself, select its `llama-server.exe`, then use **Start local model**. The app starts the server on `127.0.0.1:8080`. Model files are not uploaded.

## API connection
In **Settings**, set an OpenAI-compatible base URL, model name and optional API key. Example local endpoint: `http://127.0.0.1:8080/v1`. The API key is stored only in the user's local app configuration; do not commit secrets.

## Safety
- The app does not execute AI-generated code automatically.
- The initial Terminal page is a safe command reference, not an unrestricted agent shell.
- Review generated changes before running them.
- Use only model files and server binaries from sources you trust.

## Current scope
This is the initial foundation/MVP. Agent-based multi-file editing, advanced diff review, model downloads from Hugging Face and packaging into a standalone installer are planned next.
