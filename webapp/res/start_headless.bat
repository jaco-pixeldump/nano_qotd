@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1

where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    py -3 headless_bridge.py %*
    goto :eof
)

where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python headless_bridge.py %*
    goto :eof
)

echo [ERROR] Python 3 not found in PATH. Install Python 3 from https://www.python.org/
pause
exit /b 1
