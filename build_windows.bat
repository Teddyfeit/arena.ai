@echo off
setlocal
cd /d "%~dp0"

set "PYTHON="
for %%V in (3.13 3.12 3.11 3.10) do (
    py -%%V --version >nul 2>nul
    if not errorlevel 1 if not defined PYTHON set "PYTHON=py -%%V"
)
if defined PYTHON goto :python_ready
where winget >nul 2>nul
if errorlevel 1 goto :python_missing
echo Installing Python 3.13 because Sherlock is not compatible with Python 3.15 yet...
winget install --id Python.Python.3.13 --scope user --silent --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto :python_missing
set "PYTHON=py -3.13"
%PYTHON% --version >nul 2>nul
if errorlevel 1 goto :python_missing
:python_ready
echo Using %PYTHON%.
goto :python_selected

:python_missing
echo Python 3.13 could not be installed automatically. Install it, then retry.
pause
exit /b 1

:python_selected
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
%PYTHON% -m pip install --upgrade pip
if errorlevel 1 goto :failed
%PYTHON% -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo Building the standalone FIELDKIT desktop application...
%PYTHON% -m PyInstaller --noconfirm --clean --onefile --windowed --name FIELDKIT --icon "icons\fieldkit.ico" --collect-all webview --collect-all clr_loader --collect-all pythonnet --collect-all sherlock_project --collect-all requests_futures --add-data "sherlock_sites.json;." tool_hub.py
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
echo Build failed. Read the specific error above; Python 3.10 through 3.13 is required.
pause
exit /b 1
