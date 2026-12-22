#include <algorithm>
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

#include <nlohmann/json.hpp>
#include <ftxui/component/component.hpp>
#include <ftxui/component/screen_interactive.hpp>
#include <ftxui/dom/elements.hpp>

#ifdef _WIN32
#define NOMINMAX
#include <windows.h>
#ifdef RGB
#undef RGB
#endif
#include <process.h>
#else
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>
#endif

namespace fs = std::filesystem;
using json = nlohmann::json;
using namespace ftxui;

namespace {
const std::vector<std::string> page_names = {
    "Overview", "Chat", "Agent", "Code Editor", "Projects",
    "Models", "API Connections", "Terminal", "History", "Settings", "Roblox Studio"
};
const std::vector<std::string> mobile_names = {
    "Home", "Chat", "Agent", "Editor", "Projects",
    "Models", "API", "Terminal", "History", "Settings", "Roblox"
};

std::string executable_dir;
std::string python_command;
std::atomic<unsigned long long> request_counter{0};
json app_state = json::object();
json providers = json::array();
json model_files = json::array();
json history = json::array();
json project_files = json::array();
json proposal_files = json::array();
std::string project_languages;
std::string system_profile;
std::string chat_log;
std::string status_text = "Uruchamianie...";
bool connected = false;
bool agent_pending = false;
std::atomic<int> animation_frame{0};

Color C(int r, int g, int b) { return Color::RGB(r, g, b); }
Element muted(std::string s) { return text(std::move(s)) | color(C(160, 177, 188)); }
Element accent(std::string s) { return text(std::move(s)) | color(C(104, 220, 190)) | bold; }
Element violet(std::string s) { return text(std::move(s)) | color(C(174, 166, 207)); }
Element amber(std::string s) { return text(std::move(s)) | color(C(245, 183, 111)) | bold; }

Element panel(std::string title, Elements lines) {
  Elements all;
  all.push_back(text(std::move(title)) | bold | color(C(232, 241, 246)));
  all.push_back(separator() | color(C(61, 93, 107)));
  for (auto& line : lines) all.push_back(std::move(line));
  return vbox(std::move(all)) | borderRounded | color(C(74, 112, 142)) |
         bgcolor(C(22, 29, 40)) | flex;
}

std::string get_string(const json& j, const std::string& key, const std::string& fallback = "") {
  if (!j.is_object() || !j.contains(key) || j[key].is_null()) return fallback;
  if (j[key].is_string()) return j[key].get<std::string>();
  return j[key].dump();
}

std::string shell_quote_posix(const std::string& value) {
  std::string out = "'";
  for (char c : value) {
    if (c == '\'') out += "'\\''";
    else out += c;
  }
  out += "'";
  return out;
}

std::string quote_windows(const std::string& value) {
  std::string out = "\"";
  unsigned slashes = 0;
  for (char c : value) {
    if (c == '\\') { ++slashes; continue; }
    if (c == '"') {
      out.append(slashes * 2 + 1, '\\');
      out += '"';
      slashes = 0;
    } else {
      out.append(slashes, '\\');
      slashes = 0;
      out += c;
    }
  }
  out.append(slashes * 2, '\\');
  out += '"';
  return out;
}

std::string python_path() {
  if (!python_command.empty()) return python_command;
  if (const char* env = std::getenv("321_CODE_PYTHON")) {
    if (*env) return env;
  }
#ifdef _WIN32
  return "python.exe";
#else
  return "python";
#endif
}

int spawn_python(const fs::path& script, const fs::path& request, const fs::path& response) {
  const std::string py = python_path();
  const std::string s = script.string(), in = request.string(), out = response.string();
#ifdef _WIN32
  std::vector<const char*> args{py.c_str(), s.c_str(), in.c_str(), out.c_str(), nullptr};
  return static_cast<int>(_spawnv(_P_WAIT, py.c_str(), args.data()));
#else
  pid_t pid = fork();
  if (pid < 0) return -1;
  if (pid == 0) {
    execlp(py.c_str(), py.c_str(), s.c_str(), in.c_str(), out.c_str(), static_cast<char*>(nullptr));
    _exit(127);
  }
  int result = 0;
  if (waitpid(pid, &result, 0) < 0) return -1;
  return WIFEXITED(result) ? WEXITSTATUS(result) : 128;
#endif
}

json rpc(const json& request) {
  static const fs::path temp_root = fs::temp_directory_path() / "321-code-rpc";
  std::error_code ec;
  fs::create_directories(temp_root, ec);
  const auto id = std::to_string(
      std::chrono::steady_clock::now().time_since_epoch().count()) + "-" +
      std::to_string(request_counter.fetch_add(1));
  const fs::path request_file = temp_root / (id + ".request.json");
  const fs::path response_file = temp_root / (id + ".response.json");
  const fs::path script = fs::path(executable_dir) / "backend_rpc.py";
  if (!fs::exists(script)) {
    return {{"ok", false}, {"error", "Nie znaleziono backend_rpc.py obok programu: " + script.string()}};
  }
  try {
    {
      std::ofstream out(request_file, std::ios::binary);
      if (!out) throw std::runtime_error("Nie można utworzyć pliku żądania RPC.");
      out << request.dump(2);
    }
    const int code = spawn_python(script, request_file, response_file);
    if (!fs::exists(response_file)) {
      throw std::runtime_error("Backend nie zwrócił odpowiedzi (kod procesu " + std::to_string(code) + "). Sprawdź Pythona i zależności.");
    }
    std::ifstream in(response_file, std::ios::binary);
    json result;
    in >> result;
    fs::remove(request_file, ec);
    fs::remove(response_file, ec);
    return result;
  } catch (const std::exception& e) {
    fs::remove(request_file, ec);
    fs::remove(response_file, ec);
    return {{"ok", false}, {"error", e.what()}};
  }
}

json call(const json& request) {
  auto result = rpc(request);
  if (!result.value("ok", false)) {
    status_text = get_string(result, "error", "Nieznany błąd backendu.");
    return json::object();
  }
  status_text = "Gotowe";
  return result.value("result", json::object());
}

void refresh_bootstrap() {
  auto data = call({{"action", "bootstrap"}});
  if (data.empty()) return;
  app_state = data.value("config", json::object());
  providers = data.value("providers", json::array());
  model_files = data.value("models", json::array());
  history = data.value("history", json::array());
  connected = app_state.value("connection_ok", false);
  system_profile = data.value("profile", json::object()).dump(2);
  project_files = data.value("project_files", json::array());
  project_languages = data.value("project_languages", json::object()).dump(2);
}

std::string current_provider() { return get_string(app_state, "connection_name", "Nie połączono"); }
std::string current_model() { return get_string(app_state, "model", "Brak aktywnego modelu"); }
std::string json_lines(const json& arr, const std::string& field) {
  std::string out;
  if (!arr.is_array()) return "(brak danych)";
  for (const auto& item : arr) {
    std::string value = item.is_string() ? item.get<std::string>() : get_string(item, field, item.dump());
    out += " • " + value + "\n";
  }
  return out.empty() ? "(pusto)" : out;
}

Component make_labeled_input(const std::string& label, std::string* value,
                             const std::string& placeholder = "") {
  auto input = Input(value, placeholder);
  return Renderer(input, [label, input] {
    return vbox({text(label) | bold | color(C(104, 220, 190)), input->Render()});
  });
}

Element header(const std::string& title, const std::string& subtitle) {
  return vbox({
    text(title) | bold | color(C(241, 247, 250)),
    muted(subtitle),
    separator() | color(C(65, 108, 118))
  });
}

Component styled_button(const std::string& label, std::function<void()> on_click) {
  const bool primary = label.find("WYŚLIJ") != std::string::npos ||
                       label.find("POŁĄCZ") != std::string::npos ||
                       label.find("AKTYWUJ") != std::string::npos ||
                       label.find("ZATWIERDŹ") != std::string::npos;
  const bool model_action = label.find("MODEL") != std::string::npos ||
                            label.find("GGUF") != std::string::npos ||
                            label.find("HUGGING") != std::string::npos;
  const bool navigation = label == "API" || label == "HOME" || label == "CHAT" ||
                          label == "AGT" || label == "EDIT" || label == "PROJ" ||
                          label == "MOD" || label == "TERM" || label == "HIST" ||
                          label == "SETT" || label == "RBLX";
  const bool danger = label.find("USUŃ") != std::string::npos ||
                      label.find("ODŁĄCZ") != std::string::npos ||
                      label.find("WYCZYŚĆ") != std::string::npos;
  const bool discovery = label.find("SZUKAJ") != std::string::npos ||
                         label.find("ODŚWIEŻ") != std::string::npos ||
                         label.find("TESTUJ") != std::string::npos;
  const Color background = primary ? C(24, 76, 65) :
                           danger ? C(83, 42, 52) :
                           model_action ? C(57, 48, 91) :
                           discovery ? C(83, 65, 35) :
                           navigation ? C(31, 65, 87) : C(39, 48, 61);
  const Color foreground = primary ? C(194, 255, 229) :
                           danger ? C(255, 202, 211) :
                           model_action ? C(220, 205, 255) :
                           discovery ? C(255, 225, 169) :
                           navigation ? C(190, 229, 255) : C(211, 222, 234);
  const Color active_background = primary ? C(40, 145, 111) :
                                  danger ? C(157, 69, 86) :
                                  model_action ? C(111, 83, 177) :
                                  discovery ? C(166, 119, 53) :
                                  navigation ? C(42, 124, 166) : C(76, 100, 128);
  const Color active_foreground = C(255, 255, 255);
  auto option = ButtonOption::Animated(background, foreground, active_background, active_foreground);
  return ftxui::Button(label, std::move(on_click), option);
}
} // namespace

int main(int argc, char** argv) {
  (void)argc;
#ifdef _WIN32
  SetConsoleTitleW(L"321 Code AI - C++ Workspace");
  SetConsoleCP(CP_UTF8);
  SetConsoleOutputCP(CP_UTF8);
  HANDLE output_handle = GetStdHandle(STD_OUTPUT_HANDLE);
  DWORD console_mode = 0;
  if (output_handle != INVALID_HANDLE_VALUE && GetConsoleMode(output_handle, &console_mode)) {
    SetConsoleMode(output_handle, console_mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING);
  }
#endif
  fs::path executable = fs::absolute(argv[0]);
  executable_dir = executable.parent_path().string();
  if (executable_dir.empty()) executable_dir = fs::current_path().string();

  auto screen = ScreenInteractive::Fullscreen();
  refresh_bootstrap();
  int selected_page = 0;
  int app_mode = connected ? 1 : 0;
  int setup_tab = 0;

  // Setup fields
  std::string provider_search = get_string(app_state, "api_vendor"), provider_slug = get_string(app_state, "api_vendor");
  json setup_models = json::array();
  std::vector<std::string> setup_model_labels;
  int setup_model_index = 0;
  std::string model_search, model_id = get_string(app_state, "model");
  std::string api_name = get_string(app_state, "connection_name", "Custom API");
  std::string api_url = get_string(app_state, "base_url");
  std::string api_key = get_string(app_state, "api_key");
  std::string api_protocol = get_string(app_state, "api_provider", "openai-compatible");
  std::string hf_link, hf_file, hf_token, local_gguf = get_string(app_state, "model_path");
  std::string setup_feedback = "Wybierz dostawcę API albo przejdź do HF / pliku GGUF.";

  // Workspace fields
  std::string chat_prompt, chat_attachment_path, agent_task, project_path = get_string(app_state, "project_dir");
  std::string editor_path, editor_content, terminal_command = "python --version";
  std::string max_files = std::to_string(app_state.value("max_files", 20));
  std::string max_actions = std::to_string(app_state.value("max_actions", 50));
  bool require_approval = app_state.value("require_approval", true);
  std::string api_search, api_model_search;
  std::string api_name_edit = get_string(app_state, "connection_name");
  std::string api_url_edit = get_string(app_state, "base_url");
  std::string api_key_edit = get_string(app_state, "api_key");
  std::string api_protocol_edit = get_string(app_state, "api_provider", "openai-compatible");
  std::string api_model_edit = get_string(app_state, "model");
  std::string selected_vendor = get_string(app_state, "api_vendor");
  json api_model_rows = json::array();
  std::vector<std::string> api_model_labels;
  int api_model_index = 0;
  std::string managed_model_path;
  std::vector<std::string> model_labels;
  int selected_model_index = 0;
  std::string mcp_name = "Roblox Studio", mcp_command = "npx", mcp_args, mcp_tool_name, mcp_tool_arguments = "{}";
  std::string mcp_status_text = "Nie połączono z serwerem MCP.";
  json mcp_tools = json::array();

  InputOption one_line_option;
  one_line_option.multiline = false;
  InputOption secret_option;
  secret_option.password = true;
  secret_option.multiline = false;
  InputOption multiline_option;
  multiline_option.multiline = true;
  auto provider_search_input = Input(&provider_search, "Szukaj: OpenRouter, Groq, DeepSeek...", one_line_option);
  auto provider_slug_input = Input(&provider_slug, "Slug dostawcy (np. openrouter)", one_line_option);
  auto model_search_input = Input(&model_search, "Filtruj modele...", one_line_option);
  auto model_id_input = Input(&model_id, "Dokładny Model ID", one_line_option);
  auto update_setup_model_labels = [&] {
    setup_model_labels.clear();
    for (const auto& item : setup_models) {
      setup_model_labels.push_back(get_string(item, "label", get_string(item, "id")) + "  •  " + get_string(item, "id"));
    }
    if (setup_model_labels.empty()) setup_model_index = 0;
    else if (setup_model_index >= static_cast<int>(setup_model_labels.size())) setup_model_index = static_cast<int>(setup_model_labels.size()) - 1;
  };
  auto setup_model_menu = Menu(&setup_model_labels, &setup_model_index);
  auto api_name_input = Input(&api_name, "Nazwa połączenia", one_line_option);
  auto api_url_input = Input(&api_url, "https://...", one_line_option);
  auto api_key_input = Input(&api_key, "Klucz API (ukryty)", secret_option);
  auto api_protocol_input = Input(&api_protocol, "openai-compatible / anthropic / gemini / ollama", one_line_option);
  auto hf_link_input = Input(&hf_link, "https://huggingface.co/owner/repository", one_line_option);
  auto hf_file_input = Input(&hf_file, "model-Q4_K_M.gguf (opcjonalnie)", one_line_option);
  auto hf_token_input = Input(&hf_token, "Token HF (opcjonalny)", secret_option);
  auto local_model_input = Input(&local_gguf, "/ścieżka/do/modelu.gguf", one_line_option);

  auto chat_input = Input(&chat_prompt, "Napisz wiadomość i naciśnij Enter lub WYŚLIJ", one_line_option);
  auto chat_attachment_input = Input(&chat_attachment_path, "Ścieżka do pliku lub folderu (opcjonalnie)", one_line_option);
  auto agent_input = Input(&agent_task, "Opisz zmianę, którą ma przygotować agent", one_line_option);
  auto project_input = Input(&project_path, "/ścieżka/do/folderu/projektu", one_line_option);
  auto editor_path_input = Input(&editor_path, "ścieżka względna, np. src/main.cpp", one_line_option);
  auto editor_input = Input(&editor_content, "Treść pliku (wieloliniowa)", multiline_option);
  auto terminal_input = Input(&terminal_command, "Dozwolona komenda diagnostyczna", one_line_option);
  auto max_files_input = Input(&max_files, "20", one_line_option);
  auto max_actions_input = Input(&max_actions, "50", one_line_option);
  auto managed_model_path_input = Input(&managed_model_path, "Ścieżka do GGUF z biblioteki", one_line_option);
  auto update_model_labels = [&] {
    model_labels.clear();
    for (const auto& item : model_files) {
      model_labels.push_back(get_string(item, "name", "Model") + "  •  " + get_string(item, "path"));
    }
    if (model_labels.empty()) selected_model_index = 0;
    else if (selected_model_index >= static_cast<int>(model_labels.size())) selected_model_index = static_cast<int>(model_labels.size()) - 1;
  };
  update_model_labels();
  auto model_menu = Menu(&model_labels, &selected_model_index);
  auto mcp_name_input = Input(&mcp_name, "Nazwa serwera, np. Roblox Studio", one_line_option);
  auto mcp_command_input = Input(&mcp_command, "Komenda, np. npx / node / python", one_line_option);
  auto mcp_args_input = Input(&mcp_args, "Argumenty komendy, np. -y pakiet-mcp", one_line_option);
  auto mcp_tool_input = Input(&mcp_tool_name, "Nazwa narzędzia MCP", one_line_option);
  auto mcp_arguments_input = Input(&mcp_tool_arguments, "Argumenty narzędzia jako JSON", multiline_option);

  auto api_search_input = Input(&api_search, "Szukaj dostawcy", one_line_option);
  auto api_model_search_input = Input(&api_model_search, "Szukaj modelu", one_line_option);
  auto api_name_edit_input = Input(&api_name_edit, "Nazwa", one_line_option);
  auto api_url_edit_input = Input(&api_url_edit, "Base URL", one_line_option);
  auto api_key_edit_input = Input(&api_key_edit, "Klucz API", secret_option);
  auto api_protocol_edit_input = Input(&api_protocol_edit, "Protokół", one_line_option);
  auto api_model_edit_input = Input(&api_model_edit, "Model ID", one_line_option);
  auto update_api_model_labels = [&] {
    api_model_labels.clear();
    for (const auto& item : api_model_rows) {
      api_model_labels.push_back(get_string(item, "label", get_string(item, "id")) + "  •  " + get_string(item, "id"));
    }
    if (api_model_labels.empty()) api_model_index = 0;
    else if (api_model_index >= static_cast<int>(api_model_labels.size())) api_model_index = static_cast<int>(api_model_labels.size()) - 1;
  };
  auto api_model_menu = Menu(&api_model_labels, &api_model_index);

  auto nav = Menu(&page_names, &selected_page);
  std::vector<Component> page_components;

  // Setup / first-run wizard.
  auto provider_load = styled_button("ZAŁADUJ DOSTAWCĘ", [&] {
    const std::string slug = provider_slug.empty() ? provider_search : provider_slug;
    auto data = call({{"action", "providers"}, {"query", slug}});
    auto list = data.value("providers", json::array());
    if (list.empty()) { setup_feedback = "Nie znaleziono dostawcy. Wpisz fragment nazwy lub slug."; return; }
    const auto item = list.front();
    provider_slug = get_string(item, "slug");
    api_name = get_string(item, "name", "Custom API");
    api_url = get_string(item, "base_url");
    api_protocol = get_string(item, "protocol", "openai-compatible");
    selected_vendor = provider_slug;
    setup_feedback = get_string(item, "notes", "Dostawca załadowany.");
    auto models = call({{"action", "models"}, {"provider", provider_slug}});
    setup_models = models.value("models", json::array());
    update_setup_model_labels();
    if (!setup_models.empty()) model_id = get_string(setup_models.front(), "id");
  });
  auto refresh_providers = styled_button("ODŚWIEŻ KATALOG ONLINE", [&] {
    auto data = call({{"action", "refresh_catalog"}});
    if (!data.empty()) {
      providers = data.value("items", json::array());
      setup_feedback = "Katalog odświeżony: " + std::to_string(data.value("providers", 0)) +
                       " dostawców, " + std::to_string(data.value("offers", 0)) + " modeli.";
    }
  });
  auto test_api = styled_button("TESTUJ API I POŁĄCZ", [&] {
    auto result = call({{"action", "test_api"}, {"vendor", provider_slug},
      {"name", api_name}, {"base_url", api_url}, {"model", model_id},
      {"api_key", api_key}, {"protocol", api_protocol}});
    if (!result.empty() && result.value("ok", false)) {
      app_state = result.value("config", app_state);
      connected = true;
      app_mode = 1;
      setup_feedback = "Połączono. " + get_string(result, "answer");
      refresh_bootstrap();
      selected_page = 0;
    } else setup_feedback = status_text;
  });
  auto setup_load_models = styled_button("SZUKAJ MODELI DOSTAWCY", [&] {
    if (provider_slug.empty()) { setup_feedback = "Najpierw załaduj dostawcę."; return; }
    auto data = call({{"action", "models"}, {"provider", provider_slug}, {"query", model_search}});
    setup_models = data.value("models", json::array());
    update_setup_model_labels();
    if (!setup_models.empty()) {
      model_id = get_string(setup_models.front(), "id");
      setup_feedback = "Znaleziono " + std::to_string(setup_models.size()) + " modeli. Wybierz pozycję z listy albo wpisz ID ręcznie.";
    } else setup_feedback = "Brak wyników dla tego filtra."; 
  });
  auto hf_download = styled_button("POBIERZ MODEL Z HUGGING FACE", [&] {
    auto result = call({{"action", "download_hf"}, {"link", hf_link},
      {"filename", hf_file}, {"token", hf_token}});
    if (!result.empty()) {
      model_files = result.value("models", json::array());
      update_model_labels();
      setup_feedback = get_string(result, "note", "Model pobrany do biblioteki.");
      if (result.contains("path")) local_gguf = get_string(result, "path");
    } else setup_feedback = status_text;
  });
  auto hf_activate = styled_button("AKTYWUJ POBRANY MODEL", [&] {
    auto result = call({{"action", "activate_local"}, {"path", local_gguf}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = true;
      app_mode = 1;
      setup_feedback = get_string(result, "answer", "Model lokalny aktywny.");
      selected_page = 0;
    } else setup_feedback = status_text;
  });
  auto local_import = styled_button("DODAJ LOKALNY GGUF DO BIBLIOTEKI", [&] {
    auto result = call({{"action", "import_gguf"}, {"path", local_gguf}});
    if (!result.empty()) {
      model_files = result.value("models", json::array());
      update_model_labels();
      setup_feedback = "Dodano GGUF do biblioteki.";
    } else setup_feedback = status_text;
  });
  auto local_activate = styled_button("TESTUJ I AKTYWUJ GGUF", [&] {
    auto result = call({{"action", "activate_local"}, {"path", local_gguf}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = true;
      app_mode = 1;
      setup_feedback = get_string(result, "answer", "Model lokalny aktywny.");
      selected_page = 0;
    } else setup_feedback = status_text;
  });

  auto select_setup_model = styled_button("UŻYJ WYBRANEGO MODELU", [&] {
    if (setup_model_index >= 0 && setup_model_index < static_cast<int>(setup_models.size())) {
      model_id = get_string(setup_models[static_cast<std::size_t>(setup_model_index)], "id");
      setup_feedback = "Wybrany model: " + model_id;
    }
  });

  auto setup_api = Container::Vertical({
    make_labeled_input("SZUKAJ DOSTAWCY", &provider_search, "OpenRouter, Groq, DeepSeek..."),
    make_labeled_input("IDENTYFIKATOR DOSTAWCY", &provider_slug, "np. openrouter"),
    Container::Horizontal({provider_load, refresh_providers}),
    make_labeled_input("FILTR MODELI", &model_search, "Wpisz nazwę modelu..."),
    setup_load_models,
    Renderer(setup_model_menu, [setup_model_menu] {
      return vbox({text("DOSTĘPNE MODELE") | bold | color(C(174, 196, 220)),
                   setup_model_menu->Render() | vscroll_indicator | yframe | size(HEIGHT, LESS_THAN, 7)});
    }),
    select_setup_model,
    make_labeled_input("MODEL ID", &model_id, "Dokładny identyfikator modelu"),
    make_labeled_input("NAZWA POŁĄCZENIA", &api_name, "Moje API"),
    make_labeled_input("BAZOWY URL", &api_url, "https://..."),
    make_labeled_input("PROTOKÓŁ", &api_protocol, "openai-compatible / anthropic / gemini / ollama"),
    Renderer(api_key_input, [api_key_input] {
      return vbox({text("KLUCZ API") | bold | color(C(104, 220, 190)),
                   api_key_input->Render()});
    }),
    test_api
  });
  auto setup_hf = Container::Vertical({
    make_labeled_input("REPOZYTORIUM HUGGING FACE", &hf_link, "https://huggingface.co/owner/repository"),
    make_labeled_input("NAZWA PLIKU GGUF", &hf_file, "model-Q4_K_M.gguf (opcjonalnie)"),
    make_labeled_input("TOKEN HUGGING FACE", &hf_token, "Token HF (opcjonalny)"),
    hf_download, hf_activate
  });
  auto setup_local = Container::Vertical({
    make_labeled_input("ŚCIEŻKA DO PLIKU GGUF", &local_gguf, "/ścieżka/do/modelu.gguf"),
    local_import, local_activate
  });
  auto setup_tabs = Container::Tab({setup_api, setup_hf, setup_local}, &setup_tab);
  auto setup_tab_api = styled_button("API", [&] { setup_tab = 0; });
  auto setup_tab_hf = styled_button("HUGGING FACE", [&] { setup_tab = 1; });
  auto setup_tab_local = styled_button("LOCAL GGUF", [&] { setup_tab = 2; });
  auto setup_tab_buttons = Container::Horizontal({setup_tab_api, setup_tab_hf, setup_tab_local});
  auto setup_event_tree = Container::Vertical({setup_tab_buttons, setup_tabs});
  auto setup_component = Renderer(setup_event_tree, [&] {
    auto setup_tabs_bar = hbox({
      setup_tab_api->Render(), setup_tab_hf->Render(), setup_tab_local->Render()
    }) | borderRounded | color(C(78, 124, 159)) | bgcolor(C(25, 35, 51));
    auto setup_status = vbox({
      text("STATUS POŁĄCZENIA") | bold | color(C(232, 241, 246)),
      separator() | color(C(61, 93, 107)),
      text(setup_feedback) | color(C(255, 202, 132)),
      muted("Dostawcy w katalogu: " + std::to_string(providers.size()))
    }) | borderRounded | color(C(74, 112, 142)) | bgcolor(C(22, 29, 40));
    auto setup_hint = hbox({
      text("KROK 01") | bold | color(C(255, 190, 118)),
      separator() | color(C(61, 93, 107)),
      accent("WYBIERZ ŹRÓDŁO MODELU"),
      filler(),
      muted("API  /  HF  /  GGUF")
    });
    return vbox({
      header("321 CODE AI", "KONFIGURACJA MODELU   /   KROK 1 Z 2"),
      setup_hint,
      setup_tabs_bar,
      setup_tabs->Render() | size(HEIGHT, LESS_THAN, 24) | yframe,
      separator() | color(C(61, 93, 107)),
      setup_status
    }) | flex | yframe;
  });
  // Setup is a separate first-run screen, not a workspace tab.

  // Overview
  auto overview = Renderer([&] {
    const bool narrow = Terminal::Size().dimx < 105;
    auto connection_card = panel("AKTYWNE POŁĄCZENIE", {
      accent(current_provider()), text(current_model()) | color(C(220, 232, 236)),
      connected ? accent("● POŁĄCZONO") : amber("● BRAK POŁĄCZENIA")
    });
    auto models_card = panel("BIBLIOTEKA MODELI", {
      accent(std::to_string(model_files.size()) + " zapisanych modeli"),
      muted("Pliki modelu nie są usuwane przy odłączeniu.")
    });
    auto chat_card = panel("CZAT AI", {text("Rozmawiaj z wybranym modelem."), violet("Przejdź do zakładki Chat.")});
    auto agent_card = panel("AGENT", {text("Analiza projektu i propozycje zmian."), violet("Zatwierdzenie wymagane przed zapisem.")});
    auto editor_card = panel("EDYTOR", {text("Otwieranie i zapisywanie plików."), violet("Zmiany pozostają pod Twoją kontrolą.")});
    Element first_row = narrow ? vbox({connection_card, models_card}) : hbox({connection_card, models_card});
    Element second_row = narrow ? vbox({chat_card, agent_card, editor_card}) : hbox({chat_card, agent_card, editor_card});
    return vbox({
      header("WITAJ W 321 CODE", "Twoje środowisko programistyczne AI • C++ / Windows CMD / Termux"),
      first_row | flex,
      second_row | flex,
      panel("SPRZĘT I ŚRODOWISKO", {muted(system_profile)}),
      panel("STATUS", {muted(status_text)})
    }) | flex | yframe;
  });
  page_components.push_back(overview);

  // Chat
  auto send_chat = styled_button("WYŚLIJ", [&] {
    if (chat_prompt.empty()) return;
    chat_log += "\n\nTY  › " + chat_prompt + "\n\n321 CODE AI  › ";
    auto result = call({{"action", "chat"}, {"prompt", chat_prompt}, {"attachment", chat_attachment_path}});
    if (!result.empty()) {
      chat_log += get_string(result, "answer", "(pusta odpowiedź)");
      history = result.value("history", history);
    } else chat_log += "BŁĄD: " + status_text;
    chat_prompt.clear();
    chat_attachment_path.clear();
  });
  auto clear_chat = styled_button("NOWA ROZMOWA", [&] {
    auto result = call({{"action", "clear_history"}});
    if (!result.empty()) { history = json::array(); chat_log.clear(); status_text = "Historia wyczyszczona."; }
  });
  for (const auto& item : history) {
    const auto role = get_string(item, "role");
    chat_log += (role == "user" ? "\n\nTY  › " : "\n\n321 CODE AI  › ") + get_string(item, "content");
  }
  auto chat_page = Container::Vertical({chat_attachment_input, chat_input, send_chat, clear_chat});
  page_components.push_back(Renderer(chat_page, [&] {
    return vbox({
      header("AI CHAT", current_provider() + "  •  " + current_model()),
      panel("ROZMOWA", {paragraph(chat_log.empty() ? "Historia pojawi się tutaj po wysłaniu pierwszej wiadomości." : chat_log)}) | flex,
      chat_attachment_input->Render(),
      hbox({chat_input->Render() | flex, send_chat->Render()}),
      hbox({clear_chat->Render(), muted("Wiadomości są zapisywane lokalnie.")})
    }) | flex;
  }));

  // Agent
  auto run_agent = styled_button("ANALIZUJ I PRZYGOTUJ PROPOZYCJĘ", [&] {
    auto result = call({{"action", "agent_propose"}, {"project", project_path}, {"task", agent_task}});
    if (!result.empty()) {
      proposal_files = result.value("files", json::array());
      agent_pending = !proposal_files.empty();
      status_text = get_string(result, "summary", "Propozycja przygotowana.");
    }
  });
  auto apply_agent = styled_button("ZATWIERDŹ I ZAPISZ ZMIANY", [&] {
    if (!agent_pending) { status_text = "Brak propozycji do zastosowania."; return; }
    auto result = call({{"action", "agent_apply"}});
    if (!result.empty()) {
      agent_pending = false;
      status_text = "Zapisano plików: " + std::to_string(result.value("count", 0)) +
                    ". Kopia: " + get_string(result, "backup", "brak");
      auto scan = call({{"action", "project_scan"}, {"path", project_path}});
      project_files = scan.value("files", project_files);
    }
  });
  auto agent_page = Container::Vertical({project_input, agent_input, run_agent, apply_agent});
  page_components.push_back(Renderer(agent_page, [&] {
    Elements rows;
    rows.push_back(muted("Folder projektu: " + project_path));
    rows.push_back(muted("Zadanie: " + agent_task));
    rows.push_back(agent_pending ? amber("PROPOZYCJA OCZEKUJE NA TWOJĄ ZGODĘ") : muted("Brak oczekującej propozycji."));
    for (const auto& item : proposal_files) {
      rows.push_back(text((item.value("exists", false) ? "UPDATE  " : "CREATE  ") +
        get_string(item, "path")) | color(C(104, 220, 190)));
    }
    return vbox({
      header("AGENT PROGRAMISTYCZNY", "Analiza → propozycja → kontrola → zatwierdzenie"),
      project_input->Render(), agent_input->Render(),
      hbox({run_agent->Render(), apply_agent->Render()}),
      panel("PROPOZYCJA ZMIAN", std::move(rows)) | flex,
      muted("Agent nie uruchamia wygenerowanego kodu. Pliki są zapisywane dopiero po Twoim zatwierdzeniu.")
    }) | flex;
  }));

  // Code editor
  auto open_file = styled_button("OTWÓRZ PLIK", [&] {
    auto result = call({{"action", "read_file"}, {"project", project_path}, {"path", editor_path}});
    if (!result.empty()) editor_content = get_string(result, "content");
  });
  auto save_file = styled_button("ZAPISZ PLIK", [&] {
    auto result = call({{"action", "write_file"}, {"project", project_path},
      {"path", editor_path}, {"content", editor_content}, {"overwrite", true}});
    if (!result.empty()) {
      project_files = result.value("files", project_files);
      status_text = "Zapisano: " + editor_path;
    }
  });
  auto editor_page = Container::Vertical({project_input, editor_path_input, open_file, editor_input, save_file});
  page_components.push_back(Renderer(editor_page, [&] {
    return vbox({
      header("EDYTOR KODU", "Otwieraj i zapisuj wieloliniowe pliki w wybranym projekcie"),
      project_input->Render(),
      editor_path_input->Render(),
      hbox({open_file->Render(), save_file->Render()}),
      editor_input->Render() | flex,
      muted("Edytor obsługuje wiele linii; przy bardzo dużych plikach wygodniejszy może być edytor zewnętrzny.")
    }) | flex;
  }));

  // Projects
  auto scan_project = styled_button("SKANUJ PROJEKT", [&] {
    auto result = call({{"action", "set_project"}, {"path", project_path}});
    if (!result.empty()) {
      project_files = result.value("files", json::array());
      project_languages = result.value("languages", json::object()).dump(2);
      status_text = "Projekt: " + get_string(result, "path");
    }
  });
  auto projects_page = Container::Vertical({project_input, scan_project});
  page_components.push_back(Renderer(projects_page, [&] {
    Elements rows;
    rows.push_back(muted("Folder: " + project_path));
    rows.push_back(violet("Języki projektu:"));
    rows.push_back(muted(project_languages));
    for (const auto& item : project_files) rows.push_back(text("  • " + item.get<std::string>()));
    return vbox({
      header("PROJEKTY", "Wybierz folder, przejrzyj pliki i ustaw kontekst agenta"),
      project_input->Render(), scan_project->Render(),
      panel("PLIKI PROJEKTU", std::move(rows)) | flex
    }) | flex;
  }));

  // Models
  auto refresh_models = styled_button("ODŚWIEŻ BIBLIOTEKĘ", [&] {
    auto result = call({{"action", "models"}});
    if (!result.empty()) { model_files = result.value("models", model_files); update_model_labels(); }
  });
  auto detach_model = styled_button("ODŁĄCZ AKTYWNY MODEL", [&] {
    auto result = call({{"action", "detach_model"}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = false;
      app_mode = 0;
      status_text = "Model odłączony. Pliki modeli pozostają na dysku.";
      selected_page = 0;
    }
  });
  auto activate_saved_model = styled_button("AKTYWUJ GGUF", [&] {
    const std::string selected_path = !managed_model_path.empty() ? managed_model_path :
      (selected_model_index >= 0 && selected_model_index < static_cast<int>(model_files.size())
        ? get_string(model_files[static_cast<std::size_t>(selected_model_index)], "path") : "");
    auto result = call({{"action", "activate_local"}, {"path", selected_path}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = true;
      app_mode = 1;
      status_text = get_string(result, "answer", "Model lokalny aktywny.");
    }
  });
  auto models_page = Container::Vertical({refresh_models, detach_model, model_menu, managed_model_path_input, activate_saved_model});
  page_components.push_back(Renderer(models_page, [&] {
    Elements rows;
    for (const auto& item : model_files) {
      rows.push_back(accent(get_string(item, "name", "Model")));
      rows.push_back(muted(get_string(item, "path")));
    }
    if (rows.empty()) rows.push_back(muted("Biblioteka jest pusta."));
    return vbox({
      header("MODELE", "Zarządzaj lokalną biblioteką. Odłączenie nie usuwa plików."),
      hbox({refresh_models->Render(), detach_model->Render()}),
      panel("ZAPISANE MODELE", std::move(rows)) | flex,
      text("WYBIERZ MODEL Z LISTY") | bold | color(C(169, 180, 202)),
      model_menu->Render() | size(HEIGHT, LESS_THAN, 9),
      managed_model_path_input->Render(),
      activate_saved_model->Render()
    }) | flex;
  }));

  // API Connections
  auto load_api_vendor = styled_button("ZAŁADUJ DANE DOSTAWCY", [&] {
    auto data = call({{"action", "providers"}, {"query", api_search}});
    auto list = data.value("providers", json::array());
    if (list.empty()) { status_text = "Nie znaleziono dostawcy."; return; }
    const auto item = list.front();
    selected_vendor = get_string(item, "slug");
    api_name_edit = get_string(item, "name");
    api_url_edit = get_string(item, "base_url");
    api_protocol_edit = get_string(item, "protocol");
    auto models = call({{"action", "models"}, {"provider", selected_vendor}, {"query", api_model_search}});
    api_model_rows = models.value("models", json::array());
    update_api_model_labels();
    if (!api_model_rows.empty()) api_model_edit = get_string(api_model_rows.front(), "id");
    status_text = get_string(item, "notes", "Dane dostawcy załadowane.");
  });
  auto search_api_models = styled_button("SZUKAJ MODELI DOSTAWCY", [&] {
    if (selected_vendor.empty()) { status_text = "Najpierw załaduj dostawcę API."; return; }
    auto data = call({{"action", "models"}, {"provider", selected_vendor}, {"query", api_model_search}});
    api_model_rows = data.value("models", json::array());
    update_api_model_labels();
    if (!api_model_rows.empty()) {
      api_model_edit = get_string(api_model_rows.front(), "id");
      status_text = "Znaleziono modeli: " + std::to_string(api_model_rows.size());
    } else status_text = "Brak modeli dla tego filtra.";
  });
  auto choose_api_model = styled_button("UŻYJ WYBRANEGO MODELU", [&] {
    if (api_model_index >= 0 && api_model_index < static_cast<int>(api_model_rows.size())) {
      api_model_edit = get_string(api_model_rows[static_cast<std::size_t>(api_model_index)], "id");
      status_text = "Wybrany model: " + api_model_edit;
    }
  });
  auto test_api_edit = styled_button("TESTUJ I POŁĄCZ", [&] {
    auto result = call({{"action", "test_api"}, {"vendor", selected_vendor},
      {"name", api_name_edit}, {"base_url", api_url_edit}, {"model", api_model_edit},
      {"api_key", api_key_edit}, {"protocol", api_protocol_edit}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = true;
      app_mode = 1;
      status_text = "Połączenie API aktywne.";
    }
  });
  auto save_api_edit = styled_button("ZAPISZ USTAWIENIA API", [&] {
    auto result = call({{"action", "save_api"}, {"vendor", selected_vendor},
      {"name", api_name_edit}, {"base_url", api_url_edit}, {"model", api_model_edit},
      {"api_key", api_key_edit}, {"protocol", api_protocol_edit}});
    if (!result.empty()) {
      app_state = result.value("config", app_state);
      connected = false;
      app_mode = 0;
      status_text = "Ustawienia zapisane. Wykonaj test połączenia.";
    }
  });
  auto api_page = Container::Vertical({
    api_search_input, load_api_vendor, api_model_search_input, search_api_models, api_model_menu, choose_api_model, api_name_edit_input,
    api_url_edit_input, api_model_edit_input, api_protocol_edit_input, api_key_edit_input,
    test_api_edit, save_api_edit
  });
  page_components.push_back(Renderer(api_page, [&] {
    return vbox({
      header("POŁĄCZENIA API", "Katalog dostawców, wyszukiwanie modeli i własny endpoint"),
      api_search_input->Render(), load_api_vendor->Render(),
      api_model_search_input->Render(), search_api_models->Render(),
      panel("WYBIERZ MODEL", {api_model_menu->Render() | size(HEIGHT, LESS_THAN, 7), choose_api_model->Render()}),
      api_name_edit_input->Render(), api_url_edit_input->Render(),
      api_model_edit_input->Render(), api_protocol_edit_input->Render(),
      api_key_edit_input->Render(),
      hbox({test_api_edit->Render(), save_api_edit->Render()}),
      muted("Wybrany dostawca: " + selected_vendor)
    }) | flex;
  }));

  // Terminal
  auto run_terminal = styled_button("URUCHOM DOZWOLONĄ DIAGNOSTYKĘ", [&] {
    auto result = call({{"action", "terminal"}, {"command", terminal_command}});
    if (!result.empty()) status_text = get_string(result, "output", "") +
      "\nKod wyjścia: " + std::to_string(result.value("exit_code", 0));
  });
  auto terminal_page = Container::Vertical({terminal_input, run_terminal});
  page_components.push_back(Renderer(terminal_page, [&] {
    return vbox({
      header("TERMINAL", "Ograniczone komendy diagnostyczne — bez dowolnego wykonywania poleceń"),
      terminal_input->Render(), run_terminal->Render(),
      panel("WYNIK", {paragraph(status_text)}) | flex,
      muted("Dozwolone: git status, git log -5 --oneline, python --version, py --version, ls -la, dir.")
    }) | flex;
  }));

  // History
  auto refresh_history = styled_button("ODŚWIEŻ HISTORIĘ", [&] { refresh_bootstrap(); });
  auto clear_history_button = styled_button("WYCZYŚĆ HISTORIĘ", [&] {
    auto result = call({{"action", "clear_history"}});
    if (!result.empty()) history = json::array();
  });
  auto history_page = Container::Vertical({refresh_history, clear_history_button});
  page_components.push_back(Renderer(history_page, [&] {
    Elements rows;
    for (const auto& item : history) {
      const auto role = get_string(item, "role");
      rows.push_back(text((role == "user" ? "TY  › " : "AI  › ") + get_string(item, "content")) |
                      color(role == "user" ? C(240, 190, 117) : C(169, 180, 202)));
    }
    if (rows.empty()) rows.push_back(muted("Brak zapisanej historii."));
    return vbox({
      header("HISTORIA", "Ostatnie rozmowy zapisane lokalnie"),
      hbox({refresh_history->Render(), clear_history_button->Render()}),
      panel("ROZMOWY", std::move(rows)) | flex
    }) | flex;
  }));

  // Settings
  auto save_settings = styled_button("ZAPISZ USTAWIENIA", [&] {
    try {
      auto result = call({{"action", "settings"},
        {"max_files", std::stoi(max_files)}, {"max_actions", std::stoi(max_actions)},
        {"require_approval", require_approval}});
      if (!result.empty()) app_state = result.value("config", app_state);
    } catch (...) { status_text = "Limity muszą być liczbami."; }
  });
  auto settings_page = Container::Vertical({max_files_input, max_actions_input, save_settings});
  page_components.push_back(Renderer(settings_page, [&] {
    return vbox({
      header("USTAWIENIA", "Limity pracy agenta i wykryte środowisko"),
      max_files_input->Render(), max_actions_input->Render(),
      save_settings->Render(),
      panel("SYSTEM", {muted(system_profile)}),
      muted("Zatwierdzanie zmian agenta jest zawsze wymagane w tej wersji.")
    }) | flex;
  }));

  auto mcp_connect_button = styled_button("POŁĄCZ SERWER MCP", [&] {
    auto result = call({{"action", "mcp_connect"}, {"name", mcp_name}, {"command", mcp_command}, {"args", mcp_args}});
    if (!result.empty()) {
      mcp_tools = result.value("tools", json::array());
      mcp_status_text = "Połączono. Dostępne narzędzia: " + std::to_string(mcp_tools.size());
    } else mcp_status_text = status_text;
  });
  auto mcp_refresh_button = styled_button("ODŚWIEŻ STATUS I NARZĘDZIA", [&] {
    auto result = call({{"action", "mcp_status"}});
    if (!result.empty()) {
      mcp_tools = result.value("tools", json::array());
      mcp_status_text = "Aktywne serwery: " + std::to_string(result.value("servers", json::array()).size()) +
                        " • Narzędzia: " + std::to_string(mcp_tools.size());
    } else mcp_status_text = status_text;
  });
  auto mcp_disconnect_button = styled_button("ROZŁĄCZ SERWER", [&] {
    auto result = call({{"action", "mcp_disconnect"}, {"name", mcp_name}});
    if (!result.empty()) mcp_status_text = "Serwer rozłączony.";
    else mcp_status_text = status_text;
  });
  auto mcp_call_button = styled_button("WYWOŁAJ NARZĘDZIE", [&] {
    try {
      auto args = json::parse(mcp_tool_arguments.empty() ? "{}" : mcp_tool_arguments);
      auto result = call({{"action", "mcp_call"}, {"server", mcp_name}, {"tool", mcp_tool_name}, {"arguments", args}});
      if (!result.empty()) mcp_status_text = result.dump(2);
      else mcp_status_text = status_text;
    } catch (const std::exception& e) { mcp_status_text = std::string("Nieprawidłowy JSON: ") + e.what(); }
  });
  auto roblox_page = Container::Vertical({
    mcp_name_input, mcp_command_input, mcp_args_input, mcp_connect_button,
    mcp_refresh_button, mcp_disconnect_button, mcp_tool_input, mcp_arguments_input, mcp_call_button
  });
  page_components.push_back(Renderer(roblox_page, [&] {
    Elements tools;
    for (const auto& item : mcp_tools) {
      const auto& fn = item.value("function", json::object());
      tools.push_back(accent(get_string(fn, "name", "tool")));
      tools.push_back(muted(get_string(fn, "description")));
    }
    if (tools.empty()) tools.push_back(muted("Brak narzędzi. Połącz serwer MCP i odśwież listę."));
    return vbox({
      header("ROBLOX STUDIO • MCP", "Połącz lokalny serwer narzędzi i wywołuj funkcje MCP z poziomu C++."),
      panel("KONFIGURACJA SERWERA", {
        mcp_name_input->Render(), mcp_command_input->Render(), mcp_args_input->Render(),
        hbox({mcp_connect_button->Render(), mcp_refresh_button->Render(), mcp_disconnect_button->Render()})
      }),
      panel("DOSTĘPNE NARZĘDZIA", std::move(tools)) | flex,
      panel("WYWOŁANIE NARZĘDZIA", {
        mcp_tool_input->Render(), mcp_arguments_input->Render(), mcp_call_button->Render()
      }),
      panel("STATUS / WYNIK", {paragraph(mcp_status_text)}) | flex,
      muted("MCP działa lokalnie przez 127.0.0.1. Serwery uruchamiaj tylko wtedy, gdy im ufasz.")
    }) | flex;
  }));

  auto tabs = Container::Tab(page_components, &selected_page);
  auto mobile_nav_row_1 = Container::Horizontal({
    styled_button("HOME", [&] { selected_page = 0; }),
    styled_button("CHAT", [&] { selected_page = 0; }),
    styled_button("AGT", [&] { selected_page = 2; }),
    styled_button("EDIT", [&] { selected_page = 3; })
  });
  auto mobile_nav_row_2 = Container::Horizontal({
    styled_button("PROJ", [&] { selected_page = 4; }),
    styled_button("MOD", [&] { selected_page = 5; }),
    styled_button("API", [&] { selected_page = 6; }),
    styled_button("TERM", [&] { selected_page = 7; })
  });
  auto mobile_nav_row_3 = Container::Horizontal({
    styled_button("HIST", [&] { selected_page = 8; }),
    styled_button("SETT", [&] { selected_page = 9; }),
    styled_button("RBLX", [&] { selected_page = 10; })
  });
  auto mobile_nav = Container::Vertical({mobile_nav_row_1, mobile_nav_row_2, mobile_nav_row_3});
  auto quit_button = styled_button("WYJDŹ", [&] { screen.Exit(); });
  const bool narrow_at_start = Terminal::Size().dimx < 140;
  auto workspace_container = narrow_at_start
    ? Container::Vertical({mobile_nav, tabs, quit_button})
    : Container::Vertical({nav, tabs, quit_button});
  auto setup_container = Container::Vertical({setup_component, quit_button});
  auto root_container = Container::Tab({setup_container, workspace_container}, &app_mode);
  auto root = Renderer(root_container, [&] {
    // First-run setup is a separate full-screen experience. The workspace is
    // shown only after a provider or local model has actually been activated.
    if (app_mode == 0) {
      return vbox({
        setup_component->Render() | flex,
        separator() | color(C(72, 105, 137)),
        hbox({muted("321 CODE AI  •  KONFIGURACJA"), filler(), quit_button->Render()})
      }) | bgcolor(C(13, 19, 29)) | color(C(235, 241, 250)) | flex;
    }
    const bool narrow = narrow_at_start;
    const int pulse = animation_frame.load() % 4;
    const Color live_color = pulse == 0 ? C(104, 220, 190) : pulse == 1 ? C(100, 177, 207) : pulse == 2 ? C(245, 183, 111) : C(174, 166, 207);
    const Element live_indicator = text("●") | color(live_color);
    Elements content_rows;
    if (!narrow) {
      content_rows.push_back(
        hbox({live_indicator, text("321") | bold | color(C(104, 220, 190)),
              text(" CODE  /  AI WORKSPACE") | bold | color(C(235, 243, 247)),
              filler(), connected ? accent("● CONNECTED") : amber("● SETUP REQUIRED"),
              quit_button->Render()}) |
        borderRounded | bgcolor(C(21, 33, 43))
      );
    }
    content_rows.push_back(tabs->Render() | flex | yframe);
    content_rows.push_back(separator() | color(C(58, 101, 111)));
    content_rows.push_back(hbox({muted(status_text), filler(),
      narrow ? quit_button->Render() : muted("Menu ↑/↓ • ENTER • WYJDŹ")}));
    auto content = vbox(std::move(content_rows)) | flex;

    if (narrow) {
      return vbox({
        hbox({live_indicator, text("321 CODE") | bold | color(C(104, 220, 190)),
              filler(), text(mobile_names[static_cast<std::size_t>(selected_page)]) | bold |
              color(C(169, 180, 202))}),
        mobile_nav->Render(),
        content | flex
      }) | bgcolor(C(13, 19, 29)) | color(C(235, 241, 250)) | flex;
    }
    return hbox({
      vbox({
        text("321 CODE") | bold | color(C(104, 220, 190)),
        muted("DEVELOPER WORKSPACE"),
        separator() | color(C(58, 101, 111)),
        text("WORKSPACE") | bold | color(C(104, 220, 190)),
        nav->Render() | vscroll_indicator | frame | flex,
        separator() | color(C(58, 101, 111)),
        connected ? accent("● MODEL ONLINE") : amber("● NOT CONNECTED"),
        muted(current_provider()),
        muted(current_model())
      }) | size(WIDTH, EQUAL, 27) | borderRounded | bgcolor(C(17, 29, 38)),
      content | flex
    }) | bgcolor(C(13, 19, 29)) | color(C(235, 241, 250)) | flex;
  });


  std::atomic<bool> animate{true};
  std::thread animation_thread([&] {
    while (animate.load()) {
      std::this_thread::sleep_for(std::chrono::milliseconds(520));
      screen.Post([&] { animation_frame.fetch_add(1); });
    }
  });
  screen.TrackMouse(true);
  screen.Loop(root);
  animate.store(false);
  if (animation_thread.joinable()) animation_thread.join();
  return 0;
}
