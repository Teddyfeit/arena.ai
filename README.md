# FIELDKIT — Windows Desktop App

FIELDKIT is a standalone desktop application for exploring public Roblox profiles. It opens in its own native app window using the Windows WebView2 control — **it does not launch Brave, Edge, Chrome, or another browser window**. The full interface is embedded in `tool_hub.py`; there are no adjacent manifest, service-worker, or image files for the app to look up at startup.

## Build the Windows app

Requirements: Windows 10/11, Python 3.10+, and an internet connection. The single-file BAT installs the Microsoft Edge WebView2 Runtime automatically if it is missing.

**Single-file option:** download `FIELDKIT-Alles-in-einer-Datei.bat` and double-click it. That BAT contains the project sources and build steps, silently installs the Microsoft WebView2 Runtime if needed, installs the required Python packages, builds the desktop executable, removes the previous `FIELDKIT.exe` and clearly named versioned FIELDKIT executables from the destination, then copies the new `FIELDKIT.exe` to your Desktop. Temporary build files from earlier runs are cleared first.

Alternatively, download the complete project folder (not only the raw `tool_hub.py` file), then double-click `build_windows.bat` and launch `dist/FIELDKIT.exe`.

The build script installs `pywebview` and PyInstaller, then packages the app as a single executable. The outfit view loads up to 200 entries using Roblox's cursor-paginated V2 endpoint and loads thumbnails in the background so the list appears sooner. Profile cards can be generated from account stats, edited (including image, theme, and text), and saved as PNG. A bounded request cache and lazy collection rendering help keep memory use lower. The executable keeps cache and local app data under `%LOCALAPPDATA%\\FIELDKIT`.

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
