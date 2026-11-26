@echo off
pushd "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" server.py
) else if exist "%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe" (
    "%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe" server.py
) else (
    python server.py
)
set "weather_exit=%errorlevel%"
popd
if not "%weather_exit%"=="0" pause
exit /b %weather_exit%
