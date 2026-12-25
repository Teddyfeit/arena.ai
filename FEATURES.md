# FIELDKIT — Roblox Avatar Finder

FIELDKIT is an installable Progressive Web App with one tool: Roblox Avatar Finder.

- Search Roblox users by username or user ID.
- View public avatar, profile, and presence details when Roblox provides them.
- Explore outfits, catalog items, games, groups, and roles.
- Save favorites and recent searches locally.
- Filter, sort, and export profile and item data.
- Cache Roblox responses locally in SQLite.
- Install from a supported browser and launch in a standalone app window.
- Cache the app shell for offline reopening; live Roblox queries require internet and the Python server.

## Start and test

```bash
python tool_hub.py
python -m unittest -v test_avatar_finder.py
```
