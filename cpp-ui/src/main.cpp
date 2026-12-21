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
    "Overview", "AI Chat", "Choose AI", "Agent", "Code Editor",
    "Projects", "Models", "Model Manager", "Roblox Studio",
    "API Connections", "Terminal", "History", "Settings"
};
const std::vector<std::string> short_pages = {
    "Home", "Chat", "AI", "Agent", "Editor", "Projects", "Models",
    "Manage", "Roblox", "API", "Terminal", "History", "Settings"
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
  return text(std::move(value)) | color(Color::RGB(151, 166, 181));
}
Element primary(std::string value) {
  return text(std::move(value)) | color(Color::RGB(100, 220, 207)) | bold;
}
Element lavender(std::string value) {
  return text(std::move(value)) | color(Color::RGB(190, 169, 235));
}
Element card(std::string heading, Elements lines) {
  Elements all;
  all.push_back(text(std::move(heading)) | bold | color(Color::RGB(225, 237, 245)));
  all.push_back(separator() | color(Color::RGB(57, 82, 96)));
  for (auto& line : lines) all.push_back(std::move(line));
  return vbox(std::move(all)) | borderRounded | color(Color::RGB(61, 91, 105)) |
         bgcolor(Color::RGB(22, 32, 42)) | flex;
}
Element heading(const std::string& title, const std::string& subtitle) {
  return vbox({
      text(title) | bold | color(Color::RGB(241, 247, 250)),
      muted(subtitle),
      separator() | color(Color::RGB(65, 116, 126))
  });
}
Element chip(std::string label, Color colour) {
  return text("  " + label + "  ") | bold | color(colour) |
         bgcolor(Color::RGB(34, 49, 59));
}

Element page_content(int page, bool narrow, const std::vector<fs::path>& models,
                     const std::string& provider, const std::string& model_id) {
  Elements body;
  const auto model_count = std::to_string(models.size());
  switch (page) {
    case 0:
      auto active_ai = card("ACTIVE AI", {primary(provider), muted(model_id.empty() ? "No model selected" : model_id),
        chip("NOT CONNECTED", Color::RGB(242, 190, 112))});
      auto model_library = card("MODEL LIBRARY", {primary(model_count + " model file(s) found"),
        muted("GGUF / BIN / SAFETENSORS"), muted(data_dir() + "/models")});
      if (narrow) {
        body.push_back(vbox({active_ai, model_library}) | flex);
      } else {
        body.push_back(hbox({active_ai, model_library}) | flex);
      }
      if (narrow) {
        body.push_back(card("QUICK ACCESS", {primary("1  Chat    2  Choose AI    3  Agent"),
          primary("4  Editor  5  Projects     6  Models"),
          muted("Use number keys or LEFT / RIGHT to change pages.")}));
      } else {
        body.push_back(hbox({
          card("AI CHAT", {text("Conversation workspace"), muted("Prompts, context and saved history"), lavender("Open: AI Chat")}),
          card("PROJECT AGENT", {text("Review proposed code changes"), muted("Approval before writing files"), lavender("Open: Agent")}),
          card("CODE EDITOR", {text("Browse and edit source files"), muted("Inspect before saving"), lavender("Open: Code Editor")})
        }));
      }
      body.push_back(card("WORKSPACE STATUS", {
        muted("The C++ interface is a native terminal UI for Windows CMD and Android Termux."),
        muted("This build is a responsive interface shell; backend actions are not all migrated yet."),
        chip("C++ / FTXUI", Color::RGB(100, 220, 207))
      }));
      break;
    case 1:
      body = {
        card("CONVERSATION", {primary("AI chat workspace"),
          muted("The C++ chat client is not connected to api_client.py yet."),
          muted("No message will be sent from this screen in this build.")}),
        card("CHAT CONTROLS", {text("Composer / attachments / history"),
          muted("These controls need the shared C++ backend bridge before they can be enabled.")})
      };
      break;
    case 2:
      body = {
        card("CHOOSE YOUR AI SOURCE", {primary("API provider and model catalogue"),
          text("Local GGUF model"), text("Hugging Face repository / GGUF"),
          muted("The current C++ setup form is not yet connected to the tested Python setup flow.")}),
        card("CURRENT CONNECTION", {text("Provider: " + provider),
          text("Model: " + (model_id.empty() ? "Not selected" : model_id)),
          muted("Choose AI is currently informational in this C++ build.")})
      };
      break;
    case 3:
      body = {card("PROJECT AGENT", {primary("Analyze → propose → review → approve"),
        text("Project scanning and safe proposal validation exist in the Python backend."),
        muted("The C++ screen does not call those actions yet; no files are changed here.")})};
      break;
    case 4:
      body = {card("CODE EDITOR", {primary("Project file editor"),
        text("Open / edit / save source files"),
        muted("Editor actions are not connected in this C++ build.")})};
      break;
    case 5:
      body = {card("PROJECTS", {primary("Project workspace"),
        text("Select a folder and inspect source files"),
        muted("Project scanning is available in the existing Python app, not wired to this screen.")})};
      break;
    case 6: {
      Elements entries;
      if (models.empty()) entries.push_back(muted("No model files found in " + data_dir() + "/models"));
      for (const auto& model : models)
        entries.push_back(text("◆  " + model.filename().string()) | color(Color::RGB(100, 220, 207)));
      body = {card("LOCAL MODEL FILES  •  " + model_count, std::move(entries))};
      body.push_back(muted("Detection only — selecting and starting a model is not implemented here."));
      break;
    }
    case 7:
      body = {card("MODEL MANAGER", {text("Disconnect the active model without deleting its files."),
        muted("Persistent model selection is not connected in this C++ build.")})};
      break;
    case 8:
      body = {card("ROBLOX STUDIO", {primary("Optional local Studio integration"),
        text("The existing Python edition contains the MCP connection and approval flow."),
        muted("This C++ screen does not connect to Roblox Studio.")})};
      break;
    case 9:
      body = {card("API CONNECTIONS", {primary("Provider catalogue / model search / custom endpoint"),
        text("Base URL • Model ID • API key • connection test"),
        muted("The API catalogue and client exist in Python; C++ forms and requests are not connected.")})};
      break;
    case 10:
      body = {card("TERMINAL", {primary("Restricted diagnostics"),
        text("Commands are not executed by this C++ screen."),
        muted("The existing Python edition has a limited allow-list of diagnostic commands.")})};
      break;
    case 11:
      body = {card("CHAT HISTORY", {text("Saved conversations are stored locally by the Python edition."),
        muted("History loading is not connected to this C++ screen.")})};
      break;
    default:
      body = {card("SETTINGS", {primary("Workspace preferences"),
        text("Project limits • approval rules • system profile"),
        muted("Settings persistence and hardware detection are not connected in this C++ build.")})};
      break;
  }
  return vbox(std::move(body)) | flex | yframe;
}
}  // namespace

int main() {
  auto screen = ScreenInteractive::Fullscreen();
  int selected_page = 0;
  std::string status = "Workspace ready";
  std::string provider = "Not connected";
  std::string model_id;
  const auto models = find_models();
  auto nav = Menu(&pages, &selected_page);

  auto root = Renderer(nav, [&] {
    const auto width = Terminal::Size().dimx;
    const bool narrow = width < 104;
    const auto current_title = pages[static_cast<std::size_t>(selected_page)];
    auto content = vbox({
      heading(current_title, "321 Code  /  Developer workspace"),
      page_content(selected_page, narrow, models, provider, model_id),
      separator() | color(Color::RGB(54, 83, 96)),
      hbox({primary("321 CODE"), muted("  •  " + status), filler(),
            muted(narrow ? "←/→ pages  •  1-9 jump  •  Q quit" : "↑/↓ navigate  •  ENTER open  •  Q quit")})
    }) | borderRounded | color(Color::RGB(63, 101, 116)) |
       bgcolor(Color::RGB(13, 20, 28)) | flex;

    if (narrow) {
      return vbox({
        hbox({text("321") | bold | color(Color::RGB(100, 220, 207)),
              text(" CODE") | bold | color(Color::RGB(238, 245, 249)),
              filler(), chip("MOBILE", Color::RGB(100, 220, 207))}),
        hbox({muted("PAGE"), text("  " + short_pages[static_cast<std::size_t>(selected_page)]) | bold,
              filler(), muted(std::to_string(selected_page + 1) + "/" + std::to_string(pages.size()))}),
        content | flex
      }) | bgcolor(Color::RGB(9, 15, 22)) | flex;
    }

    auto sidebar = vbox({
      hbox({text("321") | bold | color(Color::RGB(100, 220, 207)),
            text(" CODE") | bold | color(Color::RGB(238, 245, 249))}),
      muted("AI DEVELOPER WORKSPACE"),
      separator() | color(Color::RGB(65, 116, 126)),
      text("WORKSPACE") | bold | color(Color::RGB(100, 220, 207)),
      nav->Render() | vscroll_indicator | frame | flex,
      separator() | color(Color::RGB(65, 116, 126)),
      text("CONNECTION") | bold | color(Color::RGB(100, 220, 207)),
      hbox({text("● ") | color(Color::RGB(242, 190, 112)), muted(provider)}),
      muted(model_id.empty() ? "No model selected" : model_id),
      separator() | color(Color::RGB(65, 116, 126)),
      muted("C++ EDITION"),
      muted("Windows CMD / Termux")
    }) | borderRounded | color(Color::RGB(61, 91, 105)) |
         bgcolor(Color::RGB(17, 26, 35)) | size(WIDTH, EQUAL, 29);

    return hbox({sidebar, content | flex}) | bgcolor(Color::RGB(9, 15, 22)) |
           color(Color::RGB(231, 240, 245)) | flex;
  });

  root = CatchEvent(root, [&](Event event) {
    if (event == Event::Character('q') || event == Event::Character('Q') ||
        event == Event::Escape) {
      screen.Exit();
      return true;
    }
    if (event == Event::ArrowRight || event == Event::Character(']')) {
      selected_page = (selected_page + 1) % static_cast<int>(pages.size());
      status = "Page changed";
      return true;
    }
    if (event == Event::ArrowLeft || event == Event::Character('[')) {
      selected_page = (selected_page + static_cast<int>(pages.size()) - 1) %
                      static_cast<int>(pages.size());
      status = "Page changed";
      return true;
    }
    if (event.is_character()) {
      const std::string key = event.character();
      if (key.size() == 1 && key[0] >= '1' && key[0] <= '9') {
        const int index = key[0] - '1';
        if (index < static_cast<int>(pages.size())) {
          selected_page = index;
          status = "Page changed";
          return true;
        }
      }
      if (key == "0") {
        selected_page = 9;
        status = "Page changed";
        return true;
      }
    }
    return false;
  });

  screen.Loop(root);
  return 0;
}
