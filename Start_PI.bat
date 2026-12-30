@echo off
cd /d "%~dp0"
call .venv_new\Scripts\activate.bat
python main.py
echo.
echo PI stopped. Check the error above.
pause
