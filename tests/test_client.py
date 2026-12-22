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
        self.deaths_sent: int = 0
        self.death_messages: list[str] = []
        self.server = _FakeServer()
        self.slot = 1
        self.team = 0
        self.seed_name = "seed-default-001"
        self.slot_info = {1: types.SimpleNamespace(game="Undertale Beta")}
        self.player_names = {1: "Player1"}
        self.item_names = _FakeItemNames({1001: "Door Unlock - Ruins <-> Snowdin"})
        self.server_locations = {12001, 12002, 12003}
        self.missing_locations = {12001, 12002, 12003}
        self.checked_locations = set()
        self.locations_checked = set()
        self.stored_data = {}

    async def send_msgs(self, msgs):
        self.sent_msgs.append(list(msgs))

    def set_notify(self, *keys: str):
        self.notified_keys.append(keys)

    async def update_death_link(self, death_link: bool):
        if death_link:
            self.tags.add("DeathLink")
        else:
            self.tags.discard("DeathLink")

    async def send_death(self, death_text: str = ""):
        self.deaths_sent += 1
        self.death_messages.append(death_text)

    async def check_locations(self, locations):
        new_locs = set(locations) & self.missing_locations
        if new_locs:
            self.checked_calls.append(set(new_locs))
            self.missing_locations -= new_locs
            self.checked_locations |= new_locs
        return new_locs


class LaunchTests(unittest.TestCase):
    def test_room_link_sets_address_slot_and_password(self):
        seen = {}

        class StopLaunch(Exception):
            pass

        def record(address, password):
            seen.update(address=address, password=password)
            raise StopLaunch

        with mock.patch.object(uc, "UndertaleContext", side_effect=record), \
                mock.patch.object(uc.Utils, "init_logging"):
            with self.assertRaises(StopLaunch):
                uc.main("archipelago://Some%20Slot:pw@localhost:38281?game=Undertale%20Beta&room=1")
            self.assertEqual(seen["password"], "pw")
            self.assertTrue(seen["address"].endswith("@localhost:38281"))
            with self.assertRaises(StopLaunch):
                uc.main()
            self.assertIsNone(seen["address"])

    def test_component_handles_room_links(self):
        import Launcher
        clients, _ = Launcher.handle_uri("archipelago://P1:None@localhost:38281?game=Undertale%20Beta&room=1")
        self.assertEqual([client.display_name for client in clients], ["Undertale Beta Client"])


class InGameChatTests(unittest.TestCase):
    def test_typed_messages_are_taken_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / uc.SAY_FILE_NAME).write_text("!hint Jump\n\n  hello  \n", encoding="utf-8")
            self.assertEqual(uc.read_game_messages(tmp), ["!hint Jump", "hello"])
            self.assertEqual(uc.read_game_messages(tmp), [])
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_typed_text_is_said_and_commands_answer_in_game(self):
        async def run(tmp):
            ctx = _DummyContext(tmp)
            uc.InGameCommandProcessor(ctx)("!hint Jump")
            await asyncio.sleep(0)
            self.assertEqual(ctx.sent_msgs, [[{"cmd": "Say", "text": "!hint Jump"}]])
            uc.InGameCommandProcessor(ctx)("/nonsense #1")
            uc.write_game_chat(ctx)
            text = (Path(tmp) / uc.CHAT_FILE_NAME).read_text(encoding="utf-8")
            self.assertIn("Could not find command nonsense", text)
            self.assertTrue(all(len(line) <= uc.CHAT_LINE_LENGTH for line in text.splitlines()))
            self.assertFalse(ctx.chat_changed)

        with tempfile.TemporaryDirectory() as tmp:
            asyncio.run(run(tmp))

    def test_chat_shows_messages_and_own_items_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.player_names = {1: "Player1", 2: "Bob"}
            ctx.on_print_json({"type": "Chat", "slot": 2, "message": "hi #1", "data": [{"text": "Bob: hi #1"}]})
            ctx.on_print_json({"type": "Chat", "slot": 1, "message": "yo", "data": [{"text": "Player1: yo"}]})
            for finder, receiver, text in ((2, 3, "not mine"), (2, 1, "for me"), (1, 2, "from me")):
                ctx.on_print_json({"type": "ItemSend", "receiving": receiver,
                                   "item": NetworkItem(1, 1, finder, 0), "data": [{"text": text}]})
            uc.write_game_chat(ctx)
            self.assertEqual((Path(tmp) / uc.CHAT_FILE_NAME).read_text(encoding="utf-8").splitlines(),
                             [r"Bob: hi \#1", "Player1: yo", "for me", "from me"])
            self.assertEqual((Path(tmp) / uc.NOTIFY_FILE_NAME).read_text(encoding="utf-8"),
                             "normal|Bob: hi \\#1\n")


class TrackerAndTrapLinkTests(unittest.TestCase):
    def test_tracker_lists_checks_in_logic(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.server_locations = {79034, 79035, 79038, 81001}
            ctx.checked_locations = {79034}
            ctx.logic_locations = {79034, 79035, 79046}
            ctx.location_names = _FakeItemNames({79035: "Snowdin Shop 2", 79038: "Gerson Shop 1"})
            ctx.stored_data["_read_hints_0_1"] = [
                {"receiving_player": 1, "finding_player": 1, "location": 79038, "item": 77081, "found": False,
                 "entrance": "ruins5, door to ruins6"}]
            uc.write_game_tracker(ctx)
            text = (Path(tmp) / uc.TRACKER_FILE_NAME).read_text(encoding="utf-8")
            self.assertIn("Checks open now: 1\n", text)
            self.assertIn("Snowdin: 1 / 1\n", text)
            self.assertIn("Waterfall: 0 / 1\n", text)
            self.assertTrue(text.endswith("Checks open now\nSnowdin: Snowdin Shop 2\n"))
            self.assertIn("Gerson Shop 1 via ruins5, door to ruins6 (Player1)", text)

    def test_races_skip_the_logic(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.reset_logic({})
            ctx.tracker_race = True
            asyncio.run(uc.refresh_logic(ctx))
            self.assertIsNone(ctx.logic_locations)
            self.assertIsNone(ctx.logic_world)

    def test_tracker_hides_entrance_spoilers_in_races(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.entrances = [("room_ruins1", "room_water1")]
            ctx.tracker_race = True
            ctx.checked_locations = {12002}
            ctx.items_received = [NetworkItem(77081, 12001, 1, 1)]
            ctx.location_names = _FakeItemNames({12001: "Hinted Check"})
            ctx.stored_data["_read_hints_0_1"] = [(1, 1, 12001, 77081, False)]
            uc.write_game_tracker(ctx)
            text = (Path(tmp) / uc.TRACKER_FILE_NAME).read_text(encoding="utf-8")
            self.assertIn("Other: 2", text)
            self.assertIn("Ruins Key", text)
            self.assertIn("Hinted Check", text)
            self.assertNotIn("ruins1 > water1", text)
            ctx.tracker_race = False
            uc.write_game_tracker(ctx)
            self.assertIn("ruins1 > water1", (Path(tmp) / uc.TRACKER_FILE_NAME).read_text(encoding="utf-8"))

    def test_traplink_sends_new_items_and_only_queues_each_received_trap_once(self):
        async def run(tmp):
            ctx = _DummyContext(tmp)
            ctx.auth = "Player1"
            ctx.trap_link_enabled = True
            ctx.items_received = [NetworkItem(77091, 12001, 2, 4)]
            await uc.process_undertale_cmd(ctx, "ReceivedItems", {})
            self.assertEqual(ctx.sent_msgs, [])
            ctx.items_received.append(NetworkItem(10001, 12002, 2, 4))
            await uc.process_undertale_cmd(ctx, "ReceivedItems", {})
            self.assertEqual(ctx.sent_msgs[0][0]["data"]["trap_name"], "LOVE Reduction Trap")
            payload = {"time": 123.0, "source": "Player2", "trap_name": "A trap"}
            args = {"tags": ["TrapLink"], "data": payload}
            await uc.process_undertale_cmd(ctx, "Bounced", args)
            await uc.process_undertale_cmd(ctx, "Bounced", args)
            await uc.process_undertale_cmd(ctx, "Bounced", {"tags": ["TrapLink"], "data": {**payload, "source": ctx.auth}})
            self.assertEqual(len(list(Path(tmp).glob("ap_*.traplink"))), 1)

        with tempfile.TemporaryDirectory() as tmp:
            asyncio.run(run(tmp))


class ExtraChecksClientTests(unittest.TestCase):
    def test_events_file_checks_only_this_seeds_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            table = uc.advancement_table
            ctx.server_locations = {table["Save Point - Ruins Entrance"].id, table["Visit Grillby's"].id}
            ctx.missing_locations = set(ctx.server_locations)
            Path(tmp, uc.EVENTS_FILE_NAME).write_text(
                "Save room_ruins1\nVisit room_tundra_grillby\nBoss Muffet\nVisit room_introimage\n", encoding="utf-8")

            async def run_once():
                async def stop(_delay):
                    ctx.exit_event.set()
                with mock.patch.object(uc.asyncio, "sleep", side_effect=stop):
                    await uc.game_watcher(ctx)

            asyncio.run(run_once())
            self.assertEqual(ctx.checked_calls, [ctx.server_locations])

    def test_linked_traps_become_enabled_chaos_traps(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.chaos_trap_types = {"reverse"}
            for number, trap in enumerate(("Confusion Trap", "Blackout Trap", "Banana Trap")):
                uc.receive_trap_link(ctx, {"source": "Other", "time": 100.0 + number, "trap_name": trap})
            codes = sorted(int(path.read_text()) for path in Path(tmp).glob("ap_*.traplink"))
            self.assertEqual(codes, [10014, 77091, 77091])

    def test_modifiers_file_order_matches_the_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            slot_data = _minimal_slot_data() | {
                "encounter_rate": 50, "gold_rate": 150, "enemy_damage": 200, "walk_speed": 125, "enemy_health": 75,
            }
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {"slot_data": slot_data, "checked_locations": []}))
            self.assertEqual(Path(tmp, uc.MODIFIERS_FILE_NAME).read_text().split(), ["50", "150", "200", "125", "75"])

    def test_death_link_amnesty_shares_every_nth_death(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            self.assertEqual([uc.death_is_shared(ctx) for _ in range(2)], [True, True])
            ctx.death_link_amnesty = 3
            self.assertEqual([uc.death_is_shared(ctx) for _ in range(6)], [False, False, True] * 2)

    def test_new_exchange_files_are_not_saves(self):
        for name in (uc.EVENTS_FILE_NAME, uc.MUSIC_FILE_NAME, uc.MODIFIERS_FILE_NAME):
            self.assertTrue(uc.is_exchange_file(name))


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


def _minimal_slot_data() -> dict:
    return {
        "route_required": "neutral",
        "key_pieces": 0,
        "kill_sanity_pack_size": 5,
        "spare_sanity_pack_size": 2,
        "spare_sanity_max": 10,
        "temy_include": False,
        "Locked Doors": [],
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


class AtomicIpcTests(unittest.TestCase):
    def test_atomic_write_retries_on_transient_permission_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "items.itsem"
            real_replace = os.replace
            attempts = {"count": 0}

            def flaky_replace(src, dst):
                attempts["count"] += 1
                if attempts["count"] == 1:
                    raise PermissionError("locked by game")
                return real_replace(src, dst)

            with mock.patch.object(uc.os, "replace", side_effect=flaky_replace):
                uc.atomic_write_text(str(target), "hello\n", retries=3)

            self.assertEqual(attempts["count"], 2)
            self.assertEqual(target.read_text(encoding="utf-8"), "hello\n")
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["items.itsem"])

    def test_atomic_write_falls_back_and_cleans_temp_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "total_pieces"
            with mock.patch.object(uc.os, "replace", side_effect=PermissionError("always locked")):
                uc.atomic_write_text(str(target), "5", retries=2)

            self.assertEqual(target.read_text(encoding="utf-8"), "5")
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["total_pieces"])

    def test_safe_append_lines_retries_on_oserror(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "check.spot"
            real_open = open
            attempts = {"count": 0}

            def flaky_open(file, mode="r", *args, **kwargs):
                if str(file) == str(target) and "a" in mode:
                    attempts["count"] += 1
                    if attempts["count"] == 1:
                        raise PermissionError("locked")
                return real_open(file, mode, *args, **kwargs)

            with mock.patch("builtins.open", side_effect=flaky_open):
                uc.safe_append_lines(str(target), ["1\n", "2\n"], retries=3)

            self.assertEqual(attempts["count"], 2)
            self.assertEqual(target.read_text(encoding="utf-8"), "1\n2\n")

    def test_is_exchange_file_and_clear_preserves_saves_and_profiles(self):
        self.assertTrue(uc.is_exchange_file("items.itsem"))
        self.assertTrue(uc.is_exchange_file("WelcomeToTheDead.youDied"))
        self.assertTrue(uc.is_exchange_file("total_pieces.123.abcd1234.tmp"))
        self.assertFalse(uc.is_exchange_file("file0"))
        self.assertFalse(uc.is_exchange_file("filefile0"))
        self.assertFalse(uc.is_exchange_file("undertale0.ini"))
        self.assertFalse(uc.is_exchange_file("system_information_962"))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "file0").write_text("save-data", encoding="utf-8")
            (root / "undertale0.ini").write_text("[General]", encoding="utf-8")
            (root / "items.itsem").write_text("12001plr1.item\n", encoding="utf-8")
            (root / "connected.999.tmp").write_text("", encoding="utf-8")
            (root / uc.PROFILES_DIR_NAME).mkdir()
            (root / uc.PROFILES_DIR_NAME / "active.json").write_text("{}", encoding="utf-8")

            ctx = _DummyContext(tmp)
            ctx.clear_undertale_files()

            self.assertTrue((root / "file0").is_file())
            self.assertTrue((root / "undertale0.ini").is_file())
            self.assertTrue((root / uc.PROFILES_DIR_NAME / "active.json").is_file())
            self.assertFalse((root / "items.itsem").exists())
            self.assertFalse((root / "connected.999.tmp").exists())


class SaveIsolationTests(unittest.TestCase):
    def test_switch_backs_up_untracked_saves_and_isolates_seeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Pre-existing untracked save before save isolation was enabled.
            (root / "file0").write_text("legacy-save", encoding="utf-8")
            (root / "undertale0.ini").write_text("legacy-ini", encoding="utf-8")

            # Connect to Seed A -> legacy save is backed up, Seed A starts clean.
            pid_a, status_a, backup_path = uc.switch_save_profile(tmp, "SEED-AAA", 0, 1, "Frisk")
            self.assertEqual(status_a, "created")
            self.assertIsNotNone(backup_path)
            self.assertTrue((Path(backup_path) / "file0").is_file())
            self.assertEqual((Path(backup_path) / "file0").read_text(encoding="utf-8"), "legacy-save")
            self.assertEqual(uc.list_save_files(tmp), [])

            # Player plays Seed A and creates save files.
            (root / "file0").write_text("seed-a-progress", encoding="utf-8")
            (root / "undertale0.ini").write_text("seed-a-ini", encoding="utf-8")

            # Reconnecting to Seed A keeps active save untouched.
            pid_a2, status_a2, backup2 = uc.switch_save_profile(tmp, "SEED-AAA", 0, 1, "Frisk")
            self.assertEqual(pid_a2, pid_a)
            self.assertEqual(status_a2, "unchanged")
            self.assertIsNone(backup2)
            self.assertEqual((root / "file0").read_text(encoding="utf-8"), "seed-a-progress")

            # Switch to Seed B -> Seed A archived, Seed B starts clean.
            pid_b, status_b, backup_b = uc.switch_save_profile(tmp, "SEED-BBB", 0, 1, "Frisk")
            self.assertNotEqual(pid_a, pid_b)
            self.assertEqual(status_b, "created")
            self.assertIsNone(backup_b)
            self.assertEqual(uc.list_save_files(tmp), [])
            (root / "file0").write_text("seed-b-progress", encoding="utf-8")

            # Switch back to Seed A -> Seed A restored, Seed B archived.
            pid_a3, status_a3, _ = uc.switch_save_profile(tmp, "SEED-AAA", 0, 1, "Frisk")
            self.assertEqual(pid_a3, pid_a)
            self.assertEqual(status_a3, "restored")
            self.assertEqual((root / "file0").read_text(encoding="utf-8"), "seed-a-progress")
            self.assertEqual((root / "undertale0.ini").read_text(encoding="utf-8"), "seed-a-ini")

            profiles = uc.list_save_profiles(tmp)
            self.assertEqual(len(profiles), 2)
            by_id = {p["profile_id"]: p for p in profiles}
            self.assertTrue(by_id[pid_a]["active"])
            self.assertEqual(by_id[pid_a]["file_count"], 2)
            self.assertFalse(by_id[pid_b]["active"])
            self.assertEqual(by_id[pid_b]["file_count"], 1)

    def test_connected_and_commands_manage_profiles_and_backups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.seed_name = "SEED-ONE"
            ctx.player_names = {1: "Chara"}
            proc = uc.UndertaleCommandProcessor(ctx)
            out: list[str] = []
            proc.output = out.append  # type: ignore[method-assign]

            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
                "slot_data": _minimal_slot_data(),
                "checked_locations": [],
            }))
            first_pid = ctx.active_profile_id
            self.assertIsNotNone(first_pid)

            (root / "file0").write_text("chara-run-1", encoding="utf-8")
            proc._cmd_backup_save("before_sans")
            self.assertTrue(any("Backed up current save files" in line for line in out))

            out.clear()
            proc._cmd_profiles()
            self.assertTrue(any(first_pid in line and "*" in line for line in out))

            # Disabling save isolation leaves saves alone when switching seeds.
            proc._cmd_save_isolation()
            self.assertFalse(ctx.save_isolation)
            ctx.seed_name = "SEED-TWO"
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
                "slot_data": _minimal_slot_data(),
                "checked_locations": [],
            }))
            self.assertEqual((root / "file0").read_text(encoding="utf-8"), "chara-run-1")


class OfflineProgressTests(unittest.TestCase):
    def test_checks_and_goal_made_while_disconnected_survive_failed_reconnects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.route = "neutral"
            ctx.connected_identity = ("SEED", 0, 1)
            (root / "check.spot").write_text("2\n", encoding="utf-8")
            (root / "neutral.victory").write_text("", encoding="utf-8")
            ctx.server = None
            asyncio.run(ctx.connection_closed())
            asyncio.run(ctx.connection_closed())
            self.assertFalse((root / "check.spot").exists())
            self.assertEqual(ctx.locations_checked, {12002})
            self.assertTrue(ctx.finished_game)

    def test_leftover_files_without_a_connection_are_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.route = "neutral"
            (Path(tmp) / "check.spot").write_text("2\n", encoding="utf-8")
            (Path(tmp) / "neutral.victory").write_text("", encoding="utf-8")
            ctx.clear_undertale_files()
            self.assertEqual(ctx.locations_checked, set())
            self.assertFalse(ctx.finished_game)

    def test_all_routes_progress_is_sent_after_reconnect_but_not_to_another_slot(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.route = "all_routes"
            ctx.connected_identity = ("SEED", 0, 1)
            (Path(tmp) / "genocide.victory").write_text("", encoding="utf-8")
            ctx.clear_undertale_files()
            packet = {"slot_data": {**_minimal_slot_data(), "route_required": "all_routes"}, "checked_locations": []}
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", packet))
            sent = [msg.get("key") for msgs in ctx.sent_msgs for msg in msgs if msg["cmd"] == "Set"]
            self.assertIn("1 RoutesDone genocide", sent)
            ctx.reset_session_state()
            self.assertEqual(set(ctx.completed_routes.values()), {0})

    def test_watcher_restarts_after_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            calls = []

            async def watcher(context):
                calls.append(1)
                if len(calls) == 1:
                    raise ConnectionError("dropped")
                context.exit_event.set()

            with self.assertLogs("Client", "ERROR"):
                asyncio.run(uc.keep_running(watcher, ctx))
            self.assertEqual(len(calls), 2)

    def test_untrusted_player_data_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            data = {"player": "/../../evil", "x": "1", "y": "1", "room": "1", "spr": "1", "frm": "1"}
            asyncio.run(uc.process_undertale_cmd(ctx, "Bounced", {"data": data}))
            self.assertEqual(os.listdir(tmp), [])
        self.assertEqual(uc.parse_room_status({"1": {}, "x": {}, "2": 5, "3": {"room": "4"}}, 1), {3: {"room": "4"}})

    def test_setup_does_not_hide_the_first_new_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)

            async def run():
                await asyncio.gather(
                    ctx._process_package("Connected", {"slot_data": _minimal_slot_data(), "checked_locations": []}),
                    ctx._process_package("ReceivedItems", {"index": 0, "items": []}),
                )
                ctx.items_received.append(NetworkItem(77001, 5, 1, 0))
                await ctx._process_package("ReceivedItems", {"index": 0, "items": []})

            asyncio.run(run())
            self.assertIn("Found", (Path(tmp) / uc.NOTIFY_FILE_NAME).read_text(encoding="utf-8"))


class SeedNameTests(unittest.TestCase):
    def _connect(self, tmp, checked):
        ctx = _DummyContext(tmp)
        ctx.seed_name = None  # as in CommonClient, which only fills server_seed_name
        ctx.server_seed_name = "ROOM-SEED"
        (Path(tmp) / "file0").write_text("old run", encoding="utf-8")
        asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
            "slot_data": _minimal_slot_data(), "checked_locations": checked,
        }))
        self.assertIsNotNone(ctx.active_profile_id)
        backups = list((Path(tmp) / uc.PROFILES_DIR_NAME / uc.BACKUPS_DIR_NAME).glob("*/file0"))
        self.assertEqual(len(backups), 1)
        return (Path(tmp) / "file0").exists()

    def test_profile_uses_the_seed_the_server_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(self._connect(tmp, []))

    def test_run_in_progress_keeps_its_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(self._connect(tmp, [12001]))


class ResyncDeathLinkGiftingTests(unittest.TestCase):
    def test_resync_and_deathlink_and_scout_in_game_watcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.route = "neutral"
            ctx.locations_checked = {12001}
            proc = uc.UndertaleCommandProcessor(ctx)
            out: list[str] = []
            proc.output = out.append  # type: ignore[method-assign]

            proc._cmd_resync()
            self.assertTrue(ctx.syncing)
            proc._cmd_deathlink()
            self.assertTrue(ctx.deathlink_status)

            # Simulate incoming deathlink, outgoing death file, and scout request.
            ctx.on_deathlink({"source": "OtherPlayer", "time": time.time()})
            (root / "dontbemad.mad").write_text("", encoding="utf-8")
            (root / "scout").write_text("1\n2\n", encoding="utf-8")

            async def run_once():
                task = asyncio.create_task(uc.game_watcher(ctx))
                await asyncio.sleep(0.15)
                ctx.exit_event.set()
                await task

            asyncio.run(run_once())

            self.assertFalse(ctx.syncing)
            self.assertTrue((root / "welcometothedead.youdied").is_file())
            self.assertFalse((root / "dontbemad.mad").exists())
            self.assertFalse((root / "scout").exists())
            self.assertEqual(ctx.deaths_sent, 1)
            self.assertEqual(ctx.death_messages, ["Player1 lost their determination."])
            cmds = [m["cmd"] for batch in ctx.sent_msgs for m in batch]
            self.assertIn("Sync", cmds)
            self.assertIn("LocationScouts", cmds)

    def test_connected_applies_death_link_slot_data_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            slot_data = _minimal_slot_data()
            slot_data["death_link"] = True
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
                "slot_data": slot_data,
                "checked_locations": [],
            }))
            self.assertTrue(ctx.deathlink_status)
            self.assertIn("DeathLink", ctx.tags)

            # Reconnecting to a slot with death_link disabled turns it back off.
            slot_data_off = _minimal_slot_data()
            slot_data_off["death_link"] = False
            asyncio.run(uc.process_undertale_cmd(ctx, "Connected", {
                "slot_data": slot_data_off,
                "checked_locations": [],
            }))
            self.assertFalse(ctx.deathlink_status)
            self.assertNotIn("DeathLink", ctx.tags)

    def test_format_death_cause_bosses_enemies_overworld_and_fallback(self):
        # Boss battlegroups
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n95\nroom_corridor\nSans\n"),
            "Frisk had a bad time against Sans.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n22\nroom_ruins20\nToriel\n"),
            "Frisk somehow died to Toriel.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n92\nroom_water_bridge\nUndyne the Undying\n"),
            "Frisk was struck down by Undyne the Undying.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n101\nroom_asgore\nASGORE\n"),
            "Frisk was struck down by ASGORE.",
        )

        # Regular enemy battles (single, pair, triple, duplicates, Error ignored)
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n4\nroom_ruins4\nFroggit\n"),
            "Frisk was defeated by Froggit.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n6\nroom_ruins4\nFroggit\nWhimsun\n"),
            "Frisk was defeated by Froggit and Whimsun.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n15\nroom_ruins8\nLoox\nVegetoid\nMigosp\n"),
            "Frisk was defeated by Loox, Vegetoid, and Migosp.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n10\nroom_ruins5\nMoldsmal\nMoldsmal\nError\n"),
            "Frisk was defeated by Moldsmal.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "1\n999\nroom_ruins5\nError\n"),
            "Frisk fell in battle.",
        )

        # Overworld deaths
        self.assertEqual(
            uc.format_death_cause("Frisk", "0\n0\nroom_water_undynebridge\n"),
            "Frisk was impaled by Undyne's spears.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "0\n0\nroom_fire_lasers1\n"),
            "Frisk walked into a laser.",
        )
        self.assertEqual(
            uc.format_death_cause("Frisk", "0\n0\nroom_tundra3\n"),
            "Frisk died in the Underground.",
        )

        # Empty / malformed fallback
        self.assertEqual(uc.format_death_cause("Frisk", ""), "Frisk lost their determination.")
        self.assertEqual(uc.format_death_cause("Frisk", "not-a-number"), "Frisk lost their determination.")

    def test_game_watcher_sends_formatted_death_cause(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.deathlink_status = True
            ctx.tags.add("DeathLink")
            ctx.player_names = {1: "Chara"}
            (root / "dontbemad.mad").write_text("1\n95\nroom_corridor\nSans\n", encoding="utf-8")

            async def run_once():
                task = asyncio.create_task(uc.game_watcher(ctx))
                await asyncio.sleep(0.15)
                ctx.exit_event.set()
                await task

            asyncio.run(run_once())
            self.assertEqual(ctx.death_messages, ["Chara had a bad time against Sans."])
            self.assertFalse((root / "dontbemad.mad").exists())

    def test_location_info_writes_truncated_hint_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.item_names = _FakeItemNames({99999: "A Very Long Progressive Item Name"})
            asyncio.run(uc.process_undertale_cmd(ctx, "LocationInfo", {
                "locations": [(99999, 12042, 1, 0)],
            }))
            hint_file = Path(tmp) / "42.hint"
            self.assertTrue(hint_file.is_file())
            self.assertEqual(hint_file.read_text(encoding="utf-8"), "A Very Long Progre")

    def test_shop_labels_name_the_other_player(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctx = _DummyContext(tmp)
            ctx.player_names = {1: "Player1", 2: "Bob", 3: "LongPlayerName", 4: "A#1"}
            ctx.item_names = _FakeItemNames({1: "Hookshot", 2: "A Very Long Progressive Item Name", 3: "Bow"})
            for item, owner, expected in (
                (1, 1, "Hookshot"),
                (1, 2, "Hookshot (Bob)"),
                (2, 2, "A Very Long (Bob)"),
                (2, 3, "A Very Lo (LongPl)"),
                (3, 3, "Bow (LongPlayerNa)"),
                (3, 4, r"Bow (A\#1)"),
                (3, 9, "Bow (Player 9)"),
            ):
                with self.subTest(item=item, owner=owner):
                    asyncio.run(uc.process_undertale_cmd(ctx, "LocationInfo", {
                        "locations": [(item, 12042, owner, 0)],
                    }))
                    label = (Path(tmp) / "42.hint").read_text(encoding="utf-8")
                    self.assertEqual(label, expected)
                    self.assertLessEqual(len(label.replace(r"\#", "#")), uc.SHOP_LABEL_LENGTH)

    def test_gifting_send_fail_and_pop_gift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.player_names = {1: "Player1", 2: "Player2", 3: "Player3"}
            ctx.giftbox_key = "Giftbox;0;1"
            ctx.motherbox_key = "Giftboxes;0"
            ctx.stored_data[ctx.motherbox_key] = {
                "2": {"IsOpen": True, "DesiredTraits": ["Heal"], "AcceptsAnyGift": False},
                "3": {"IsOpen": False, "DesiredTraits": ["Heal"], "AcceptsAnyGift": True},
            }

            # Valid open recipient -> sends Set update to Player2's giftbox.
            asyncio.run(uc.pick_gift_recipient(ctx, "11]:::[Player2"))
            sent_keys = [m.get("key") for batch in ctx.sent_msgs for m in batch if m.get("cmd") == "Set"]
            self.assertIn("Giftbox;0;2", sent_keys)
            self.assertFalse((root / "fail.gift").exists())

            # Closed recipient -> falls back to fail.gift.
            asyncio.run(uc.pick_gift_recipient(ctx, "11]:::[Player3"))
            self.assertEqual((root / "fail.gift").read_text(encoding="utf-8").splitlines(), ["11"])

            # Pop trap, speed, and heal gifts into add.gift.
            ctx.stored_data[ctx.giftbox_key] = {
                "g1": {"Traits": [{"Trait": "Trap", "Quality": 1.0}]},
                "g2": {"Traits": [{"Trait": "Speed", "Quality": 1.0}]},
                "g3": {"Traits": [{"Trait": "Heal", "Quality": 4.5}]},
            }
            for _ in range(3):
                asyncio.run(uc.pop_gift(ctx))
            received = set((root / "add.gift").read_text(encoding="utf-8").splitlines())
            self.assertEqual(received, {"trap", "41", "11"})

    def test_all_routes_victory_sends_client_goal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.route = "all_routes"
            ctx.completed_routes = {"neutral": 1, "pacifist": 1, "genocide": 0}
            (root / "genocide.victory").write_text("", encoding="utf-8")

            async def run_once():
                task = asyncio.create_task(uc.game_watcher(ctx))
                await asyncio.sleep(0.15)
                ctx.exit_event.set()
                await task

            asyncio.run(run_once())

            self.assertTrue(ctx.finished_game)
            self.assertEqual(ctx.completed_routes["genocide"], 1)
            status_updates = [m for batch in ctx.sent_msgs for m in batch if m.get("cmd") == "StatusUpdate"]
            self.assertEqual(len(status_updates), 1)
            self.assertEqual(status_updates[0]["status"], uc.ClientStatus.CLIENT_GOAL)


class NotificationTests(unittest.TestCase):
    def test_format_toast_line_sanitizes_truncates_and_escapes_hash(self):
        self.assertEqual(
            uc.format_toast_line("prog", "Got Key #1 | from\nAlice"),
            r"prog|Got Key \#1 / from Alice" + "\n",
        )
        self.assertEqual(
            uc.format_toast_line("unknown_tag", "  Plain   Message  "),
            "normal|Plain Message\n",
        )
        self.assertEqual(uc.format_toast_line("normal", "   "), "")
        long_line = uc.format_toast_line("send", "Sent " + ("A" * 80) + " to Bob", max_len=30)
        self.assertTrue(long_line.startswith("send|"))
        self.assertTrue(long_line.endswith("...\n"))
        self.assertLessEqual(len(long_line.removeprefix("send|").rstrip("\n")), 30)
        self.assertTrue(uc.is_exchange_file(uc.NOTIFY_FILE_NAME))

    def test_received_items_skips_initial_sync_and_notifies_new_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.player_names = {1: "Frisk", 2: "Sans"}
            ctx.item_names = _FakeItemNames({
                77000: "Key Piece",
                77010: "Butterscotch Pie",
                77020: "Annoying Dog Trap",
                77030: "Monster Candy",
            })

            # Initial sync after Connected establishes baseline without flooding HUD.
            ctx.items_received = [NetworkItem(77030, 12001, 2, 0)]
            asyncio.run(uc.process_undertale_cmd(ctx, "ReceivedItems", {}))
            notify_path = root / uc.NOTIFY_FILE_NAME
            self.assertFalse(notify_path.exists())

            # Subsequent items trigger tagged toasts for progression, useful, trap, and server items.
            ctx.items_received.extend([
                NetworkItem(77000, 12002, 2, 0b001),  # progression from Sans
                NetworkItem(77010, 12003, 1, 0b010),  # useful found locally
                NetworkItem(77020, 12004, 2, 0b100),  # trap from Sans
                NetworkItem(77030, -1, 0, 0),         # normal from server
            ])
            asyncio.run(uc.process_undertale_cmd(ctx, "ReceivedItems", {}))
            self.assertTrue(notify_path.is_file())
            self.assertEqual(
                notify_path.read_text(encoding="utf-8").splitlines(),
                [
                    "prog|Got Key Piece from Sans",
                    "useful|Found Butterscotch Pie",
                    "trap|Got Annoying Dog Trap from Sans",
                    "normal|Received Monster Candy",
                ],
            )

    def test_print_json_item_send_notifies_checks_sent_to_others_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            ctx.player_names = {1: "Frisk", 2: "Papyrus", 3: "Undyne"}
            ctx.item_names = _FakeItemNames({5001: "Spaghetti", 5002: "Spear"})

            # Check we sent to Papyrus -> queued.
            asyncio.run(uc.process_undertale_cmd(ctx, "PrintJSON", {
                "type": "ItemSend",
                "receiving": 2,
                "item": NetworkItem(5001, 12010, 1, 0b001),
            }))
            # Self-send (handled by ReceivedItems) -> ignored here.
            asyncio.run(uc.process_undertale_cmd(ctx, "PrintJSON", {
                "type": "ItemSend",
                "receiving": 1,
                "item": NetworkItem(5002, 12011, 1, 0),
            }))
            # Unrelated player send -> ignored.
            asyncio.run(uc.process_undertale_cmd(ctx, "PrintJSON", {
                "type": "ItemSend",
                "receiving": 3,
                "item": NetworkItem(5002, 12012, 2, 0),
            }))

            notify_path = root / uc.NOTIFY_FILE_NAME
            self.assertEqual(
                notify_path.read_text(encoding="utf-8").splitlines(),
                ["send|Sent Spaghetti to Papyrus"],
            )

    def test_notifications_command_toggles_queue_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ctx = _DummyContext(tmp)
            proc = uc.UndertaleCommandProcessor(ctx)
            out: list[str] = []
            proc.output = out.append  # type: ignore[method-assign]

            self.assertTrue(ctx.notifications_enabled)
            proc._cmd_notifications()
            self.assertFalse(ctx.notifications_enabled)
            self.assertIn("In-game notifications disabled.", out[-1])
            self.assertFalse(uc.queue_game_notification(ctx, "prog", "Should not write"))
            self.assertFalse((root / uc.NOTIFY_FILE_NAME).exists())

            proc._cmd_notifications()
            self.assertTrue(ctx.notifications_enabled)
            self.assertIn("In-game notifications enabled.", out[-1])
            self.assertTrue(uc.queue_game_notification(ctx, "prog", "Back online"))
            self.assertEqual(
                (root / uc.NOTIFY_FILE_NAME).read_text(encoding="utf-8").splitlines(),
                ["prog|Back online"],
            )


if __name__ == "__main__":
    unittest.main()
