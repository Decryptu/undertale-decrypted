"""Unit tests for Undertale Beta client reliability."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent


def _ensure_archipelago_on_path() -> None:
    if "Utils" in sys.modules:
        return
    ap_env = os.environ.get("ARCHIPELAGO_PATH")
    candidates = [Path(ap_env)] if ap_env else []
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        candidates.append(Path(local_app) / "undertale-decrypted" / "archipelago")
    candidates.append(REPO_ROOT / "local" / "reference" / "ap-0.6.8")
    for candidate in candidates:
        if (candidate / "Utils.py").is_file():
            sys.path.insert(0, str(candidate))
            break


_ensure_archipelago_on_path()

import importlib.util  # noqa: E402
import bsdiff4  # noqa: E402
import CommonClient  # noqa: F401, E402
from NetUtils import NetworkItem  # noqa: E402

_client_path = REPO_ROOT / "apworld" / "undertale_beta" / "UndertaleClient.py"
_spec = importlib.util.spec_from_file_location("worlds.undertale_beta.UndertaleClient", _client_path)
assert _spec and _spec.loader
uc = importlib.util.module_from_spec(_spec)
sys.modules["worlds.undertale_beta.UndertaleClient"] = uc
_spec.loader.exec_module(uc)


class _FakeItemNames:
    def __init__(self, mapping: dict[int, str] | None = None):
        self.mapping = mapping or {}

    def lookup_in_game(self, item_id: int) -> str:
        return self.mapping.get(item_id, f"Item {item_id}")

    def lookup_in_slot(self, item_id: int, slot: int) -> str:
        return self.mapping.get(item_id, f"Item {item_id}")


class _FakeServer:
    def __init__(self, closed: bool = False):
        self.socket = types.SimpleNamespace(closed=closed)


class _DummyContext(uc.UndertaleContext):
    def __init__(self, save_dir: str):
        def _discard_task(coro, **_kwargs):
            coro.close()
            return None

        with (
            mock.patch.object(uc, "detect_save_game_folder", return_value=(save_dir, True)),
            mock.patch.object(CommonClient.asyncio, "create_task", side_effect=_discard_task),
        ):
            super().__init__(None, None)
        self.sent_msgs: list[list[dict]] = []
        self.notified_keys: list[tuple[str, ...]] = []
        self.checked_calls: list[set[int]] = []
        self.server = _FakeServer()
        self.slot = 1
        self.team = 0
        self.slot_info = {1: types.SimpleNamespace(game="Undertale Beta")}
        self.player_names = {1: "Player1"}
        self.item_names = _FakeItemNames({1001: "Door Unlock - Ruins <-> Snowdin"})
        self.server_locations = {12001, 12002, 12003}
        self.missing_locations = {12001, 12002, 12003}
        self.checked_locations = set()
        self.locations_checked = set()

    async def send_msgs(self, msgs):
        self.sent_msgs.append(list(msgs))

    def set_notify(self, *keys: str):
        self.notified_keys.append(keys)

    async def update_death_link(self, death_link: bool):
        pass

    async def check_locations(self, locations):
        new_locs = set(locations) & self.missing_locations
        if new_locs:
            self.checked_calls.append(set(new_locs))
            self.missing_locations -= new_locs
            self.checked_locations |= new_locs
        return new_locs


class PathAndSteamDiscoveryTests(unittest.TestCase):
    def test_patched_game_dir_uses_user_path(self):
        with mock.patch.object(uc.Utils, "user_path", return_value="/ap-user/Undertale") as up:
            self.assertEqual(uc.patched_game_dir(), "/ap-user/Undertale")
            up.assert_called_once_with("Undertale")

    def test_clean_user_path_strips_quotes(self):
        self.assertEqual(uc._clean_user_path('  "C:/Games/Undertale"  '), "C:/Games/Undertale")
        self.assertEqual(uc._clean_user_path("  '/home/user/Undertale' "), "/home/user/Undertale")
        self.assertEqual(uc._clean_user_path(""), "")

    def test_find_steam_undertale_dir_parses_libraryfolders_vdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            steam_root = Path(tmp) / "Steam"
            lib2 = Path(tmp) / "SteamLib2"
            (steam_root / "steamapps").mkdir(parents=True)
            ut_dir = lib2 / "steamapps" / "common" / "Undertale"
            ut_dir.mkdir(parents=True)
            (ut_dir / "data.win").write_bytes(b"fake")
            vdf = steam_root / "steamapps" / "libraryfolders.vdf"
            vdf.write_text(f'"libraryfolders"\n{{\n\t"1"\n\t{{\n\t\t"path"\t\t"{lib2}"\n\t}}\n}}\n', encoding="utf-8")

            with mock.patch.object(uc, "_steam_roots", return_value=[str(steam_root)]):
                found, native = uc.find_steam_undertale_dir(system="Linux")
            self.assertEqual(Path(found).resolve(), ut_dir.resolve())
            self.assertIsNone(native)

    def test_find_steam_undertale_dir_reports_native_linux_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            steam_root = Path(tmp) / "Steam"
            native_dir = steam_root / "steamapps" / "common" / "Undertale"
            (native_dir / "assets").mkdir(parents=True)
            (native_dir / "assets" / "game.unx").write_bytes(b"linux")

            with mock.patch.object(uc, "_steam_roots", return_value=[str(steam_root)]):
                found, native = uc.find_steam_undertale_dir(system="Linux")
            self.assertIsNone(found)
            self.assertEqual(Path(native).resolve(), native_dir.resolve())

    def test_detect_save_game_folder_finds_proton_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            steam_root = Path(tmp) / "Steam"
            appdata_local = (
                steam_root / "steamapps" / "compatdata" / "391540" / "pfx"
                / "drive_c" / "users" / "steamuser" / "AppData" / "Local"
            )
            appdata_local.mkdir(parents=True)

            with mock.patch.object(uc, "_steam_roots", return_value=[str(steam_root)]):
                folder, detected = uc.detect_save_game_folder(system="Linux")
            self.assertTrue(detected)
            self.assertEqual(Path(folder).resolve(), (appdata_local / "UNDERTALEAP").resolve())
            self.assertTrue(Path(folder).is_dir())


class PatchAndLaunchTests(unittest.TestCase):
    def test_patch_game_missing_data_win_returns_false(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            game_dir = Path(tmp) / "Undertale"
            game_dir.mkdir()
            self.assertFalse(ctx.patch_game(str(game_dir)))

    def test_auto_patch_repatch_replaces_exe_and_preserves_character(self):
        vanilla = b"VANILLA-DATA-WIN-CONTENT"
        patched = b"PATCHED-DATA-WIN-CONTENT"
        patch_bytes = bsdiff4.diff(vanilla, patched)
        info = {
            "version": "0.1.0-test",
            "vanilla_sha256": hashlib.sha256(vanilla).hexdigest(),
            "patched_sha256": hashlib.sha256(patched).hexdigest(),
        }

        with tempfile.TemporaryDirectory() as tmp:
            steam_dir = Path(tmp) / "SteamUndertale"
            steam_dir.mkdir()
            (steam_dir / "data.win").write_bytes(vanilla)
            (steam_dir / "UNDERTALE.exe").write_bytes(b"exe")
            (steam_dir / "steam_api.dll").write_bytes(b"dll")

            target_dir = Path(tmp) / "APUser" / "Undertale"
            save_dir = Path(tmp) / "UNDERTALEAP"
            save_dir.mkdir()
            ctx = _DummyContext(str(save_dir))
            proc = uc.UndertaleCommandProcessor(ctx)
            messages: list[str] = []
            proc.output = messages.append  # type: ignore[method-assign]

            def fake_data_path(name: str):
                if name == "patch.json":
                    return json.dumps(info).encode("utf-8")
                if name == "patch.bsdiff":
                    return patch_bytes
                raise KeyError(name)

            with (
                mock.patch.object(uc, "patched_game_dir", return_value=str(target_dir)),
                mock.patch.object(uc, "data_path", side_effect=fake_data_path),
            ):
                proc._cmd_auto_patch(f'"{steam_dir}"')
                self.assertTrue((target_dir / "UNDERTALEAP.exe").is_file())
                self.assertFalse((target_dir / "steam_api.dll").exists())
                self.assertEqual((target_dir / "data.win").read_bytes(), patched)

                # Customize sprite character and run /auto_patch a second time.
                which_char = target_dir / "Custom Sprites" / "which_character.txt"
                which_char.write_text("// custom\nchara", encoding="utf-8")
                proc._cmd_auto_patch(str(steam_dir))
                self.assertEqual(which_char.read_text(encoding="utf-8"), "// custom\nchara")
                self.assertEqual((target_dir / "data.win").read_bytes(), patched)

    def test_launch_patched_game_refuses_vanilla_and_launches_patched(self):
        vanilla = b"VANILLA"
        patched = b"PATCHED"
        info = {
            "version": "0.1.0-test",
            "vanilla_sha256": hashlib.sha256(vanilla).hexdigest(),
            "patched_sha256": hashlib.sha256(patched).hexdigest(),
        }
        with tempfile.TemporaryDirectory() as tmp:
            game_dir = Path(tmp) / "Undertale"
            game_dir.mkdir()
            (game_dir / "UNDERTALEAP.exe").write_bytes(b"exe")
            (game_dir / "data.win").write_bytes(vanilla)

            with mock.patch.object(uc, "patch_info", return_value=info):
                ok, msg = uc.launch_patched_game(str(game_dir), system="Windows")
                self.assertFalse(ok)
                self.assertIn("not patched", msg)

                (game_dir / "data.win").write_bytes(patched)
                with mock.patch.object(uc.subprocess, "Popen") as popen:
                    ok, msg = uc.launch_patched_game(str(game_dir), system="Windows")
                self.assertTrue(ok)
                popen.assert_called_once_with([str(game_dir / "UNDERTALEAP.exe")], cwd=str(game_dir))


class ClientProtocolAndWatcherTests(unittest.TestCase):
    def test_connected_spare_sanity_off_does_not_create_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            slot_data = {
                "route_required": "neutral",
                "key_pieces": 0,
                "kill_sanity_pack_size": 5,
                "spare_sanity_pack_size": 2,
                "spare_sanity_max": 10,
                "temy_include": False,
                "Locked Doors": ["Ruins <-> Snowdin"],
                "only_flakes": False,
                "spare_sanity": "off",
                "key_hunt": False,
                "kill_sanity": "off",
                "entrance_rando": False,
                "gifting": False,
                "rando_love": False,
                "hub_shop_cost": 50,
                "rando_stats": False,
                "bonus_locations": True,
                "Procedural_Spells": [],
            }
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
                "slot_data": slot_data,
                "checked_locations": [],
            }))
            self.assertFalse((Path(tmp) / "spare_sanity.flag").exists())
            self.assertFalse((Path(tmp) / "kill_sanity.flag").exists())
            self.assertTrue((Path(tmp) / "neutral.route").is_file())
            self.assertTrue((Path(tmp) / "connected").is_file())
            # Solo room: should not subscribe to undertale_beta_room_status.
            self.assertNotIn((uc.UNDERTALE_ROOM_STATUS_KEY,), ctx.notified_keys)

    def test_received_items_rebuilds_deterministically_without_sync_spam(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.route = "pacifist"
            ctx.pieces_needed = 2
            ctx.initial_locked_doors = ["Ruins <-> Snowdin", "Snowdin <-> Waterfall"]
            ctx.locked_doors = list(ctx.initial_locked_doors)

            # Simulate CommonClient updating ctx.items_received before on_package:
            ctx.items_received = [
                NetworkItem(77701, 12001, 1, 0),  # Progressive Weapon #1 -> 77013
                NetworkItem(77000, -1, 0, 0),     # Key Piece #1 (negative loc)
                NetworkItem(1001, 12002, 1, 0),   # Door Unlock - Ruins <-> Snowdin
            ]
            asyncio.run(uc.process_undertale_cmd(ctx, "ReceivedItems", {"index": 0, "items": []}))
            # Receive more items mid-session:
            ctx.items_received.extend([
                NetworkItem(77701, 12003, 1, 0),  # Progressive Weapon #2 -> 77014
                NetworkItem(77000, -1, 0, 0),     # Key Piece #2 -> triggers key hunt reward ONCE
            ])
            asyncio.run(uc.process_undertale_cmd(ctx, "ReceivedItems", {"index": 3, "items": []}))

            # Zero redundant Sync packets sent by UndertaleClient!
            self.assertEqual(ctx.sent_msgs, [])

            itsem = (Path(tmp) / "items.itsem").read_text(encoding="utf-8").splitlines()
            self.assertEqual(itsem, [
                "12001plr1.item", "77013",
                "-2plr0.item", "77000",
                "12003plr1.item", "77014",
                "-3plr0.item", "77000",
                "-99999plr0.item", "77787",
                "-99998plr0.item", "77789",
            ])
            doors = (Path(tmp) / "doorlock.locked").read_text(encoding="utf-8").splitlines()
            self.assertEqual(doors, ["Snowdin <-> Waterfall"])

    def test_game_watcher_uses_check_locations_and_no_spam(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.route = "neutral"
            (Path(tmp) / "check.spot").write_text("1\n\n2\n", encoding="utf-8")

            async def run_two_ticks():
                task = asyncio.create_task(uc.game_watcher(ctx))
                await asyncio.sleep(0.25)
                ctx.exit_event.set()
                await task

            asyncio.run(run_two_ticks())
            # Sent once for {12001, 12002}, NOT resent on subsequent ticks!
            self.assertEqual(ctx.checked_calls, [{12001, 12002}])
            self.assertEqual(ctx.locations_checked, {12001, 12002})

    def test_multi_watcher_throttles_by_room_and_position(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.slot_info = {
                1: types.SimpleNamespace(game="Undertale Beta"),
                2: types.SimpleNamespace(game="Undertale Beta"),
            }
            now = time.time()
            # Player 2 is in a DIFFERENT room -> no Bounce should be sent.
            ctx.other_undertale_status = {2: {"room": "room_other\n", "time": now}}
            (Path(tmp) / "spots.mine").write_text("10\n20\nroom_ruins1\n100\n0\n", encoding="utf-8")
            stale = Path(tmp) / "frisk2.playerspot"
            stale.write_text("stale", encoding="utf-8")

            async def run_briefly():
                task = asyncio.create_task(uc.multi_watcher(ctx))
                await asyncio.sleep(0.15)
                ctx.exit_event.set()
                await task

            asyncio.run(run_briefly())
            self.assertFalse(stale.exists())
            bounces = [m for batch in ctx.sent_msgs for m in batch if m.get("cmd") == "Bounce"]
            self.assertEqual(bounces, [])

            # Now player 2 enters the SAME room -> exactly ONE Bounce targeting slot 2.
            ctx.exit_event.clear()
            ctx.sent_msgs.clear()
            ctx.other_undertale_status = {2: {"room": "room_ruins1\n", "time": time.time()}}
            asyncio.run(run_briefly())
            bounces = [m for batch in ctx.sent_msgs for m in batch if m.get("cmd") == "Bounce"]
            self.assertEqual(len(bounces), 1)
            self.assertEqual(bounces[0]["slots"], [2])


if __name__ == "__main__":
    unittest.main()
