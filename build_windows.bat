@echo off
setlocal
cd /d "%~dp0"

echo Installing FIELDKIT build dependencies...
py -3 -m pip install --upgrade pip
if errorlevel 1 goto :failed
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo Building the standalone FIELDKIT desktop application...
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name FIELDKIT --icon "icons\fieldkit.ico" --collect-all webview --collect-all clr_loader --collect-all pythonnet tool_hub.py
if errorlevel 1 goto :failed

echo.
echo Build complete: %~dp0dist\FIELDKIT.exe
echo Copy FIELDKIT.exe to another Windows PC with Microsoft Edge WebView2 Runtime installed.
pause
exit /b 0

:failed
echo.
echo Build failed. Read the error above and make sure Python 3.10+ is installed.
pause
exit /b 1
