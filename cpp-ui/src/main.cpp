#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <string>
#include <vector>

#include <ftxui/component/component.hpp>
#include <ftxui/component/screen_interactive.hpp>
#include <ftxui/dom/elements.hpp>

namespace fs = std::filesystem;
using namespace ftxui;

namespace {
const std::vector<std::string> pages = {
    "Dashboard", "AI Chat", "Choose AI", "Agent", "Code Editor",
    "Projects", "Models", "Delete Model", "Roblox Studio", "API Connections",
    "Terminal", "History", "Settings"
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
    if (it->is_symlink(ec)) { if (it->is_directory(ec)) it.disable_recursion_pending(); continue; }
    if (it->is_regular_file(ec)) {
      const auto ext = it->path().extension().string();
      if (ext == ".gguf" || ext == ".bin" || ext == ".safetensors")
        found.push_back(it->path());
    }
  }
  std::sort(found.begin(), found.end());
  return found;
}

Element panel_title(const std::string& title, const std::string& subtitle) {
  return vbox({
    text(title) | bold | color(Color::RGB(205, 170, 255)),
    text(subtitle) | color(Color::Gray50),
    separator() | color(Color::RGB(105, 65, 155))
  });
}
}  // namespace

int main() {
  auto screen = ScreenInteractive::Fullscreen();
  int selected_page = 0;
  int selected_model = 0;
  bool confirm_delete = false;
  std::string status = "Ready • 321 Code AI";
  std::string provider = "OpenAI-compatible";
  std::string model_id = "";
  std::string message;

  auto nav = Menu(&pages, &selected_page);
  auto nav_box = Renderer(nav, [&] {
    return vbox({
      text("321 CODE AI") | bold | color(Color::RGB(210, 170, 255)),
      text("DEVELOPER WORKSPACE") | dim,
      separator(),
      nav->Render() | vscroll_indicator | frame | flex,
      separator(),
      text("C++ UI • Windows / Termux") | dim
    }) | border | color(Color::RGB(115, 75, 170)) | size(WIDTH, EQUAL, 27);
  });

  auto content = Renderer([&] {
    const auto heading = panel_title(pages.at(selected_page),
      "Purple workspace  /  " + pages.at(selected_page));
    Elements body;
    switch (selected_page) {
      case 0:
        body = {text("Welcome back.") | bold,
          text("Your coding workspace, powered by your selected AI."),
          separator(),
          text("Use the navigation to open a workspace."),
          text("Active provider: " + provider),
          text("Model: " + (model_id.empty() ? "Not selected" : model_id))};
        break;
      case 1:
        body = {text("AI CHAT") | bold, text("Chat interface is being connected to the existing AI backend."),
          text("The final C++ screen will include conversation history, multiline input and Send.")};
        break;
      case 2:
        body = {text("AI PROVIDER") | bold,
          text("Provider: " + provider),
          text("Model ID: " + (model_id.empty() ? "Not selected" : model_id)),
          text("Provider/model catalogue and API test controls will be wired to api_catalog.py and api_client.py.")};
        break;
      case 3: body = {text("AGENT"), text("Project analysis, proposed changes and approval controls.")}; break;
      case 4: body = {text("CODE EDITOR"), text("File tree, editor and save controls.")}; break;
      case 5: body = {text("PROJECTS"), text("Open and manage project folders.")}; break;
      case 6: body = {text("INSTALLED MODELS"), text("Model files found: " + std::to_string(find_models().size()))}; break;
      case 7: {
        const auto models = find_models();
        body.push_back(text("DELETE MODEL") | bold);
        body.push_back(text("Models directory: " + (fs::path(data_dir()) / "models").string()));
        if (models.empty()) {
          body.push_back(text("No local model files found."));
        } else {
          body.push_back(text("UP/DOWN: select • ENTER: request deletion • Y: confirm • N: cancel"));
          for (std::size_t i = 0; i < models.size(); ++i) {
            const auto marker = i == static_cast<std::size_t>(selected_model) ? "> " : "  ";
            body.push_back(text(marker + models[i].filename().string() +
                                (i == static_cast<std::size_t>(selected_model) ? "  [SELECTED]" : "")));
            if (i == static_cast<std::size_t>(selected_model))
              body.push_back(text(models[i].string()) | dim);
          }
          body.push_back(text(confirm_delete
              ? "DELETE THIS FILE? Press Y to permanently delete, N to cancel."
              : "No file is changed until you press ENTER and then Y."));
        }
        break;
      }
      case 8: body = {text("ROBLOX STUDIO"), text("Optional Windows-only Roblox Studio MCP connection.")}; break;
      case 9: body = {text("API CONNECTIONS"), text("Manage providers, endpoints, credentials and connection tests.")}; break;
      case 10: body = {text("TERMINAL"), text("Integrated terminal tools.")}; break;
      case 11: body = {text("HISTORY"), text("Previous conversations.")}; break;
      default: body = {text("SETTINGS"), text("Appearance, paths and application preferences.")}; break;
    }
    return vbox({
      heading,
      vbox(std::move(body)) | flex | yframe,
      separator(),
      text(status) | color(Color::RGB(175, 145, 210))
    }) | flex | border | color(Color::RGB(115, 75, 170));
  });

  auto root = Container::Horizontal({nav_box, content});
  root = Renderer(root, [&] {
    return hbox({nav_box->Render(), content->Render()}) |
      bgcolor(Color::RGB(17, 12, 25)) | color(Color::White) | flex;
  });

  root = CatchEvent(root, [&](Event event) {
    if (event == Event::Escape || event == Event::Character('q')) {
      screen.Exit();
      return true;
    }
    if (event == Event::ArrowUp && selected_page == 7) {
      const auto count = find_models().size();
      if (count) selected_model = std::max(0, selected_model - 1);
      return true;
    }
    if (event == Event::ArrowDown && selected_page == 7) {
      const auto count = find_models().size();
      if (count) selected_model = std::min(static_cast<int>(count) - 1, selected_model + 1);
      return true;
    }
    if (event == Event::Return && selected_page == 7) {
      const auto models = find_models();
      if (models.empty()) { status = "No local model files to delete."; return true; }
      selected_model = std::clamp(selected_model, 0, static_cast<int>(models.size()) - 1);
      confirm_delete = true;
      status = "Deletion pending confirmation. Press Y to confirm or N to cancel.";
      return true;
    }
    if ((event == Event::Character('n') || event == Event::Character('N')) &&
        selected_page == 7 && confirm_delete) {
      confirm_delete = false;
      status = "Deletion cancelled. No files were changed.";
      return true;
    }
    if ((event == Event::Character('y') || event == Event::Character('Y')) &&
        selected_page == 7 && confirm_delete) {
      confirm_delete = false;
      const auto models = find_models();
      if (models.empty() || selected_model < 0 ||
          selected_model >= static_cast<int>(models.size())) {
        status = "Model list changed. Refresh the screen and try again.";
        return true;
      }
      const fs::path root = fs::weakly_canonical(fs::path(data_dir()) / "models");
      const fs::path target = fs::weakly_canonical(models[static_cast<std::size_t>(selected_model)]);
      const auto relative = target.lexically_relative(root);
      if (relative.empty() || relative.generic_string().starts_with("..") ||
          !fs::is_regular_file(target) || fs::is_symlink(models[static_cast<std::size_t>(selected_model)])) {
        status = "Blocked: model path is outside the managed models folder.";
        return true;
      }
      std::error_code ec;
      const bool removed = fs::remove(target, ec);
      status = removed && !ec ? "Model file deleted: " + target.filename().string()
                              : "Could not delete model: " + ec.message();
      selected_model = 0;
      return true;
    }
    return false;
  });

  screen.Loop(root);
  return 0;
}
