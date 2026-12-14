from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QThread, Signal, Qt
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPushButton, QPlainTextEdit, QScrollArea, QSizePolicy, QStackedWidget,
    QVBoxLayout, QWidget, QFormLayout, QSpinBox, QCheckBox
)

APP_NAME = "321 Code"
APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "321Code"
CONFIG_FILE = APP_DIR / "config.json"
MODELS_FILE = APP_DIR / "models.json"


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def write_json(path: Path, data):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


DEFAULT_CONFIG = {
    "base_url": "http://127.0.0.1:8080/v1",
    "model": "local-model",
    "api_key": "",
    "max_files": 20,
    "max_actions": 50,
    "require_approval": True,
    "project_dir": ""
}


class ChatWorker(QObject):
    finished = Signal(str)
    failed = Signal(str)

    def __init__(self, base_url: str, model: str, api_key: str, messages: list):
        super().__init__()
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.messages = messages

    def run(self):
        try:
            url = self.base_url + "/chat/completions"
            payload = json.dumps({
                "model": self.model,
                "messages": self.messages,
                "temperature": 0.6
            }).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = "Bearer " + self.api_key
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=180) as response:
                data = json.loads(response.read().decode("utf-8"))
            answer = data["choices"][0]["message"].get("content", "")
            self.finished.emit(answer or "(Model returned an empty response.)")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1200]
            self.failed.emit(f"API error {exc.code}: {detail}")
        except Exception as exc:
            self.failed.emit(f"Could not reach the model API: {exc}")


class Page(QWidget):
    def __init__(self, title: str, subtitle: str = ""):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 26, 30, 26)
        self.layout.setSpacing(16)
        heading = QLabel(title)
        heading.setObjectName("pageTitle")
        self.layout.addWidget(heading)
        if subtitle:
            sub = QLabel(subtitle)
            sub.setObjectName("muted")
            self.layout.addWidget(sub)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("321 Code")
        self.resize(1240, 800)
        self.setMinimumSize(900, 620)
        self.config = read_json(CONFIG_FILE, DEFAULT_CONFIG.copy())
        for key, value in DEFAULT_CONFIG.items():
            self.config.setdefault(key, value)
        self.models = read_json(MODELS_FILE, [])
        self.chat_messages = []
        self.server = QProcess(self)
        self.server.setProcessChannelMode(QProcess.MergedChannels)
        self.server.readyReadStandardOutput.connect(self.read_server_output)
        self.server.finished.connect(self.server_finished)
        self.worker_thread = None
        self.worker = None
        self.build_ui()
        self.apply_style()
        self.refresh_models()
        self.show_page(0)

    def build_ui(self):
        root = QWidget()
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(228)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 20, 16, 18)
        side.setSpacing(8)

        brand = QHBoxLayout()
        logo = QLabel("321")
        logo.setObjectName("logo")
        brand_text = QVBoxLayout()
        name = QLabel("321 CODE")
        name.setObjectName("brand")
        caption = QLabel("AI DEVELOPMENT STUDIO")
        caption.setObjectName("tiny")
        brand_text.addWidget(name)
        brand_text.addWidget(caption)
        brand.addWidget(logo)
        brand.addLayout(brand_text)
        brand.addStretch()
        side.addLayout(brand)

        status = QLabel("●  WORKSPACE READY")
        status.setObjectName("status")
        side.addWidget(status)
        side.addSpacing(20)

        self.nav = QListWidget()
        self.nav.setObjectName("navigation")
        for label, icon in [
            ("Chat", "✦"), ("Models", "◈"), ("Projects", "▣"),
            ("Terminal", ">_"), ("Settings", "⚙")
        ]:
            item = QListWidgetItem(f"{icon}    {label}")
            self.nav.addItem(item)
        self.nav.currentRowChanged.connect(self.show_page)
        side.addWidget(self.nav, 1)

        side.addWidget(QLabel("321 CODE TEAM"))
        footer = QLabel("YOUR MODELS  •  YOUR RULES")
        footer.setObjectName("tiny")
        side.addWidget(footer)

        self.stack = QStackedWidget()
        self.chat_page = self.make_chat_page()
        self.models_page = self.make_models_page()
        self.projects_page = self.make_projects_page()
        self.terminal_page = self.make_terminal_page()
        self.settings_page = self.make_settings_page()
        for page in [self.chat_page, self.models_page, self.projects_page,
                     self.terminal_page, self.settings_page]:
            self.stack.addWidget(page)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

    def make_chat_page(self):
        page = Page("Welcome to 321 Code", "Your AI coding workspace. Connect a model and start building.")
        top = QHBoxLayout()
        self.chat_model_label = QLabel("MODEL  •  Not connected")
        self.chat_model_label.setObjectName("chip")
        top.addWidget(self.chat_model_label)
        top.addStretch()
        page.layout.addLayout(top)

        self.chat_view = QPlainTextEdit()
        self.chat_view.setReadOnly(True)
        self.chat_view.setObjectName("chatView")
        self.chat_view.setPlaceholderText("Your conversation will appear here…")
        page.layout.addWidget(self.chat_view, 1)

        row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Ask 321 Code to explain, write or debug code…")
        self.chat_input.returnPressed.connect(self.send_message)
        self.send_button = QPushButton("Send  ↗")
        self.send_button.setObjectName("primary")
        self.send_button.clicked.connect(self.send_message)
        row.addWidget(self.chat_input, 1)
        row.addWidget(self.send_button)
        page.layout.addLayout(row)
        hint = QLabel("AI suggestions are not executed automatically. Review code before running it.")
        hint.setObjectName("tiny")
        page.layout.addWidget(hint)
        return page

    def make_models_page(self):
        page = Page("Model Manager", "Import local GGUF files or connect an OpenAI-compatible API.")
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        title = QLabel("YOUR MODELS")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        self.model_list = QListWidget()
        self.model_list.setMinimumHeight(190)
        layout.addWidget(self.model_list)
        actions = QHBoxLayout()
        import_btn = QPushButton("＋  Import GGUF")
        import_btn.setObjectName("primary")
        import_btn.clicked.connect(self.import_gguf)
        remove_btn = QPushButton("Remove selected")
        remove_btn.clicked.connect(self.remove_model)
        actions.addWidget(import_btn)
        actions.addWidget(remove_btn)
        actions.addStretch()
        layout.addLayout(actions)
        page.layout.addWidget(card)

        server_card = QFrame()
        server_card.setObjectName("panel")
        form = QVBoxLayout(server_card)
        heading = QLabel("LOCAL GGUF RUNTIME")
        heading.setObjectName("sectionTitle")
        form.addWidget(heading)
        self.server_path = QLineEdit()
        self.server_path.setPlaceholderText("Path to llama-server.exe")
        browse = QPushButton("Browse")
        browse.clicked.connect(self.browse_server)
        server_row = QHBoxLayout()
        server_row.addWidget(self.server_path, 1)
        server_row.addWidget(browse)
        form.addLayout(server_row)
        self.start_server_btn = QPushButton("▶  Start local model")
        self.start_server_btn.setObjectName("primary")
        self.start_server_btn.clicked.connect(self.start_local_model)
        form.addWidget(self.start_server_btn)
        self.server_log = QPlainTextEdit()
        self.server_log.setReadOnly(True)
        self.server_log.setMaximumHeight(100)
        self.server_log.setPlaceholderText("Local server output…")
        form.addWidget(self.server_log)
        page.layout.addWidget(server_card)
        page.layout.addStretch()
        return page

    def make_projects_page(self):
        page = Page("Projects", "Choose the folder where you keep your code.")
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        layout.addWidget(QLabel("CURRENT WORKSPACE"))
        self.project_path = QLineEdit(self.config.get("project_dir", ""))
        self.project_path.setReadOnly(True)
        row = QHBoxLayout()
        row.addWidget(self.project_path, 1)
        choose = QPushButton("Choose folder")
        choose.setObjectName("primary")
        choose.clicked.connect(self.choose_project)
        row.addWidget(choose)
        layout.addLayout(row)
        self.project_info = QLabel("No project folder selected.")
        self.project_info.setObjectName("muted")
        layout.addWidget(self.project_info)
        page.layout.addWidget(card)
        page.layout.addStretch()
        self.update_project_info()
        return page

    def make_terminal_page(self):
        page = Page("Terminal", "A controlled command area. Commands require confirmation.")
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        info = QLabel("For this first version, terminal commands are limited to safe project-inspection commands.")
        info.setObjectName("muted")
        info.setWordWrap(True)
        layout.addWidget(info)
        self.terminal_output = QPlainTextEdit()
        self.terminal_output.setReadOnly(True)
        self.terminal_output.setPlaceholderText("Command output…")
        layout.addWidget(self.terminal_output)
        self.terminal_command = QComboBox()
        self.terminal_command.setEditable(True)
        self.terminal_command.addItems(["git status", "git log -5 --oneline", "python --version", "dir"])
        run = QPushButton("Run approved command")
        run.setObjectName("primary")
        run.clicked.connect(self.run_safe_command)
        layout.addWidget(self.terminal_command)
        layout.addWidget(run)
        page.layout.addWidget(panel, 1)
        return page

    def make_settings_page(self):
        page = Page("Settings", "Configure your model connection and agent boundaries.")
        panel = QFrame()
        panel.setObjectName("panel")
        form = QFormLayout(panel)
        self.api_url = QLineEdit(self.config["base_url"])
        self.api_model = QLineEdit(self.config["model"])
        self.api_key = QLineEdit(self.config["api_key"])
        self.api_key.setEchoMode(QLineEdit.Password)
        self.max_files = QSpinBox()
        self.max_files.setRange(1, 500)
        self.max_files.setValue(int(self.config["max_files"]))
        self.max_actions = QSpinBox()
        self.max_actions.setRange(1, 1000)
        self.max_actions.setValue(int(self.config["max_actions"]))
        self.approval = QCheckBox("Require approval before agent changes")
        self.approval.setChecked(bool(self.config["require_approval"]))
        form.addRow("API base URL", self.api_url)
        form.addRow("Model name", self.api_model)
        form.addRow("API key (optional)", self.api_key)
        form.addRow("Maximum files per task", self.max_files)
        form.addRow("Maximum actions per task", self.max_actions)
        form.addRow("", self.approval)
        save = QPushButton("Save settings")
        save.setObjectName("primary")
        save.clicked.connect(self.save_settings)
        page.layout.addWidget(panel)
        page.layout.addWidget(save, 0, Qt.AlignLeft)
        note = QLabel("API keys and preferences stay in your local AppData folder, not in this GitHub repository.")
        note.setObjectName("tiny")
        note.setWordWrap(True)
        page.layout.addWidget(note)
        page.layout.addStretch()
        return page

    def apply_style(self):
        self.setStyleSheet("""
            QWidget { background:#0c0a11; color:#eee9f5; font-family:'Segoe UI'; font-size:10pt; }
            #sidebar { background:#100c18; border-right:1px solid #2b2038; }
            #logo { background:#7138c8; color:white; border-radius:10px; padding:8px; font-size:17pt; font-weight:800; }
            #brand { font-size:14pt; font-weight:800; letter-spacing:1px; }
            #tiny { color:#887d98; font-size:8pt; }
            #muted { color:#a99db8; }
            #status { color:#a78bca; font-size:8pt; }
            #pageTitle { font-size:25pt; font-weight:750; }
            #sectionTitle { color:#c8a9f4; font-weight:700; letter-spacing:1px; }
            #navigation { border:0; background:transparent; outline:0; }
            #navigation::item { padding:13px 10px; border-radius:8px; color:#b6aabe; }
            #navigation::item:selected { background:#2a1b3c; color:#e4ccff; border-left:3px solid #a56bea; }
            #panel { background:#15111d; border:1px solid #30243d; border-radius:13px; }
            #chip { background:#21182d; color:#d5b9fa; border:1px solid #493363; border-radius:8px; padding:7px 11px; }
            QLineEdit, QComboBox, QSpinBox { background:#100d16; border:1px solid #3a2c49; border-radius:8px; padding:10px; selection-background-color:#7041a7; }
            QPlainTextEdit, QListWidget { background:#100d16; border:1px solid #30243d; border-radius:9px; padding:9px; }
            QPushButton { background:#241b30; border:1px solid #49365e; border-radius:8px; padding:10px 15px; }
            QPushButton:hover { background:#342348; border-color:#8659b7; }
            QPushButton#primary { background:#7138c8; border:1px solid #8e5cda; color:white; font-weight:700; }
            QPushButton#primary:hover { background:#8450d4; }
            QCheckBox { spacing:9px; }
            QCheckBox::indicator { width:17px; height:17px; }
            QCheckBox::indicator:checked { background:#8a50d1; border:1px solid #b68be8; }
        """)

    def show_page(self, index):
        if index < 0:
            return
        self.stack.setCurrentIndex(index)

    def append_chat(self, speaker, message):
        self.chat_view.appendPlainText(f"{speaker}\n{message}\n")

    def send_message(self):
        prompt = self.chat_input.text().strip()
        if not prompt or (self.worker_thread and self.worker_thread.isRunning()):
            return
        self.chat_input.clear()
        self.append_chat("YOU", prompt)
        self.chat_messages.append({"role": "user", "content": prompt})
        self.send_button.setEnabled(False)
        self.send_button.setText("Thinking…")
        self.worker_thread = QThread()
        self.worker = ChatWorker(
            self.config["base_url"], self.config["model"],
            self.config["api_key"], self.chat_messages[-20:]
        )
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.chat_success)
        self.worker.failed.connect(self.chat_error)
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.failed.connect(self.worker_thread.quit)
        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.start()

    def chat_success(self, answer):
        self.chat_messages.append({"role": "assistant", "content": answer})
        self.append_chat("321 CODE", answer)
        self.finish_chat()

    def chat_error(self, error):
        self.append_chat("CONNECTION ERROR", error)
        self.finish_chat()

    def finish_chat(self):
        self.send_button.setEnabled(True)
        self.send_button.setText("Send  ↗")
        self.worker = None

    def refresh_models(self):
        self.model_list.clear()
        for model in self.models:
            self.model_list.addItem(f"◈  {model.get('name', 'GGUF model')}   ·   {model.get('path', '')}")
        if hasattr(self, "chat_model_label"):
            self.chat_model_label.setText(f"MODEL  •  {self.config['model']}")

    def import_gguf(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import GGUF model", "", "GGUF models (*.gguf)")
        if not path:
            return
        name = Path(path).stem
        if any(m.get("path") == path for m in self.models):
            QMessageBox.information(self, "321 Code", "This model is already in your library.")
            return
        self.models.append({"name": name, "path": path})
        write_json(MODELS_FILE, self.models)
        self.refresh_models()
        QMessageBox.information(self, "GGUF imported", "Model registered locally. It has not been started yet.")

    def remove_model(self):
        row = self.model_list.currentRow()
        if row < 0:
            return
        model = self.models.pop(row)
        write_json(MODELS_FILE, self.models)
        self.refresh_models()
        QMessageBox.information(self, "Model removed", f"Removed from the library. The file was not deleted:\n{model.get('path','')}")

    def browse_server(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select llama-server.exe", "", "Programs (*.exe);;All files (*)")
        if path:
            self.server_path.setText(path)

    def start_local_model(self):
        row = self.model_list.currentRow()
        if row < 0 and self.models:
            row = 0
        if row < 0:
            QMessageBox.warning(self, "No model", "Import a GGUF model first.")
            return
        server_exe = self.server_path.text().strip()
        if not server_exe or not Path(server_exe).is_file():
            QMessageBox.warning(self, "Server not selected", "Select a valid llama-server.exe first.")
            return
        model_path = self.models[row]["path"]
        if not Path(model_path).is_file():
            QMessageBox.warning(self, "Model missing", "The selected GGUF file could not be found.")
            return
        if self.server.state() != QProcess.NotRunning:
            QMessageBox.information(self, "Server running", "Stop the current local server before starting another one.")
            return
        self.server.setProgram(server_exe)
        self.server.setArguments(["--model", model_path, "--host", "127.0.0.1", "--port", "8080", "--ctx-size", "4096"])
        self.server.start()
        self.server_log.appendPlainText("Starting local llama.cpp server on http://127.0.0.1:8080/v1 …")
        self.config["base_url"] = "http://127.0.0.1:8080/v1"
        self.config["model"] = "local-model"
        write_json(CONFIG_FILE, self.config)
        self.refresh_models()

    def read_server_output(self):
        data = bytes(self.server.readAllStandardOutput()).decode("utf-8", errors="replace")
        if data:
            self.server_log.appendPlainText(data.rstrip())

    def server_finished(self, code, status):
        self.server_log.appendPlainText(f"Local server stopped (exit code {code}).")

    def choose_project(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose project folder", self.config.get("project_dir", ""))
        if folder:
            self.config["project_dir"] = folder
            self.project_path.setText(folder)
            write_json(CONFIG_FILE, self.config)
            self.update_project_info()

    def update_project_info(self):
        folder = self.config.get("project_dir", "")
        if hasattr(self, "project_info"):
            if folder and Path(folder).is_dir():
                count = sum(1 for p in Path(folder).iterdir())
                self.project_info.setText(f"Folder ready • {count} items in the project root")
            else:
                self.project_info.setText("No valid project folder selected.")

    def run_safe_command(self):
        command = self.terminal_command.currentText().strip()
        allowed = {"git status", "git log -5 --oneline", "python --version", "dir"}
        if command not in allowed:
            QMessageBox.warning(self, "Command blocked", "This initial version only allows the listed inspection commands.")
            return
        folder = self.config.get("project_dir") or str(Path.home())
        if not QMessageBox.question(self, "Confirm command", f"Run this command in the selected folder?\n\n{command}") == QMessageBox.Yes:
            return
        try:
            result = subprocess.run(command, cwd=folder, shell=True, capture_output=True,
                                    text=True, timeout=20)
            output = result.stdout + result.stderr
            self.terminal_output.appendPlainText(f"> {command}\n{output or '(no output)'}")
        except Exception as exc:
            self.terminal_output.appendPlainText(f"Command error: {exc}")

    def save_settings(self):
        self.config.update({
            "base_url": self.api_url.text().strip(),
            "model": self.api_model.text().strip(),
            "api_key": self.api_key.text(),
            "max_files": self.max_files.value(),
            "max_actions": self.max_actions.value(),
            "require_approval": self.approval.isChecked()
        })
        write_json(CONFIG_FILE, self.config)
        self.refresh_models()
        QMessageBox.information(self, "321 Code", "Settings saved locally.")

    def closeEvent(self, event):
        if self.server.state() != QProcess.NotRunning:
            self.server.terminate()
            if not self.server.waitForFinished(2500):
                self.server.kill()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setFont(QFont("Segoe UI", 10))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
