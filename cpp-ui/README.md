# 321 Code AI — native terminal interface

The application uses a C++20 / FTXUI interface shared by Windows CMD and Android Termux. Python is used only as the backend service layer; the old Textual UI is not launched by the native installers.

## Responsive layout

- Wide terminal: sidebar navigation, workspace status and content panels.
- Narrow terminal: compact mobile header, vertical content, scrollable screens and arrow-key navigation.
- Keyboard: arrow keys or [ / ] switch sections; 1–9 and 0 jump to sections; Q / Esc exits.

## Features connected to backend

- Initial provider/API, Hugging Face and local GGUF setup.
- Provider/model catalogue, API connection testing and saved active connection.
- Chat, local conversation history and text/source-file context attachments.
- Project scanning, language detection, file editor and guarded writes.
- Agent proposal workflow with explicit apply action and backups.
- Local GGUF model library, import, Hugging Face download, activation and detach-without-delete.
- Diagnostic terminal with an allowlist of commands.
- Roblox Studio MCP server connect/disconnect, tool discovery and JSON tool invocation through a persistent localhost bridge.

## Build

Requirements: CMake 3.20+, a C++20 compiler, Git, and network access on first configure.

~~~sh
cmake -S cpp-ui -B cpp-ui/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp-ui/build --config Release
~~~

GitHub Actions publishes separate Windows x64 and Android ARM64 binaries. The Termux package also includes an Android ARM64 llama-server runtime for local GGUF inference.
