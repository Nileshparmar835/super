@echo off
cd /d "%~dp0"
where g++ >nul || (echo Install 64-bit MinGW-w64 g++ and add its bin directory to PATH first. & pause & exit /b 1)
where ffmpeg >nul || (echo Install FFmpeg with ffprobe and add it to PATH. & pause & exit /b 1)
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt || (pause & exit /b 1)
.venv\Scripts\python.exe build.py %*
pause
