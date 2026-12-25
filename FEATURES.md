# FIELDKIT — Roblox Avatar Finder

The start screen offers the Roblox Avatar Finder.

- Search Roblox users by username or user ID.
- View public avatar, profile, and presence details when Roblox provides them.
- Explore outfits, catalog items, games, groups, and roles.
- Save favorites and recent searches locally.
- Filter, sort, and export profile and item data.
- Cache Roblox responses locally in SQLite.

The application uses public Roblox endpoints and does not include OSINT, email lookup, or cyber-intelligence tools.

## Start and test

```bash
python tool_hub.py
python -m unittest -v test_avatar_finder.py
```
