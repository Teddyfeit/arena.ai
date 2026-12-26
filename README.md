# FIELDKIT — Windows Desktop App

FIELDKIT is a standalone desktop application for exploring public Roblox profiles. It opens in its own native app window using the Windows WebView2 control — **it does not launch Brave, Edge, Chrome, or another browser window**. The full interface is embedded in `tool_hub.py`; there are no adjacent manifest, service-worker, or image files for the app to look up at startup.

## Build the Windows app

Requirements: Windows 10/11 and an internet connection. The builders use Python 3.13 when available (or 3.12–3.10); if none is installed, they try to install Python 3.13 with `winget`. This avoids Python 3.15, which currently has no compatible wheel for Sherlock 0.16.2's pandas constraint. The single-file BAT also installs the Microsoft Edge WebView2 Runtime automatically if it is missing.

**Single-file option:** download `FIELDKIT-Alles-in-einer-Datei.bat` and double-click it. That BAT contains the project sources and build steps, silently installs the Microsoft WebView2 Runtime if needed, installs the required Python packages, builds the desktop executable, removes the previous `FIELDKIT.exe` and clearly named versioned FIELDKIT executables from the destination, then copies the new `FIELDKIT.exe` to your Desktop. Temporary build files from earlier runs are cleared first.

Alternatively, download the complete project folder (not only the raw `tool_hub.py` file), then double-click `build_windows.bat` and launch `dist/FIELDKIT.exe`.

The build script installs `pywebview`, PyInstaller, and Sherlock Project, then packages the app as a single executable. The outfit view loads up to 200 entries using Roblox's cursor-paginated V2 endpoint and loads thumbnails in the background so the list appears sooner. Profile cards can be generated from account stats, edited (including image, theme, and text), and saved as PNG. A bounded request cache and lazy collection rendering help keep memory use lower. The executable keeps cache and local app data under `%LOCALAPPDATA%\\FIELDKIT`.

On a Roblox profile, **Username anderswo suchen** runs Sherlock Project against its bundled public-site registry (adult sites are excluded). Results link to pages Sherlock reports as username matches; they are unverified name matches, not proof that accounts belong to the same person. The first search may take a while because public sites are checked live. Sherlock Project 0.16.2 is MIT-licensed; its site data and license are bundled in `sherlock_sites.json` and `licenses/Sherlock-MIT.txt`.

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
