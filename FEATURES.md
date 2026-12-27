# FIELDKIT — Windows Desktop App

FIELDKIT is a native-window desktop app hosted by WebView2. It does not spawn an external browser. The full UI is embedded in Python so the source-file launch does not depend on extra HTML, manifest, service-worker, or icon files.

- Search Roblox users by username or user ID.
- View public avatar, profile, presence, up to 200 outfits via Roblox's cursor-paginated V2 API, catalog items, games, and groups. Outfit thumbnails load in the background.
- Create a shareable profile-card image from the profile, then edit its text, stats, colors, theme, avatar, and background before saving a PNG.
- From a Roblox profile, run Sherlock Project's bundled public-site checks for the exact displayed username and open reported matches by site. Adult sites are excluded; matches are unverified username coincidences, not identity confirmation.
- Sherlock search controls: live checked/total count, progress bar, elapsed time, cancel, clean reruns, site-name filter, A–Z/Z–A order, URL/domain copy, and CSV/JSON exports. The CSV and JSON carry an identity-not-confirmed notice.
- Favorites collection: search names, IDs, notes and tags; sort by newest or alphabetically; add private notes and up to eight tags; export/import JSON with validation, duplicate skipping and a 500-record import cap; confirm before clearing everything.
- Recent search history: filter by username/display name/ID, see visible-versus-total counts, export JSON, remove an entry, and confirm before clearing all.
- Profile quick actions: expand long bios, view account age in days, copy the exact username, copy the bio, and copy the Roblox profile URL.
- Accessibility and keyboard: follow the Windows light/dark preference, enable higher contrast or compact spacing, use Alt+S for search and Alt+F for favorites.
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
