# PI — Windows AI Laptop Assistant

A local Windows assistant with text + voice input, OpenAI Responses API, and a small set of explicit computer-control tools.

## Safety design
- The API key is read from the `OPENAI_API_KEY` environment variable (never put it in source code).
- PI can only call the tools defined in `pi/tools.py`.
- Destructive or externally consequential actions are not implemented as automatic tools.
- File operations are restricted to your user folders (Desktop, Documents, Downloads) and ask for confirmation.
- Review every action. Do not use this on a shared or work-managed computer without permission.

## 1) Requirements
- Windows 10/11
- Python 3.11 or newer
- An OpenAI API key with API billing/credits enabled

## 2) Install
Open PowerShell in this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3) Set your API key securely
For the current PowerShell window only:
```powershell
$env:OPENAI_API_KEY = "paste-your-key-here"
```
To save it for your Windows user account:
```powershell
[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "paste-your-key-here", "User")
```
Close and reopen PowerShell after setting it persistently. Never share your key, commit it to Git, or paste it into chat.

## 4) Run
```powershell
python main.py
```
Choose text mode or voice mode. Voice input uses your default microphone and may require internet access for speech recognition. If speech recognition is unavailable, text mode still works.

## Commands PI supports
Examples:
- "Open Notepad"
- "Open Chrome"
- "Open the Downloads folder"
- "Search the web for Python decorators"
- "Set volume to 35 percent"
- "Take a screenshot"
- "List files in Downloads"
- "Create a folder named Python Practice in Documents"

PI asks before creating folders and before opening URLs. It does not delete files, send messages, buy things, install software, or execute arbitrary shell commands.

## Configuration
Set `OPENAI_MODEL` to a model available to your API account. Default: `gpt-4.1-mini`.
Example:
```powershell
$env:OPENAI_MODEL = "gpt-4.1-mini"
```

## Troubleshooting
- `OPENAI_API_KEY missing`: set the environment variable and reopen PowerShell.
- `No module named openai`: activate `.venv` and run `pip install -r requirements.txt`.
- Voice errors: install/use a microphone; use text mode if microphone or speech recognition setup is troublesome.
- App not opening: update the app name/command map in `pi/tools.py`.
