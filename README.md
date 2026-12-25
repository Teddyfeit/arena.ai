# FIELDKIT — Roblox Avatar Finder

FIELDKIT is a local web app for exploring public Roblox profile information. It starts with one tool: **Roblox Avatar Finder**.

Features include profile search by username or user ID, avatar and public profile details, outfits and catalog items, games and groups, favorites, recent searches, and data export. Roblox responses are cached locally in SQLite.

## Run

```bash
python tool_hub.py
```

The app opens locally at `http://127.0.0.1:8765`. Keep the Python process running while you use it. No third-party Python packages are required.

## Tests

```bash
python -m unittest -v test_avatar_finder.py
```
