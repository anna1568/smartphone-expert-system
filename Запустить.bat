@echo off
cd /d "%~dp0"
where pythonw.exe >nul 2>nul
if errorlevel 1 goto console
start "" pythonw.exe -B "main.py"
exit /b
:console
py -3 -B main.py
if errorlevel 1 pause
