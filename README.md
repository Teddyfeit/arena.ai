# FIELDKIT — Roblox Avatar Finder

FIELDKIT is an installable Progressive Web App (PWA) for exploring public Roblox profile information. It starts with one tool: **Roblox Avatar Finder**.

Features include profile search by username or user ID, avatars and public profile details, outfits and catalog items, games and groups, favorites, recent searches, and data export. Roblox responses are cached locally in SQLite.

## Run it

```bash
python tool_hub.py
```

The app opens at `http://127.0.0.1:8765`. Keep the Python process running while using the local app. No third-party Python packages are required.

## Install it like an app

Open FIELDKIT in a supported browser and choose **Als App installieren** on the start screen. On iPhone/iPad, open it in Safari, tap **Share**, then **Add to Home Screen**. Once installed, it launches in its own app window. The app shell can reopen offline; live Roblox profile searches still need a network connection and the local Python server must be running.

Browser installation requires a secure context (HTTPS or localhost). For installation on other devices, host the app over HTTPS and include `tool_hub.py`, `manifest.webmanifest`, `sw.js`, and the `icons/` directory. This repository does not itself provide public hosting or a permanent public URL.

## Tests

```bash
python -m unittest -v test_avatar_finder.py
```
