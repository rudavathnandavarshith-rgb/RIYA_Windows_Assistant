Set WshShell = CreateObject("WScript.Shell")

WshShell.CurrentDirectory = "C:\Users\nanda\Downloads\PI_Windows_Assistant (2)\PI_Windows_Assistant\PI_Windows_Assistant"

Set Env = WshShell.Environment("PROCESS")
Env("GROQ_API_KEY") = WshShell.Environment("USER")("GROQ_API_KEY")

WshShell.Run """C:\Users\nanda\Downloads\PI_Windows_Assistant (2)\PI_Windows_Assistant\PI_Windows_Assistant\.venv_new\Scripts\pythonw.exe"" ria_app.py", 0, False