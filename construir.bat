@echo off
cd /d "%~dp0"
venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --noconsole --onedir --name BaixadorMusicas --collect-all ttkbootstrap --collect-all yt_dlp_ejs --add-data "recursos\ffmpeg;ffmpeg" --add-data "recursos\deno;deno" app.py
pause