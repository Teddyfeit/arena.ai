@echo off
setlocal
cd /d "%~dp0"

echo Checking for Microsoft Edge WebView2 Runtime...
set "WEBVIEW2_INSTALLED="
for /d %%D in ("%ProgramFiles(x86)%\Microsoft\EdgeWebView\Application\*") do if exist "%%~fD\msedgewebview2.exe" set "WEBVIEW2_INSTALLED=1"
for /d %%D in ("%ProgramFiles%\Microsoft\EdgeWebView\Application\*") do if exist "%%~fD\msedgewebview2.exe" set "WEBVIEW2_INSTALLED=1"
for /d %%D in ("%LOCALAPPDATA%\Microsoft\EdgeWebView\Application\*") do if exist "%%~fD\msedgewebview2.exe" set "WEBVIEW2_INSTALLED=1"
if defined WEBVIEW2_INSTALLED goto :webview_ready
set "WEBVIEW2_SETUP=%TEMP%\MicrosoftEdgeWebview2Setup.exe"
echo Downloading and silently installing WebView2 Runtime...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; Invoke-WebRequest -UseBasicParsing -Uri 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' -OutFile $env:WEBVIEW2_SETUP"
if errorlevel 1 goto :failed
"%WEBVIEW2_SETUP%" /silent /install
if errorlevel 1 goto :failed

:webview_ready
if exist "build" rmdir /s /q "build"
if errorlevel 1 goto :failed

echo Installing FIELDKIT build dependencies...
py -3 -m pip install --upgrade pip
if errorlevel 1 goto :failed
py -3 -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo Building the standalone FIELDKIT desktop application...
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name FIELDKIT --icon "icons\fieldkit.ico" --collect-all webview --collect-all clr_loader --collect-all pythonnet --collect-all sherlock_project --collect-all requests_futures --add-data "sherlock_sites.json;." tool_hub.py
if errorlevel 1 goto :failed

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $targets=Get-ChildItem -LiteralPath (Join-Path $PWD 'dist') -File -Filter 'FIELDKIT*.exe' -ErrorAction SilentlyContinue; foreach($f in $targets){if($f.Name -match '^FIELDKIT[-_ ](?:v?\d[\w.-]*|old|backup|previous)\.exe$' -or $f.Name -match '^FIELDKIT \(\d+\)\.exe$'){Remove-Item -LiteralPath $f.FullName -Force}}"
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
