#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <string>
#include <vector>

#include <ftxui/component/component.hpp>
#include <ftxui/component/screen_interactive.hpp>
#include <ftxui/dom/elements.hpp>

namespace fs = std::filesystem;
using namespace ftxui;

namespace {
const std::vector<std::string> pages = {
    "⌂  Overview", "✦  AI Chat", "◈  Choose AI", "◇  Agent",
    "</>  Code Editor", "▣  Projects", "◉  Models", "⌁  Model Manager",
    "▧  Roblox Studio", "⇄  API Connections", "⌘  Terminal",
    "☷  History", "⚙  Settings"
};

std::string data_dir() {
#ifdef _WIN32
  if (const char* p = std::getenv("LOCALAPPDATA"))
    return std::string(p) + "\\321Code\\data";
#else
  if (const char* p = std::getenv("XDG_DATA_HOME"))
    return std::string(p) + "/321Code/data";
  if (const char* h = std::getenv("HOME"))
    return std::string(h) + "/.local/share/321code/data";
#endif
  return ".";
}

std::vector<fs::path> find_models() {
  std::vector<fs::path> found;
  const fs::path root = fs::path(data_dir()) / "models";
  std::error_code ec;
  if (!fs::exists(root, ec)) return found;
  for (fs::recursive_directory_iterator it(root, fs::directory_options::skip_permission_denied, ec), end;
       it != end && !ec; it.increment(ec)) {
    if (it->is_symlink(ec)) {
      if (it->is_directory(ec)) it.disable_recursion_pending();
      continue;
    }
    if (it->is_regular_file(ec)) {
      const auto ext = it->path().extension().string();
      if (ext == ".gguf" || ext == ".bin" || ext == ".safetensors")
        found.push_back(it->path());
    }
  }
  std::sort(found.begin(), found.end());
  return found;
}

Element muted(std::string value) {
  return text(std::move(value)) | color(Color::RGB(157, 145, 177));
}
Element accent(std::string value) {
  return text(std::move(value)) | color(Color::RGB(204, 163, 255));
}
Element card(std::string heading, Elements lines) {
  Elements all;
  all.push_back(text(std::move(heading)) | bold | color(Color::RGB(215, 187, 255)));
  all.push_back(separator() | color(Color::RGB(88, 65, 119)));
  for (auto& line : lines) all.push_back(std::move(line));
  return vbox(std::move(all)) | borderRounded | color(Color::RGB(91, 67, 125)) |
         bgcolor(Color::RGB(25, 19, 37)) | flex;
}
Element page_heading(const std::string& heading, const std::string& subtitle) {
  return vbox({
      text(heading) | bold | color(Color::RGB(238, 222, 255)),
      muted(subtitle),
      separator() | color(Color::RGB(111, 77, 151))
  });
}
}  // namespace

int main() {
  auto screen = ScreenInteractive::Fullscreen();
  int selected_page = 0;
  bool confirm_disconnect = false;
  std::string status = "Ready  •  321 Code workspace";
  std::string provider = "Not connected";
  std::string model_id;
  const auto models = find_models();

  auto nav = Menu(&pages, &selected_page);
  auto sidebar = Renderer(nav, [&] {
    return vbox({
      hbox({text("321") | bold | color(Color::RGB(235, 213, 255)),
            text(" CODE") | bold | color(Color::RGB(177, 123, 236))}),
      muted("AI DEVELOPER WORKSPACE"),
      separator() | color(Color::RGB(102, 72, 140)),
      text("WORKSPACE") | bold | color(Color::RGB(132, 111, 158)),
      nav->Render() | vscroll_indicator | frame | flex,
      separator() | color(Color::RGB(102, 72, 140)),
      text("CONNECTION") | bold | color(Color::RGB(132, 111, 158)),
      hbox({text("● ") | color(Color::RGB(232, 179, 105)), muted(provider)}),
      muted(model_id.empty() ? "No model selected" : model_id),
      separator() | color(Color::RGB(102, 72, 140)),
      muted("C++ EDITION  •  WINDOWS / TERMUX"),
      muted("↑ ↓ navigate   ENTER open")
    }) | borderRounded | color(Color::RGB(117, 82, 157)) |
         bgcolor(Color::RGB(20, 15, 30)) | size(WIDTH, EQUAL, 31);
  });

  auto main_panel = Renderer([&] {
    Elements body;
    std::string heading;
    std::string subtitle;
    switch (selected_page) {
      case 0: {
        heading = "Good to see you.";
        subtitle = "Your development workspace, in one place.";
        body.push_back(hbox({
          card("ACTIVE AI", {
            accent(provider),
            muted(model_id.empty() ? "Choose a provider or local model" : model_id),
            muted("Connection status is not yet linked to the C++ backend.")
          }) | flex,
          card("MODEL LIBRARY", {
            text(std::to_string(models.size()) + " detected model file(s)") | bold,
            muted("GGUF  •  BIN  •  SAFETENSORS"),
            muted(data_dir() + "/models")
          }) | flex
        }));
        body.push_back(hbox({
          card("AI CHAT", {
            text("Conversation workspace"),
            muted("History, attachments and multiline prompts"),
            accent("Open  →  AI Chat")
          }) | flex,
          card("PROJECT AGENT", {
            text("Analyze and propose code changes"),
            muted("Review changes before applying"),
            accent("Open  →  Agent")
          }) | flex,
          card("CODE EDITOR", {
            text("Browse and edit project files"),
            muted("Open, modify and save source"),
            accent("Open  →  Code Editor")
          }) | flex
        }));
        body.push_back(card("YOUR WORKSPACE", {
          text("Projects     •     Models     •     API Connections     •     Terminal"),
          muted("Use the navigation on the left to open a tool."),
          muted("The C++ interface is being connected to the existing 321 Code features.")
        }));
        break;
      }
      case 1:
        heading = "AI Chat";
        subtitle = "Talk to your configured model and continue previous conversations.";
        body = {
          card("CONVERSATION", {
            text("The chat screen is reserved for the existing api_client connection."),
            muted("Planned: saved history, multiline composer, file/folder attachments and send."),
            muted("Backend connection is not implemented in this C++ build yet.")
          }),
          card("ATTACHMENTS", {
            text("No files attached."),
            muted("Project file reading will be added with the chat backend.")
          })
        };
        break;
      case 2:
        heading = "Choose AI";
        subtitle = "Select the source that powers 321 Code.";
        body = {
          card("AVAILABLE SOURCES", {
            text("API provider"),
            text("Local GGUF model"),
            text("Hugging Face GGUF"),
            muted("The Python edition already contains setup and validation logic."),
            muted("The C++ setup flow is not connected yet.")
          }),
          card("CURRENT SELECTION", {
            text("Provider: " + provider),
            text("Model: " + (model_id.empty() ? "Not selected" : model_id))
          })
        };
        break;
      case 3:
        heading = "Project Agent";
        subtitle = "Analyze a project, prepare changes and ask before applying them.";
        body = {
          card("SAFE CHANGE WORKFLOW", {
            text("1. Select a project folder"),
            text("2. Analyze source files"),
            text("3. Review the proposed file changes"),
            text("4. Approve before writing files"),
            muted("The Python edition has path checks, backups and approval controls."),
            muted("Those agent actions are not wired into this C++ screen yet.")
          })
        };
        break;
      case 4:
        heading = "Code Editor";
        subtitle = "Open and edit source files from your project.";
        body = {
          card("EDITOR", {
            text("File browser and code editor"),
            muted("Planned: open file, edit content, save to project and review changes."),
            muted("No files are modified by this placeholder screen.")
          })
        };
        break;
      case 5:
        heading = "Projects";
        subtitle = "Choose a workspace and inspect its source tree.";
        body = {
          card("PROJECT WORKSPACE", {
            text("Project folder selection"),
            text("Language and file summary"),
            text("Browse source files"),
            muted("Project scanning is implemented in the Python edition; C++ integration is pending.")
          })
        };
        break;
      case 6: {
        heading = "Model Library";
        subtitle = "Local model files detected in the 321 Code data directory.";
        Elements entries;
        if (models.empty()) {
          entries.push_back(muted("No model files found in " + data_dir() + "/models"));
        } else {
          for (const auto& model : models)
            entries.push_back(text("◈  " + model.filename().string()));
        }
        body.push_back(card("INSTALLED MODELS  •  " + std::to_string(models.size()), std::move(entries)));
        body.push_back(muted("Supported extensions: .gguf, .bin, .safetensors"));
        break;
      }
      case 7:
        heading = "Model Manager";
        subtitle = "Disconnect the active model without deleting its downloaded file.";
        body = {
          card("ACTIVE CONNECTION", {
            text("Provider: " + provider),
            text("Model: " + (model_id.empty() ? "Not selected" : model_id)),
            muted(confirm_disconnect ? "Press Y to disconnect or N to cancel." :
                                      "Press ENTER to request disconnection."),
            muted("The model file will remain on disk.")
          })
        };
        break;
      case 8:
        heading = "Roblox Studio";
        subtitle = "Optional integration for working with Roblox Studio.";
        body = {
          card("MCP CONNECTION", {
            text("Connect to the local Roblox Studio MCP server."),
            muted("The Python edition contains the Windows connection and tool approval flow."),
            muted("Termux does not have the desktop Roblox Studio integration.")
          })
        };
        break;
      case 9:
        heading = "API Connections";
        subtitle = "Manage providers, endpoints, model IDs and API credentials.";
        body = {
          card("PROVIDER CATALOGUE", {
            text("Search providers and their model catalogues"),
            text("Enter a custom Base URL and Model ID"),
            text("Test and save a connection"),
            muted("The Python edition uses api_catalog.py and api_client.py."),
            muted("C++ API forms and live connection tests are not connected yet.")
          })
        };
        break;
      case 10:
        heading = "Terminal";
        subtitle = "Developer diagnostics and project commands.";
        body = {
          card("COMMAND RUNNER", {
            text("A restricted command runner is planned."),
            muted("The Python edition currently allows selected diagnostic commands."),
            muted("This screen does not execute arbitrary commands.")
          })
        };
        break;
      case 11:
        heading = "Chat History";
        subtitle = "Saved conversations stored locally on this device.";
        body = {
          card("HISTORY", {
            text("Conversation history is not loaded by the C++ interface yet."),
            muted("The Python edition stores the latest 80 messages in chat_history.json.")
          })
        };
        break;
      default:
        heading = "Settings";
        subtitle = "Application preferences, hardware profile and safety controls.";
        body = {
          card("PREFERENCES", {
            text("Project limits and approval requirements"),
            text("System information and detected toolchains"),
            text("Application data directory: " + data_dir()),
            muted("Settings persistence and hardware detection are not connected in C++ yet.")
          })
        };
        break;
    }

    return vbox({
      page_heading(heading, subtitle),
      vbox(std::move(body)) | flex | yframe,
      separator() | color(Color::RGB(92, 67, 122)),
      hbox({
        text("321 CODE") | bold | color(Color::RGB(186, 143, 235)),
        text("  •  ") | dim,
        text(status) | color(Color::RGB(185, 166, 207)),
        filler(),
        muted("ESC / Q  quit")
      })
    }) | borderRounded | color(Color::RGB(116, 84, 151)) |
         bgcolor(Color::RGB(17, 13, 25)) | flex;
  });

  auto root = Container::Horizontal({sidebar, main_panel});
  root = Renderer(root, [&] {
    return hbox({
      sidebar->Render(),
      main_panel->Render() | flex
    }) | bgcolor(Color::RGB(12, 9, 19)) | color(Color::White) | flex;
  });

  root = CatchEvent(root, [&](Event event) {
    if (event == Event::Escape || event == Event::Character('q')) {
      screen.Exit();
      return true;
    }
    if (event == Event::Return && selected_page == 7) {
      confirm_disconnect = true;
      status = "Confirmation required • model files are kept";
      return true;
    }
    if ((event == Event::Character('n') || event == Event::Character('N')) &&
        selected_page == 7 && confirm_disconnect) {
      confirm_disconnect = false;
      status = "Disconnection cancelled";
      return true;
    }
    if ((event == Event::Character('y') || event == Event::Character('Y')) &&
        selected_page == 7 && confirm_disconnect) {
      confirm_disconnect = false;
      provider = "Not connected";
      model_id.clear();
      status = "Model disconnected • choose a new AI source";
      selected_page = 2;
      return true;
    }
    return false;
  });

  screen.Loop(root);
  return 0;
}
