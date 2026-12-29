@echo off
echo Starting service and loading model, please wait...
echo When you see "Application startup complete." below:
echo   - Local access:  http://127.0.0.1:8765
echo   - Phone access:  http://YOUR_PC_IP:8765 (same WiFi, run ipconfig to find IP)
echo.
"D:\yolo\envs\cucumber-yolo\python.exe" -m uvicorn app.main:app --app-dir "%~dp0." --host 0.0.0.0 --port 8765
pause