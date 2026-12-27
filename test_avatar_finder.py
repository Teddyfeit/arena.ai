"""Offline HTTP and UI checks for the standalone Roblox Avatar Finder."""
import json
import sqlite3
import concurrent.futures
import subprocess
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import tool_hub


class AvatarFinderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_db = tool_hub.DB
        cls.original_lock = tool_hub.dblock
        tool_hub.DB = sqlite3.connect(":memory:", check_same_thread=False)
        tool_hub.dblock = threading.Lock()
        with tool_hub.dblock:
            tool_hub.DB.execute("create table cache(url text primary key, code integer, body blob, expires real)")
            tool_hub.DB.execute("create table recent(user_id text primary key, username text, display_name text, avatar_url text, ts real)")
            tool_hub.DB.commit()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), tool_hub.H)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)
        tool_hub.DB.close()
        tool_hub.DB, tool_hub.dblock = cls.original_db, cls.original_lock

    def setUp(self):
        with tool_hub.dblock:
            tool_hub.DB.execute("delete from cache")
            tool_hub.DB.execute("delete from recent")
            tool_hub.DB.commit()

    def request(self, path, *, method="GET", body=None):
        data = None if body is None else json.dumps(body).encode()
        req = Request(self.base + path, data=data, method=method,
                      headers={"Content-Type": "application/json"} if data is not None else {})
        return urlopen(req, timeout=4)

    def test_single_file_entrypoint_runs(self):
        file = Path(__file__).with_name("tool_hub.py")
        result = subprocess.run([sys.executable, str(file), "--help"], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Roblox Avatar Finder", result.stdout)
        self.assertNotIn("public lookup tools", result.stdout)

    def test_root_and_legacy_avatar_route_serve_same_full_finder(self):
        paths = ("/", "/avatar", "/index.html", "/test.html", "/avatar-finder")
        bodies = []
        for path in paths:
            with self.request(path) as response:
                self.assertEqual(response.status, 200)
                self.assertIn("text/html", response.headers.get("Content-Type", ""))
                bodies.append(response.read())
        self.assertTrue(all(body == bodies[0] for body in bodies))
        page = bodies[0].decode()
        self.assertIn("<title>FIELDKIT · Roblox Avatar Finder</title>", page)
        for feature in ("Outfits", "Gruppen", "Zuletzt gesucht", "Favoriten", "Technische Daten"):
            with self.subTest(feature=feature):
                self.assertIn(feature, page)
        self.assertNotIn("Lookup Desk", page)
        self.assertNotIn("20 Lookup-Tools", page)

    def test_health_reports_avatar_finder(self):
        with self.request("/health") as response:
            info = json.loads(response.read())
        self.assertEqual(info["app"], "FIELDKIT Roblox Avatar Finder")
        self.assertEqual(info["tools"], ["avatar-finder"])

    def test_sherlock_search_route_validates_profile_and_returns_job_results(self):
        invalid = Request(self.base + "/x/sherlock", data=json.dumps({"username": "bad name", "userId": "123"}).encode(), method="POST", headers={"Content-Type": "application/json"})
        with self.assertRaises(HTTPError) as error:
            urlopen(invalid, timeout=4)
        self.assertEqual(error.exception.code, 400)

        future = concurrent.futures.Future()
        future.set_result({"username": "Builder_01", "matches": [{"site": "Example", "url": "https://example.com/Builder_01"}], "checked": 462})
        with patch.object(tool_hub, "start_sherlock_job", return_value="a" * 32) as start:
            with tool_hub.SHERLOCK_JOBS_LOCK:
                tool_hub.SHERLOCK_JOBS["a" * 32] = {"created": __import__("time").time(), "future": future, "cancel": tool_hub.threading.Event(), "progress": {"checked": 462, "total": 462, "phase": "complete"}}
            with self.request("/x/sherlock", method="POST", body={"userId": "123", "username": "Builder_01"}) as response:
                accepted = json.loads(response.read())
                self.assertEqual(response.status, 202)
            self.assertEqual(accepted["taskId"], "a" * 32)
            start.assert_called_once_with("123", "Builder_01")
        with self.request("/x/sherlock/" + "a" * 32) as response:
            result = json.loads(response.read())
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["matches"][0]["site"], "Example")
        self.assertEqual(result["progress"]["checked"], 462)
        with tool_hub.SHERLOCK_JOBS_LOCK:
            tool_hub.SHERLOCK_JOBS.pop("a" * 32, None)

    def test_sherlock_cancel_route_sets_job_event(self):
        task_id = "b" * 32
        future = concurrent.futures.Future()
        cancel_event = tool_hub.threading.Event()
        with tool_hub.SHERLOCK_JOBS_LOCK:
            tool_hub.SHERLOCK_JOBS[task_id] = {"created": __import__("time").time(), "future": future,
                                                "cancel": cancel_event, "progress": {"checked": 0, "total": 462, "phase": "checking"}}
        with self.request("/x/sherlock/cancel/" + task_id, method="POST", body={"cancel": True}) as response:
            result = json.loads(response.read())
            self.assertEqual(response.status, 202)
        self.assertTrue(cancel_event.is_set())
        future.set_result({"cancelled": True})
        with tool_hub.SHERLOCK_JOBS_LOCK:
            tool_hub.SHERLOCK_JOBS.pop(task_id, None)
        self.assertTrue(result["cancelRequested"])

    def test_sherlock_profile_button_and_cautionary_match_ui(self):
        for marker in (
            'id="sherlockButton"', 'id="sherlockPanel"', 'class="sherlock-result"',
            "runSherlockProfileSearch(sherlockButton)", "fetch('/x/sherlock'", "target=\"_blank\" rel=\"noopener noreferrer\"",
            "keine Identitätsbestätigung", "Sherlock prüft öffentliche Websites",
            'id="sherlockProgressBar"', 'id="sherlockCancel"', 'data-action="sherlock-export-csv"',
            "function renderSherlockMatches()", "function exportSherlock(format)", "function cancelSherlockSearch()",
            "function exportFavorites()", "async function importFavoritesFile(file)", 'id="favoriteFilter"',
            'id="recentFilter"', "function exportRecent()", "Kontrastmodus umschalten", "Systemdesign folgen",
            "toggleCompactUI", "toggle-bio", "Alt + F → Favoriten",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, tool_hub.PAGE)
        source = Path(__file__).with_name("tool_hub.py").read_text()
        self.assertIn("not site.get(\"isNSFW\")", source)
        self.assertIn("import sherlock_project.sherlock as sherlock_module", source)
        self.assertIn("profile.get(\"name\") != username", source)

    def test_native_desktop_window_uses_embedded_webview(self):
        from unittest.mock import Mock
        native_webview = Mock()
        native_webview.create_window.return_value = object()
        server = Mock()
        with patch.dict(sys.modules, {"webview": native_webview}), patch.object(tool_hub.sys, "platform", "win32"):
            result = tool_hub.run_desktop_app(server, "http://127.0.0.1:8765/")
        self.assertEqual(result, 0)
        native_webview.create_window.assert_called_once()
        native_webview.start.assert_called_once_with(
            gui="edgechromium", debug=False, private_mode=False,
            storage_path=str(Path(tool_hub.APP_DATA_DIR) / "webview"))
        server.serve_forever.assert_called_once()
        server.server_close.assert_called_once()
        self.assertIn("webview.create_window", Path(__file__).with_name("tool_hub.py").read_text())
        self.assertNotIn("webbrowser.open", Path(__file__).with_name("tool_hub.py").read_text())

    def test_browser_install_and_pwa_assets_are_not_required(self):
        self.assertNotIn("installAppButton", tool_hub.PAGE)
        self.assertNotIn("manifest.webmanifest", tool_hub.PAGE)
        source = Path(__file__).with_name("tool_hub.py").read_text()
        self.assertNotIn('"/sw.js"', source)

    def test_single_bat_embeds_app_and_auto_installs_webview2(self):
        import base64
        from io import BytesIO
        from zipfile import ZipFile
        bat = Path(__file__).with_name("FIELDKIT-Alles-in-einer-Datei.bat").read_text()
        self.assertIn("https://go.microsoft.com/fwlink/p/?LinkId=2124703", bat)
        self.assertIn("/silent /install", bat)
        payload = base64.b64decode("".join(bat.rsplit("::FIELDKIT_PAYLOAD::", 1)[1].split()))
        with ZipFile(BytesIO(payload)) as archive:
            source = archive.read("FIELDKIT/tool_hub.py").decode()
            self.assertIn("webview.create_window", source)
            self.assertIn("private_mode=False", source)
            self.assertIn("MAX_OUTFITS_PER_USER = 200", source)
            self.assertIn("function openProfileCardEditor()", source)
            self.assertIn("function cancelSherlockSearch()", source)
            self.assertIn("async function importFavoritesFile(file)", source)
            self.assertIn("function exportRecent()", source)
            self.assertIn("function useSystemTheme()", source)
            self.assertIn("maxCache:120", source)
            self.assertIn('"paginationToken": token', source)
            self.assertIn("Return the outfit list immediately", source)
            self.assertIn("FIELDKIT/icons/fieldkit.ico", archive.namelist())
            builder = archive.read("FIELDKIT/build_windows.bat").decode()
            self.assertIn("rmdir /s /q \"build\"", builder)
            self.assertIn("FIELDKIT[-_ ]", builder)
            self.assertIn("FIELDKIT/README.md", archive.namelist())
            self.assertIn("for %%V in (3.13 3.12 3.11 3.10)", builder)
            self.assertIn("FIELDKIT/sherlock_sites.json", archive.namelist())
            self.assertIn("FIELDKIT/licenses/Sherlock-MIT.txt", archive.namelist())
            self.assertIn("FIELDKIT/SHERLOCK-NOTICE.md", archive.namelist())
            self.assertIn("sherlock-project==0.16.2", archive.read("FIELDKIT/requirements.txt").decode())
            self.assertIn("sherlock_sites.json;.", builder)
        self.assertIn("Entferne vorherige FIELDKIT-Versionen", bat)
        self.assertIn('del /f /q "%FIELDKIT_DESKTOP%\\FIELDKIT.exe"', bat)
        self.assertIn("Bitte FIELDKIT schliessen", bat)
        self.assertIn("for %%V in (3.13 3.12 3.11 3.10)", bat)
        self.assertIn("winget install --id Python.Python.3.13", bat)
        self.assertIn("%PYTHON% -m pip install -r requirements.txt", bat)
        self.assertIn("FIELDKIT[-_ ]", bat)


    def test_profile_card_editor_and_low_memory_controls_are_available(self):
        page = tool_hub.PAGE
        for marker in (
            'id="profileCardButton"', 'cardButton.addEventListener(\'click\',openProfileCardEditor)',
            'function openProfileCardEditor()',
            'function drawProfileCard()', 'function startProfileCardDrag(event)',
            'function moveProfileCardDrag(event)', 'function addProfileCardText()',
            'data-card-prop="text"', 'data-card-file="background"', 'data-action="add-card-text"',
            'data-action="card-layer-up"', 'data-action="card-layer-down"',
            'canvas.toBlob', 'maxCache:120', 'content-visibility:auto', 'Alles bleibt lokal auf deinem Gerät',
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, page)
        self.assertIn("Avatar / Hintergrund zurücksetzen", page)
        self.assertIn("Ziehe Elemente direkt auf der Karte", page)
        editor = page.split("function openProfileCardEditor()", 1)[1].split("function selectedProfileCardElement()", 1)[0]
        self.assertIn("$('#sheetBg').classList.add('show')", editor)
        self.assertIn("console.error('FIELDKIT profile-card editor failed'", editor)

    def test_avatar_design_and_preferences_remain_in_page(self):
        page = tool_hub.PAGE
        for marker in ("backdrop-filter", "@keyframes", "af-theme", "af-accent", "af-wallpaper", "af-glass-blur", "af-motion"):
            with self.subTest(marker=marker):
                self.assertIn(marker, page)
        self.assertIn("cycleGlass", page)
        self.assertIn("toggleMotion", page)

    def test_initial_picker_only_offers_roblox_avatar_finder(self):
        page = tool_hub.PAGE
        self.assertIn('id="toolPickerGate" role="dialog" aria-modal="true"', page)
        self.assertIn("Dein Roblox-Profil-Dashboard.", page)
        self.assertIn('id="toolPickerCards"', page)
        self.assertIn('class="card fcard launch-card" data-launch-tool="${t.id}"', page)
        self.assertIn("$('#toolPickerCards').innerHTML=APP_TOOLS.map", page)
        self.assertIn("label:'Roblox Avatar Finder'", page)
        tool_choices = page.split("const APP_TOOLS=[", 1)[1].split("];", 1)[0]
        self.assertEqual(tool_choices.count("{id:"), 1)
        self.assertNotIn("OSINT", page)
        self.assertNotIn('id="usernameToolScreen"', page)
        self.assertNotIn("/osint/", page)
        self.assertIn("history.pushState", page)
        self.assertIn("<div class=\"sec\"><span>Was du hier findest</span></div>", page)
        self.assertIn('class="hero avatar-home-head"', page)
        self.assertIn("pendingTool=id", page)
        self.assertIn("const destination=pendingTool||'profil'", page)
        self.assertIn("Danach öffne ich „'+label+'“", page)
        for tool in ("Profil", "Favoriten", "Outfits", "Spiele", "Getragene Items", "Gruppen", "Technische Daten"):
            with self.subTest(tool=tool):
                self.assertIn(f"label:'{tool}'", page)

    def test_sections_are_stacked_and_sidebar_scrolls_without_wheel_paging(self):
        page = tool_hub.PAGE
        sections = ("start", "profil", "favorites", "items", "outfits", "games", "groups", "raw")
        positions = [page.index(f'id="t-{section}"') for section in sections]
        self.assertEqual(positions, sorted(positions))
        self.assertIn(".tab{display:block", page)
        self.assertNotIn(".tab{display:none}", page)
        self.assertIn("content.scrollTo({top:Math.max(0,top)", page)
        self.assertIn("contentArea.addEventListener('scroll'", page)
        self.assertNotIn("addEventListener('wheel'", page)
        self.assertNotIn("tab-wheel-next", page)

    def test_recent_search_api_saves_lists_and_clears_profiles(self):
        with self.request("/x/recent", method="POST", body={
            "userId": "12345", "username": "builderman", "displayName": "Builder Man",
            "avatarUrl": "https://tr.rbxcdn.com/example.png",
        }) as response:
            self.assertEqual(json.loads(response.read()), {"ok": True})
        with self.request("/x/recent") as response:
            rows = json.loads(response.read())
        self.assertEqual(rows[0]["userId"], "12345")
        self.assertEqual(rows[0]["username"], "builderman")
        with self.request("/x/recent", method="POST", body={"removeUserId": "12345"}) as response:
            self.assertEqual(json.loads(response.read()), {"ok": True})
        with self.request("/x/recent") as response:
            self.assertEqual(json.loads(response.read()), [])

    def test_username_lookup_calls_only_roblox_usernames_api(self):
        payload = {"data": [{"id": 156, "name": "builderman", "displayName": "Builderman"}]}
        with patch.object(tool_hub, "upstream", return_value=(200, json.dumps(payload).encode())) as upstream:
            with self.request("/x/username?name=builderman") as response:
                result = json.loads(response.read())
        self.assertEqual(result["data"][0]["id"], 156)
        args = upstream.call_args.args
        self.assertEqual(args[0], "https://users.roblox.com/v1/usernames/users")
        self.assertEqual(args[1]["usernames"], ["builderman"])

    def test_username_route_rejects_invalid_names_without_upstream_call(self):
        with patch.object(tool_hub, "upstream") as upstream:
            with self.assertRaises(HTTPError) as error:
                self.request("/x/username?name=bad%20name")
        self.assertEqual(error.exception.code, 400)
        upstream.assert_not_called()

    def test_provider_proxy_rejects_non_roblox_hosts(self):
        with self.assertRaises(HTTPError) as error:
            self.request("/api/https%3A%2F%2Fexample.org%2F")
        self.assertEqual(error.exception.code, 403)

    def test_outfit_list_fetches_up_to_200_using_v2_pagination_tokens(self):
        import urllib.parse
        queried_tokens = []
        def cached_page(url, call, ttl):
            parsed = urllib.parse.urlparse(url)
            params = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
            self.assertIn("/v2/avatar/users/87654321/outfits", parsed.path)
            self.assertEqual(params["itemsPerPage"], ["50"])
            self.assertEqual(params["isEditable"], ["true"])
            self.assertEqual(params["outfitType"], ["Avatar"])
            token = params["paginationToken"][0]
            queried_tokens.append(token)
            page = 1 if not token else int(token.split("-")[1]) + 1
            start = (page - 1) * tool_hub.OUTFIT_PAGE_SIZE + 1
            rows = [{"id": item_id, "name": "Avatar %d" % item_id}
                    for item_id in range(start, start + tool_hub.OUTFIT_PAGE_SIZE)]
            next_token = "page-%d" % page if page < 4 else ""
            return 200, json.dumps({"data": rows, "paginationToken": next_token}).encode(), "MISS"
        with patch("tool_hub.cached", side_effect=cached_page), patch("tool_hub.thumbs") as thumbs:
            code, body, tag = tool_hub.outfits_payload(87654321)
        result = json.loads(body)
        self.assertEqual(code, 200)
        self.assertEqual(result["count"], 200)
        self.assertEqual(len(result["data"]), 200)
        self.assertEqual(queried_tokens, ["", "page-1", "page-2", "page-3"])
        thumbs.assert_not_called()

    def test_outfit_list_falls_back_to_v1_when_v2_fails(self):
        import urllib.parse
        queried_paths = []
        def cached_page(url, call, ttl):
            parsed = urllib.parse.urlparse(url)
            queried_paths.append(parsed.path)
            if "/v2/" in parsed.path:
                return 403, b'{"errors":[]}', "MISS"
            rows = [{"id": item_id, "name": "Avatar %d" % item_id} for item_id in range(1, 4)]
            return 200, json.dumps({"data": rows}).encode(), "MISS"
        with patch("tool_hub.cached", side_effect=cached_page):
            code, body, _ = tool_hub.outfits_payload(87654322)
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["count"], 3)
        self.assertIn("/v2/avatar/users/87654322/outfits", queried_paths[0])
        self.assertIn("/v1/users/87654322/outfits", queried_paths[1])

    def test_outfit_route_rejects_non_numeric_ids(self):
        with self.assertRaises(HTTPError) as error:
            self.request("/x/outfit/not-an-id")
        self.assertEqual(error.exception.code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
