# FIELDKIT — Windows Desktop App

FIELDKIT is a standalone desktop application for exploring public Roblox profiles. It opens in its own native app window using the Windows WebView2 control — **it does not launch Brave, Edge, Chrome, or another browser window**. The full interface is embedded in `tool_hub.py`; there are no adjacent manifest, service-worker, or image files for the app to look up at startup.

## Build the Windows app

Requirements: Windows 10/11, Python 3.10+, and the Microsoft Edge WebView2 Runtime (usually already installed with Windows/Edge).

1. Download the complete project folder (not only the raw `tool_hub.py` file).
2. Double-click `build_windows.bat` (or download the latest `FIELDKIT-Windows` build artifact from this repository's Actions tab).
3. Launch the generated `dist/FIELDKIT.exe`.

The build script installs `pywebview` and PyInstaller, then packages the app as a single executable. The executable keeps cache and local app data under `%LOCALAPPDATA%\\FIELDKIT`.

## Run from source

```bat
py -3 -m pip install -r requirements.txt
py -3 tool_hub.py
```

This also opens a native FIELDKIT window. To run only the local HTTP server for development/preview, use `py -3 tool_hub.py --server-only`; that mode does not open a browser or app window.

## Tests

```bat
py -3 -m unittest -v test_avatar_finder.py
```
