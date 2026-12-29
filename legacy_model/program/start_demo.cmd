@echo off
cd /d "%~dp0"
if defined CUCUMBER_PYTHON (
  "%CUCUMBER_PYTHON%" demo_server.py
) else (
  python demo_server.py
)
echo.
echo Open http://127.0.0.1:8766 while the server is running.
pause
