# FIELDKIT — Windows Desktop App

FIELDKIT is a native-window desktop app hosted by WebView2. It does not spawn an external browser. The full UI is embedded in Python so the source-file launch does not depend on extra HTML, manifest, service-worker, or icon files.

- Search Roblox users by username or user ID.
- View public avatar, profile, presence, up to 200 outfits via Roblox's cursor-paginated V2 API, catalog items, games, and groups. Outfit thumbnails load in the background.
- Create a shareable profile-card image from the profile, then edit its text, stats, colors, theme, avatar, and background before saving a PNG.
- From a Roblox profile, run Sherlock Project's bundled public-site checks for the exact displayed username and open reported matches by site. Adult sites are excluded; matches are unverified username coincidences, not identity confirmation.
- Keep large profile views lighter on memory with a bounded request cache, lazy card rendering, and low-overhead collection tiles.
- Save favorites and recent searches locally; filter and export profile/item data.
- Store app cache and local data under `%LOCALAPPDATA%\\FIELDKIT` in the packaged Windows executable.
- Build one Windows executable with `build_windows.bat`.

## Windows launch

```bat
py -3 -m pip install -r requirements.txt
py -3 tool_hub.py
```

To package it, double-click `build_windows.bat`; the output is `dist/FIELDKIT.exe`. The target computer needs the Microsoft Edge WebView2 Runtime.
