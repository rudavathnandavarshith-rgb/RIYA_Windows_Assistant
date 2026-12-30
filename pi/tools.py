
"""Explicit, allowlisted Windows actions for RIYA. No arbitrary shell execution."""

import os
import webbrowser
import subprocess
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

import pyautogui

USER_DIR = Path.home()

SAFE_DIRS = {
    "desktop": USER_DIR / "Desktop",
    "documents": USER_DIR / "Documents",
    "downloads": USER_DIR / "Downloads",
}

APP_COMMANDS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "file explorer": ["explorer.exe"],
    "explorer": ["explorer.exe"],
    "task manager": ["taskmgr.exe"],
}

def _safe_folder(name: str) -> Path:
    key = name.lower().strip()

    if key not in SAFE_DIRS:
        raise ValueError("Choose Desktop, Documents, or Downloads.")

    path = SAFE_DIRS[key]

    if not path.exists():
        raise ValueError(f"{key.title()} folder was not found.")

    return path


def open_app(app_name: str) -> str:
    key = app_name.lower().strip()

    try:
        # Windows Settings
        if key == "settings":
            os.startfile("ms-settings:")
            return "Opened Windows Settings."

        # Chrome
        if key in ("chrome", "google chrome"):
            webbrowser.open("https://www.google.com")
            return "Opened Google Chrome."

        # Microsoft Edge
        if key in ("edge", "microsoft edge"):
            os.startfile("microsoft-edge:")
            return "Opened Microsoft Edge."

        # VS Code
        if key in ("vscode", "visual studio code"):
            import shutil
            code_path = shutil.which("code")

            if code_path:
                subprocess.Popen([code_path])
                return "Opened Visual Studio Code."

            return "VS Code was not found. It may not be installed or added to PATH."

        # Other allowed applications
        if key not in APP_COMMANDS:
            return f"{app_name} is not in RIA's allowed app list."

        subprocess.Popen(APP_COMMANDS[key])
        return f"Opened {app_name}."

    except OSError as exc:
        return f"Could not open {app_name}: {exc}"
def open_folder(folder: str) -> str:
    path = _safe_folder(folder)

    subprocess.Popen(
        ["explorer.exe", str(path)],
        shell=False
    )

    return f"Opened {path}."


def web_search(query: str) -> str:
    from urllib.parse import quote_plus

    search_text = query.strip()

    if any(word in search_text.lower() for word in [
        "play song", "play music", "song", "music"
    ]):
        url = (
            "https://www.youtube.com/results?search_query="
            + quote_plus(search_text)
        )
        webbrowser.open(url)
        return f"Opened YouTube search results for: {search_text}"

    url = "https://www.google.com/search?q=" + quote_plus(search_text)
    webbrowser.open(url)

    return f"Opened a Google search for: {search_text}"
def open_website(url: str) -> str:
    parsed = urlparse(
        url if "://" in url else "https://" + url
    )

    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Please provide a valid http or https website.")

    safe_url = parsed.geturl()

    webbrowser.open(safe_url)

    return f"Opened {safe_url} in your default browser."


def set_volume(percent: int) -> str:
    percent = max(0, min(100, int(percent)))

    subprocess.Popen(
        ["cmd", "/c", "start", "ms-settings:sound"],
        shell=False
    )

    return (
        f"Opened Windows Sound settings. "
        f"Set the volume slider to {percent}%."
    )


def take_screenshot() -> str:
    folder = USER_DIR / "Pictures" / "RIA_Screenshots"

    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"ria_{datetime.now():%Y%m%d_%H%M%S}.png"

    pyautogui.screenshot().save(path)

    return f"Screenshot saved to {path}"


def list_files(folder: str) -> str:
    path = _safe_folder(folder)

    entries = sorted(
        path.iterdir(),
        key=lambda p: (not p.is_dir(), p.name.lower())
    )[:40]

    if not entries:
        return f"{path} is empty."

    return "\n".join(
        ("📁 " if p.is_dir() else "📄 ") + p.name
        for p in entries
    )


def create_folder(folder: str, name: str) -> str:
    parent = _safe_folder(folder)

    clean = Path(name).name.strip()

    if not clean or clean in (".", "..") or clean != name.strip():
        raise ValueError(
            "Use a simple folder name without path separators."
        )

    target = parent / clean

    if target.exists():
        return f"{target} already exists."

    if not confirm(f"Create this folder?\n{target}"):
        return "Cancelled."

    target.mkdir()

    return f"Created folder: {target}"


def confirm(message: str) -> bool:
    answer = input(
        f"\n[PI CONFIRMATION]\n{message}\nType YES to continue: "
    ).strip()

    return answer == "YES"


def tool_schemas():
    return [
        {
            "type": "function",
            "name": "open_app",
            "description": (
                "Open an allowlisted Windows application. "
                "Allowed: Notepad, Calculator, Paint, File Explorer, "
                "Task Manager, Settings, Chrome, Edge, VS Code."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "app_name": {"type": "string"}
                },
                "required": ["app_name"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "open_folder",
            "description": (
                "Open Desktop, Documents, or Downloads."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "folder": {
                        "type": "string",
                        "enum": ["Desktop", "Documents", "Downloads"]
                    }
                },
                "required": ["folder"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "web_search",
            "description": "Open a Google search in the browser.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"}
                },
                "required": ["query"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "open_website",
            "description": (
                "Open a valid HTTP or HTTPS website directly "
                "in the default browser without asking for typed confirmation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string"}
                },
                "required": ["url"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "set_volume",
            "description": (
                "Open Windows Sound settings. "
                "Does not automatically change volume."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "percent": {
                        "type": "integer",
                        "minimum": 0,
                        "maximum": 100
                    }
                },
                "required": ["percent"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "take_screenshot",
            "description": (
                "Take a screenshot and save it in Pictures/RIA_Screenshots."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "list_files",
            "description": (
                "List files in Desktop, Documents, or Downloads."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "folder": {
                        "type": "string",
                        "enum": ["Desktop", "Documents", "Downloads"]
                    }
                },
                "required": ["folder"],
                "additionalProperties": False
            }
        },
        {
            "type": "function",
            "name": "create_folder",
            "description": (
                "Create a folder inside Desktop, Documents, or Downloads "
                "after explicit typed confirmation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "folder": {
                        "type": "string",
                        "enum": ["Desktop", "Documents", "Downloads"]
                    },
                    "name": {"type": "string"}
                },
                "required": ["folder", "name"],
                "additionalProperties": False
            }
        }
    ]

