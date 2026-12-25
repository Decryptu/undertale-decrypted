# Ported from jonloveslegos/Archipelago, worlds/undertale_beta/UndertaleClient.py
# at d761399d82480452e3c1c5a420079eef1e18d065 (release undertale-beta-2.0.0-3.2-fix), MIT License.
# Changed: patch into Utils.user_path with hash checks; add /launch, /resync, /profiles, /backup_save,
# /save_isolation, and /notifications; detect Steam libraries and Linux Proton installs/saves; throttle
# multi_watcher bounces and use check_locations; fix ReceivedItems rebuild, spare_sanity flag, and atomic
# client IPC; add per-seed save profile isolation and in-game HUD notifications; keep checks and goals made
# while disconnected; restart watchers after an error.
from __future__ import annotations
import os
import re
import asyncio
import copy
import subprocess
import sys
import textwrap
import time
import typing
import bsdiff4
import hashlib
import json
import shutil
import platformdirs
import platform
import urllib.request
import uuid
import zipfile
from collections import Counter, deque
from datetime import datetime, timezone

import Utils

from typing import Dict, List, Optional, Tuple
from NetUtils import NetworkItem, ClientStatus
from . import data_path
from .Locations import EVENT_LOCATIONS, advancement_table
from .Items import chaos_traps, item_table
from .er_data import classify_room_area
from .Spells import _undertale_procedural_spell
from MultiServer import mark_raw
from CommonClient import CommonContext, server_loop, \
    gui_enabled, ClientCommandProcessor, logger, get_base_parser, handle_url_arg
from Utils import async_start

UNDERTALE_STEAM_APP_ID = "391540"
UNDERTALE_STATUS_INTERVAL = 30.0
UNDERTALE_ONLINE_TIMEOUT = 60.0
UNDERTALE_ROOM_STATUS_KEY = "undertale_beta_room_status"

PROFILES_DIR_NAME = "_ap_profiles"
BACKUPS_DIR_NAME = "_backups"
ACTIVE_PROFILE_FILE = "active.json"
PROFILE_META_FILE = "meta.json"

NOTIFY_FILE_NAME = "ap_notify.msg"
TRACKER_FILE_NAME = "ap_tracker.txt"
EVENTS_FILE_NAME = "ap_events.txt"
CHAT_FILE_NAME = "ap_chat.txt"
SAY_FILE_NAME = "ap_say.txt"
MUSIC_FILE_NAME = "ap_music.map"
MODIFIERS_FILE_NAME = "ap_modifiers.txt"
TRAP_ITEMS = {
    item_table[name].code: name for name in (
        "Ice Trap", "LOVE Reduction Trap", "Max HP Reduction Trap",
        "ATK Reduction Trap", "DEF Reduction Trap", *chaos_traps.values(),
    )
}
# Trap names other TrapLink games send, by the Chaos Trap Type they turn into.
LINKED_TRAP_TYPES = {
    **{name.lower(): key for key, name in chaos_traps.items()},
    "army trap": "ambush", "enemy trap": "ambush", "monster trap": "ambush", "police trap": "ambush",
    "damage trap": "low_hp", "half damage trap": "low_hp", "one hit ko trap": "low_hp",
    "poison trap": "low_hp", "low health trap": "low_hp",
    "gold trap": "gold_thief", "thief trap": "gold_thief", "money trap": "gold_thief",
    "confuse trap": "reverse", "confusion trap": "reverse", "confound trap": "reverse",
    "controls trap": "reverse", "reversal trap": "reverse", "reverse controls trap": "reverse",
    "mirror trap": "reverse", "screen flip trap": "reverse",
    "darkness trap": "blackout", "dark trap": "blackout", "blind trap": "blackout", "fog trap": "blackout",
    "fear trap": "blackout", "spotlight trap": "blackout",
    "animal trap": "annoying_dog",
}
_VALID_NOTIFY_TAGS = frozenset({"prog", "useful", "trap", "send", "normal"})

_EXCHANGE_EXACT_FILES = frozenset({
    "total_pieces", "proc_spell_data.spell", "add.gift", "remove.gift", "fail.gift",
    "doorlock.locked", "team_players", "doorcheck.doorspot", "check.spot", "scout",
    "entrance_rando.dest", "roomrando.enabled", "spots.mine", "kills.amount",
    EVENTS_FILE_NAME, MUSIC_FILE_NAME, MODIFIERS_FILE_NAME,
    NOTIFY_FILE_NAME, TRACKER_FILE_NAME, CHAT_FILE_NAME, SAY_FILE_NAME, "monster_encounters.map", "starting_options.txt",
})
_EXCHANGE_SUFFIXES = (
    "only_tem", "disconnected", "connected", ".item", "items.itsem", ".victory",
    ".route", ".playerspot", ".mad", ".youdied", ".lv", ".flag", ".hint", ".pack",
    "roomrando", "no_chest", "hub_shop_cost", "hub_shop_count", "allow_gifting",
    ".tmp", ".traplink",
)


def is_exchange_file(filename: str) -> bool:
    """Return True if filename is an ephemeral client-game exchange file, not a player save."""
    lower = filename.lower()
    return lower in _EXCHANGE_EXACT_FILES or lower.endswith(_EXCHANGE_SUFFIXES)


def patch_info() -> dict:
    """Version and data.win hashes of the bundled patch, written by tools/build_patch.py."""
    return json.loads(data_path("patch.json"))


def patched_game_dir() -> str:
    """Directory holding the patched copy of UNDERTALE, independent of the working directory."""
    return Utils.user_path("Undertale")


def _clean_user_path(raw: Optional[str]) -> str:
    if not raw:
        return ""
    cleaned = raw.strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ("'", '"'):
        cleaned = cleaned[1:-1].strip()
    return os.path.expandvars(os.path.expanduser(cleaned))


def _dedupe_existing_dirs(paths: List[str]) -> List[str]:
    seen: set[str] = set()
    result: List[str] = []
    for path in paths:
        expanded = os.path.expandvars(os.path.expanduser(path))
        if not os.path.isdir(expanded):
            continue
        key = os.path.normcase(os.path.realpath(expanded))
        if key not in seen:
            seen.add(key)
            result.append(expanded)
    return result


def _registry_steam_root() -> Optional[str]:
    """Steam's own folder from the Windows registry, for installs outside Program Files."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            path = winreg.QueryValueEx(key, "SteamPath")[0]
    except (ImportError, OSError):
        return None
    return os.path.normpath(path) if isinstance(path, str) and path else None


def _steam_roots(system: Optional[str] = None) -> List[str]:
    sys_name = system or platform.system()
    if sys_name == "Linux":
        candidates = [
            "~/.local/share/Steam",
            "~/.steam/steam",
            "~/.steam/root",
            "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
            "~/snap/steam/common/.local/share/Steam",
        ]
    elif sys_name == "Windows":
        candidates = [
            r"C:\Program Files (x86)\Steam",
            r"C:\Program Files\Steam",
        ]
        registry_root = _registry_steam_root()
        if registry_root:
            candidates.insert(0, registry_root)
    else:
        candidates = []
    return _dedupe_existing_dirs(candidates)


def _steam_library_folders(system: Optional[str] = None) -> List[str]:
    sys_name = system or platform.system()
    roots = _steam_roots(sys_name)
    libraries = list(roots)
    for root in roots:
        vdf = os.path.join(root, "steamapps", "libraryfolders.vdf")
        if not os.path.isfile(vdf):
            continue
        try:
            with open(vdf, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except OSError:
            continue
        for match in re.finditer(r'"path"\s+"([^"]+)"', text):
            lib_path = match.group(1)
            if sys_name == "Windows":
                lib_path = lib_path.replace("\\\\", "\\")
            libraries.append(lib_path)
    return _dedupe_existing_dirs(libraries)


def find_steam_undertale_dir(
    hint: Optional[str] = None,
    system: Optional[str] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Locate the Windows Steam install of UNDERTALE (data.win).

    Returns (windows_install_dir, native_linux_dir). If only the native Linux build
    (assets/game.unx) is found on Linux, windows_install_dir is None and native_linux_dir
    points to it so callers can explain how to switch to Proton.
    """
    sys_name = system or platform.system()
    native_linux_dir: Optional[str] = None
    candidates: List[str] = []

    cleaned = _clean_user_path(hint)
    if cleaned:
        candidates.append(cleaned)
    for lib in _steam_library_folders(sys_name):
        candidates.append(os.path.join(lib, "steamapps", "common", "Undertale"))

    seen: set[str] = set()
    for candidate in candidates:
        if not os.path.isdir(candidate):
            continue
        key = os.path.normcase(os.path.realpath(candidate))
        if key in seen:
            continue
        seen.add(key)
        if os.path.isfile(os.path.join(candidate, "data.win")):
            return candidate, None
        if sys_name == "Linux" and os.path.isfile(os.path.join(candidate, "assets", "game.unx")):
            if native_linux_dir is None:
                native_linux_dir = candidate

    return None, native_linux_dir


def find_proton_compatdata(system: Optional[str] = None) -> Optional[str]:
    """Locate the Steam Proton compatdata directory for UNDERTALE (app 391540) on Linux."""
    sys_name = system or platform.system()
    if sys_name != "Linux":
        return None
    fallback: Optional[str] = None
    for lib in _steam_library_folders("Linux"):
        compat = os.path.join(lib, "steamapps", "compatdata", UNDERTALE_STEAM_APP_ID)
        appdata_local = os.path.join(compat, "pfx", "drive_c", "users", "steamuser", "AppData", "Local")
        if os.path.isdir(os.path.join(appdata_local, "UNDERTALEAP")):
            return compat
        if fallback is None and os.path.isdir(appdata_local):
            fallback = compat
    return fallback


def detect_save_game_folder(system: Optional[str] = None) -> Tuple[str, bool]:
    """Return (save_game_folder, is_detected) for UNDERTALEAP exchange files."""
    sys_name = system or platform.system()
    if sys_name == "Linux":
        compat = find_proton_compatdata("Linux")
        if compat:
            folder = os.path.join(
                compat, "pfx", "drive_c", "users", "steamuser", "AppData", "Local", "UNDERTALEAP"
            )
            os.makedirs(folder, exist_ok=True)
            return folder, True
        return platformdirs.user_config_dir(appname="UNDERTALEAP", ensure_exists=True, appauthor=False), False
    return platformdirs.user_config_dir(appname="UNDERTALEAP", ensure_exists=True, appauthor=False), True


def find_proton_launcher(
    compatdata: Optional[str] = None,
    system: Optional[str] = None,
) -> Optional[Tuple[List[str], Dict[str, str]]]:
    """Find a command prefix and environment to run a Windows .exe on Linux via Proton or Wine."""
    sys_name = system or platform.system()
    if sys_name != "Linux":
        return None
    env = Utils.env_cleared_lib_path() if hasattr(Utils, "env_cleared_lib_path") else os.environ.copy()
    prefix = os.path.join(compatdata, "pfx") if compatdata else None

    umu = shutil.which("umu-run")
    if umu:
        env["GAMEID"] = f"umu-{UNDERTALE_STEAM_APP_ID}"
        if prefix:
            env["WINEPREFIX"] = prefix
        return [umu], env

    if compatdata:
        steam_roots = _steam_roots("Linux")
        client_root = steam_roots[0] if steam_roots else os.path.expanduser("~/.steam/steam")
        proton_bins: List[str] = []
        for lib in _steam_library_folders("Linux"):
            common = os.path.join(lib, "steamapps", "common")
            if not os.path.isdir(common):
                continue
            try:
                entries = sorted(os.listdir(common), reverse=True)
            except OSError:
                continue
            for name in entries:
                if name.startswith("Proton"):
                    script = os.path.join(common, name, "proton")
                    if os.path.isfile(script):
                        if "Experimental" in name:
                            proton_bins.insert(0, script)
                        else:
                            proton_bins.append(script)
        if proton_bins:
            env["STEAM_COMPAT_DATA_PATH"] = compatdata
            env["STEAM_COMPAT_CLIENT_INSTALL_PATH"] = client_root
            return [proton_bins[0], "run"], env

    wine = shutil.which("wine")
    if wine:
        if prefix:
            env["WINEPREFIX"] = prefix
        return [wine], env

    return None


def launch_patched_game(
    game_dir: Optional[str] = None,
    system: Optional[str] = None,
) -> Tuple[bool, str]:
    """Start the patched UNDERTALEAP.exe from the patched game directory."""
    sys_name = system or platform.system()
    target_dir = game_dir or patched_game_dir()
    exe_path = os.path.join(target_dir, "UNDERTALEAP.exe")
    if not os.path.isfile(exe_path):
        fallback_exe = os.path.join(target_dir, "UNDERTALE.exe")
        if os.path.isfile(fallback_exe):
            exe_path = fallback_exe
        else:
            return False, (
                f"Cannot find patched game executable in {target_dir}. "
                "Run /auto_patch first."
            )

    data_win = os.path.join(target_dir, "data.win")
    if not os.path.isfile(data_win):
        return False, f"Cannot find data.win in {target_dir}. Run /auto_patch first."

    info = patch_info()
    with open(data_win, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest == info["vanilla_sha256"]:
        return False, f"The game in {target_dir} is not patched yet. Run /auto_patch first."
    if digest != info["patched_sha256"]:
        logger.warning(
            f"The game in {target_dir} is not Undertale Decrypted {info['version']} "
            "(another version or another patch). Run /auto_patch to update it."
        )

    if sys_name == "Windows":
        subprocess.Popen([exe_path], cwd=target_dir)
        return True, f"Launched {exe_path}"
    if sys_name == "Linux":
        launcher = find_proton_launcher(find_proton_compatdata("Linux"), "Linux")
        if launcher is None:
            return False, (
                f"Could not find Proton or Wine to launch {exe_path}. "
                "Start it manually with Proton or Wine."
            )
        cmd_prefix, env = launcher
        subprocess.Popen(cmd_prefix + [exe_path], cwd=target_dir, env=env)
        return True, f"Launched {exe_path} via {os.path.basename(cmd_prefix[0])}"
    return False, f"Automatic launch is not supported on {sys_name}. Start {exe_path} manually."


def atomic_write_text(path: str, content: str, retries: int = 3) -> None:
    """Write text atomically so the game never reads a half-written exchange file."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
        for attempt in range(max(1, retries)):
            try:
                os.replace(tmp_path, path)
                return
            except PermissionError:
                if attempt + 1 < retries:
                    time.sleep(0.01 * (attempt + 1))
                else:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(content)
                        f.flush()
                    return
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def safe_append_lines(path: str, lines: typing.Iterable[str], retries: int = 3) -> None:
    """Append lines with brief retry on transient Windows file-lock errors."""
    payload = "".join(lines)
    if not payload:
        return
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    for attempt in range(max(1, retries)):
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
            return
        except OSError:
            if attempt + 1 >= retries:
                raise
            time.sleep(0.01 * (attempt + 1))


def _sanitize_slug(raw: str, fallback: str = "player", max_len: int = 24) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", (raw or "").strip()).strip("_-")
    if not cleaned:
        return fallback
    return cleaned[:max_len]


def make_profile_id(seed_name: str, team: int, slot: int, slot_name: str = "") -> str:
    """Build a deterministic, filesystem-safe save profile ID for a seed and slot."""
    slug = _sanitize_slug(slot_name, fallback="player")
    seed_hash = hashlib.sha256(str(seed_name).encode("utf-8")).hexdigest()[:12]
    return f"{slug}_t{team}_s{slot}_{seed_hash}"


def list_save_files(save_folder: str) -> List[str]:
    """Return sorted basenames of non-exchange player save files in save_folder."""
    if not save_folder or not os.path.isdir(save_folder):
        return []
    result: List[str] = []
    try:
        entries = list(os.scandir(save_folder))
    except OSError:
        return []
    for entry in entries:
        if entry.is_file() and not is_exchange_file(entry.name):
            result.append(entry.name)
    result.sort()
    return result


def read_active_profile(save_folder: str) -> Optional[dict]:
    """Read active profile metadata from _ap_profiles/active.json, if present."""
    active_path = os.path.join(save_folder, PROFILES_DIR_NAME, ACTIVE_PROFILE_FILE)
    if not os.path.isfile(active_path):
        return None
    try:
        with open(active_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def backup_save_files(save_folder: str, label: str = "manual") -> Optional[str]:
    """Copy current player save files into a timestamped backup folder under _ap_profiles/_backups."""
    save_files = list_save_files(save_folder)
    if not save_files:
        return None
    stamp = time.strftime("%Y%m%d-%H%M%S")
    safe_label = _sanitize_slug(label, fallback="backup", max_len=32)
    backups_root = os.path.join(save_folder, PROFILES_DIR_NAME, BACKUPS_DIR_NAME)
    backup_dir = os.path.join(backups_root, f"{stamp}_{safe_label}")
    if os.path.exists(backup_dir):
        backup_dir = f"{backup_dir}_{uuid.uuid4().hex[:6]}"
    os.makedirs(backup_dir, exist_ok=True)
    for filename in save_files:
        shutil.copy2(os.path.join(save_folder, filename), os.path.join(backup_dir, filename))
    return backup_dir


def snapshot_active_profile(save_folder: str, profile_id: Optional[str] = None) -> int:
    """Snapshot current player save files into their profile archive directory."""
    if not save_folder or not os.path.isdir(save_folder):
        return 0
    if not profile_id:
        active = read_active_profile(save_folder)
        profile_id = active.get("profile_id") if active else None
    if not profile_id:
        return 0
    profile_dir = os.path.join(save_folder, PROFILES_DIR_NAME, profile_id)
    os.makedirs(profile_dir, exist_ok=True)
    current_files = list_save_files(save_folder)
    current_set = set(current_files)
    for filename in current_files:
        shutil.copy2(os.path.join(save_folder, filename), os.path.join(profile_dir, filename))
    # Remove files that no longer exist in the active save (except meta.json).
    try:
        for entry in os.scandir(profile_dir):
            if entry.is_file() and entry.name != PROFILE_META_FILE and entry.name not in current_set:
                try:
                    os.remove(entry.path)
                except OSError:
                    pass
    except OSError:
        pass
    return len(current_files)


def switch_save_profile(
    save_folder: str,
    seed_name: str,
    team: int,
    slot: int,
    slot_name: str = "",
    adopt_untracked: bool = False,
) -> Tuple[str, str, Optional[str]]:
    """Switch active player saves in save_folder to the profile for (seed_name, team, slot).

    With adopt_untracked, saves that belong to no profile become this new profile's saves instead of
    being set aside (a run started before save profiles worked). They are backed up either way.

    Returns (profile_id, status, backup_path) where status is one of:
    'unchanged', 'restored', 'created', 'adopted'.
    """
    os.makedirs(save_folder, exist_ok=True)
    profiles_root = os.path.join(save_folder, PROFILES_DIR_NAME)
    os.makedirs(profiles_root, exist_ok=True)

    target_id = make_profile_id(seed_name, team, slot, slot_name)
    active = read_active_profile(save_folder)
    active_id = active.get("profile_id") if active else None
    meta = {
        "profile_id": target_id,
        "seed_name": str(seed_name),
        "slot_name": slot_name,
        "team": team,
        "slot": slot,
        "updated_at": time.time(),
    }
    target_dir = os.path.join(profiles_root, target_id)
    active_path = os.path.join(profiles_root, ACTIVE_PROFILE_FILE)

    if active_id == target_id:
        os.makedirs(target_dir, exist_ok=True)
        atomic_write_text(os.path.join(target_dir, PROFILE_META_FILE), json.dumps(meta, indent=2) + "\n")
        atomic_write_text(active_path, json.dumps(meta, indent=2) + "\n")
        return target_id, "unchanged", None

    backup_path: Optional[str] = None
    current_files = list_save_files(save_folder)
    adopted = bool(adopt_untracked and current_files and not active_id and not os.path.isdir(target_dir))
    if adopted:
        backup_path = backup_save_files(save_folder, label="untracked")
    elif current_files:
        if active_id:
            snapshot_active_profile(save_folder, active_id)
        else:
            backup_path = backup_save_files(save_folder, label="untracked")
        for filename in current_files:
            try:
                os.remove(os.path.join(save_folder, filename))
            except OSError as error:
                logger.warning(f"Could not move previous save file {filename}: {error}")

    restored = False
    if os.path.isdir(target_dir):
        for entry in os.scandir(target_dir):
            if entry.is_file() and entry.name != PROFILE_META_FILE:
                shutil.copy2(entry.path, os.path.join(save_folder, entry.name))
                restored = True
    else:
        os.makedirs(target_dir, exist_ok=True)

    atomic_write_text(os.path.join(target_dir, PROFILE_META_FILE), json.dumps(meta, indent=2) + "\n")
    atomic_write_text(active_path, json.dumps(meta, indent=2) + "\n")
    status = "adopted" if adopted else "restored" if restored else "created"
    return target_id, status, backup_path


def list_save_profiles(save_folder: str) -> List[dict]:
    """List stored save profiles in save_folder/_ap_profiles."""
    profiles_root = os.path.join(save_folder, PROFILES_DIR_NAME)
    if not os.path.isdir(profiles_root):
        return []
    active = read_active_profile(save_folder)
    active_id = active.get("profile_id") if active else None
    profiles: List[dict] = []
    for entry in sorted(os.scandir(profiles_root), key=lambda e: e.name):
        if not entry.is_dir() or entry.name == BACKUPS_DIR_NAME:
            continue
        meta_path = os.path.join(entry.path, PROFILE_META_FILE)
        meta: dict = {}
        if os.path.isfile(meta_path):
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    meta = loaded
            except (OSError, json.JSONDecodeError):
                pass
        if entry.name == active_id:
            file_count = len(list_save_files(save_folder))
        else:
            file_count = sum(
                1 for f in os.scandir(entry.path) if f.is_file() and f.name != PROFILE_META_FILE
            )
        profiles.append({
            "profile_id": entry.name,
            "seed_name": meta.get("seed_name", ""),
            "slot_name": meta.get("slot_name", ""),
            "team": meta.get("team"),
            "slot": meta.get("slot"),
            "active": entry.name == active_id,
            "file_count": file_count,
        })
    return profiles


def read_game_checks(folder: str, server_locations: typing.Container[int]) -> set[int]:
    """Location IDs the game reported in check.spot, ap_events.txt and doorcheck.doorspot."""
    found: set[int] = set()

    def read_lines(name: str) -> List[str]:
        try:
            with open(os.path.join(folder, name), "r", encoding="utf-8", errors="replace") as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []
        except OSError as error:
            logger.debug(f"Error reading {name}: {error}")
            return []

    for line in read_lines("check.spot"):
        try:
            found.add(int(line) + 12000)
        except ValueError:
            continue
    for line in read_lines(EVENTS_FILE_NAME):
        name = EVENT_LOCATIONS.get(line.strip())
        if name and advancement_table[name].id in server_locations:
            found.add(advancement_table[name].id)
    for line in read_lines("doorcheck.doorspot"):
        door = advancement_table.get(f"Approach Door {line}")
        if door:
            found.add(door.id)
    return found


def check_patched_game(game_dir: Optional[str] = None) -> None:
    """Warn when the patched copy in Undertale/ is missing, unpatched or from another build."""
    target_dir = game_dir or patched_game_dir()
    game = os.path.join(target_dir, "data.win")
    if not os.path.isfile(game):
        logger.info(f"No patched game found in {target_dir}. Run /auto_patch to set up UNDERTALE.")
        return
    info = patch_info()
    with open(game, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest == info["patched_sha256"]:
        return
    if digest == info["vanilla_sha256"]:
        logger.warning(f"The game in {target_dir} is not patched yet. Run /auto_patch.")
    else:
        logger.warning(f"The game in {target_dir} is not Undertale Decrypted {info['version']} (another "
                       "version or another patch). Run /auto_patch to update it.")


undertale_gifting_options = {
    "AcceptsAnyGift": False,
    "DesiredTraits": [
        "Trap", "Heal", "Speed", "Consumable", "Food", "Health"
    ],
    "MinimumGiftVersion": 2,
}

undertale_gifts = {
    "1": {
        "ItemName": "Monster Candy",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.45,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.45,
                "Duration": 1,
            }
        ]
    },
    "7": {
        "ItemName": "Spider Donut",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.54,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.54,
                "Duration": 1,
            }
        ]
    },
    "10": {
        "ItemName": "Spider Cider",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1.09,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1.09,
                "Duration": 1,
            }
        ]
    },
    "11": {
        "ItemName": "Butterscotch Pie",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 4.5,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 4.5,
                "Duration": 1,
            }
        ]
    },
    "63": {
        "ItemName": "Snail Pie",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 4.45,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 4.45,
                "Duration": 1,
            }
        ]
    },
    "16": {
        "ItemName": "Snowman Piece",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 2.04,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 2.04,
                "Duration": 1,
            }
        ]
    },
    "17": {
        "ItemName": "Nice Cream",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.68,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.68,
                "Duration": 1,
            }
        ]
    },
    "19": {
        "ItemName": "Bisicle",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1,
                "Duration": 1,
            }
        ]
    },
    "20": {
        "ItemName": "Unisicle",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.5,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.5,
                "Duration": 1,
            }
        ]
    },
    "21": {
        "ItemName": "Cinnamon Bunny",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1,
                "Duration": 1,
            }
        ]
    },
    "35": {
        "ItemName": "Astronaut Food",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.95,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.95,
                "Duration": 1,
            }
        ]
    },
    "37": {
        "ItemName": "Crab Apple",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.81,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.81,
                "Duration": 1,
            }
        ]
    },
    "41": {
        "ItemName": "Sea Tea",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.6,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.45,
                "Duration": 1,
            },
            {
                "Trait": "Speed",
                "Quality": 1,
                "Duration": 1,
            }
        ]
    },
    "23": {
        "ItemName": "Abandoned Quiche",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1.54,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1.54,
                "Duration": 1,
            }
        ]
    },
    "22": {
        "ItemName": "Temmie Flakes",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.09,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.09,
                "Duration": 1,
            }
        ]
    },
    "28": {
        "ItemName": "Dog Salad",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.45,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.45,
                "Duration": 1,
            }
        ]
    },
    "36": {
        "ItemName": "Instant Noodles",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 2.72,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 2.72,
                "Duration": 1,
            }
        ]
    },
    "38": {
        "ItemName": "Hot Dog...?",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.9,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.9,
                "Duration": 1,
            }
        ]
    },
    "39": {
        "ItemName": "Hot Cat",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.95,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.95,
                "Duration": 1,
            }
        ]
    },
    "59": {
        "ItemName": "Junk Food",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.77,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.77,
                "Duration": 1,
            }
        ]
    },
    "62": {
        "ItemName": "Hush Puppy",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 2.96,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 2.96,
                "Duration": 1,
            }
        ]
    },
    "42": {
        "ItemName": "Starfait",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.63,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.63,
                "Duration": 1,
            }
        ]
    },
    "40": {
        "ItemName": "Glamburger",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1.22,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1.22,
                "Duration": 1,
            }
        ]
    },
    "43": {
        "ItemName": "Legendary Hero",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1.81,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1.81,
                "Duration": 1,
            }
        ]
    },
    "61": {
        "ItemName": "Face Steak",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 2.72,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 2.72,
                "Duration": 1,
            }
        ]
    },
    "58": {
        "ItemName": "Popato Chisps",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.59,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.59,
                "Duration": 1,
            }
        ]
    },
    "18": {
        "ItemName": "Puppydough Icecream",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 1.27,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 1.27,
                "Duration": 1,
            }
        ]
    },
    "6": {
        "ItemName": "Pumpkin Rings",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.36,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.36,
                "Duration": 1,
            }
        ]
    },
    "2": {
        "ItemName": "Croquet Roll",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.68,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.68,
                "Duration": 1,
            }
        ]
    },
    "9": {
        "ItemName": "Ghost Fruit",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.72,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.72,
                "Duration": 1,
            }
        ]
    },
    "8": {
        "ItemName": "Stoic Onion",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.22,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.22,
                "Duration": 1,
            }
        ]
    },
    "5": {
        "ItemName": "Rock Candy",
        "Amount": 1,
        "ItemValue": 0,
        "Traits": [
            {
                "Trait": "Consumable",
                "Quality": 0.04,
                "Duration": 1,
            },
            {
                "Trait": "Heal",
                "Quality": 0.04,
                "Duration": 1,
            }
        ]
    },
}


async def pop_object(ctx, key: str, value: str):
    await ctx.send_msgs([
        {
            "cmd": "Set",
            "key": key,
            "default": {},
            "want_reply": False,
            "operations": [
                {"operation": "pop", "value": value}
            ]
        }
    ])


async def pick_gift_recipient(ctx, gift: str):
    if "]:::[" not in gift:
        return
    item_id, most_applicable_slot = gift.split("]:::[", maxsplit=1)
    gift_base = undertale_gifts.get(item_id)
    if gift_base is None:
        return
    chosen_slot = ctx.slot
    for slot, name in ctx.player_names.items():
        if name == most_applicable_slot:
            chosen_slot = slot
            break
    motherbox = ctx.stored_data.get(ctx.motherbox_key)
    found_giftee = False
    if isinstance(motherbox, dict):
        for slot, info in motherbox.items():
            if not isinstance(info, dict):
                continue
            try:
                slot_int = int(slot)
            except (TypeError, ValueError):
                continue
            if slot_int == chosen_slot:
                found_giftee = True
                desired_traits = info.get("DesiredTraits") or []
                desire = len(set(desired_traits).intersection(
                    trait["Trait"] for trait in gift_base["Traits"]
                ))
                if not info.get("IsOpen", False) or (desire <= 0 and not info.get("AcceptsAnyGift", False)):
                    chosen_slot = ctx.slot
    if not found_giftee:
        chosen_slot = ctx.slot
    item_uuid = uuid.uuid4().hex
    item = {
        **gift_base,
        "ID": item_uuid,
        "Sender": ctx.player_names[ctx.slot],
        "Receiver": ctx.player_names[chosen_slot],
        "SenderTeam": ctx.team,
        "ReceiverTeam": ctx.team,
        "IsRefund": False
    }
    if chosen_slot == ctx.slot:
        safe_append_lines(os.path.join(ctx.save_game_folder, "fail.gift"), [item_id + "\n"])
    else:
        await update_object(ctx, f"Giftbox;{ctx.team};{chosen_slot}", {
            item_uuid: item,
        })


async def pop_gift(ctx):
    giftbox = ctx.stored_data.get(ctx.giftbox_key)
    if isinstance(giftbox, dict) and giftbox:
        key, gift = giftbox.popitem()
        await pop_object(ctx, ctx.giftbox_key, key)
        if not isinstance(gift, dict):
            return
        # first, special cases
        item_to_write = "22"
        raw_traits = gift.get("Traits") or []
        traits = [trait.get("Trait", "") for trait in raw_traits if isinstance(trait, dict)]
        qualities = [trait.get("Quality", 1.0) for trait in raw_traits if isinstance(trait, dict)]
        if "Trap" in traits:
            item_to_write = "trap"
        elif "Speed" in traits:
            item_to_write = "41"
        elif any(x in traits for x in ["Consumable", "Food", "Heal", "Health"]):
            target_quality = next(
                (q for t, q in zip(traits, qualities) if t in ("Consumable", "Food", "Heal", "Health")),
                1.0,
            )
            closeness = 999999.0
            for item in undertale_gifts:
                diff = abs(undertale_gifts[item]["Traits"][0]["Quality"] - target_quality)
                if diff < closeness:
                    closeness = diff
                    item_to_write = item
        safe_append_lines(os.path.join(ctx.save_game_folder, "add.gift"), [str(item_to_write) + "\n"])


async def update_object(ctx, key: str, value: typing.Dict):
    await ctx.send_msgs([
        {
            "cmd": "Set",
            "key": key,
            "default": {},
            "want_reply": False,
            "operations": [
                {"operation": "update", "value": value}
            ]
        }
    ])


async def initialize_giftboxes(ctx, giftbox_key: str, motherbox_key: str, is_open: bool):
    ctx.set_notify(motherbox_key, giftbox_key)
    await update_object(ctx, f"Giftboxes;{ctx.team}", {f"{ctx.slot}":
        {
            "IsOpen": is_open,
            **undertale_gifting_options
        }})
    ctx.gifting = is_open


class UndertaleCommandProcessor(ClientCommandProcessor):
    def __init__(self, ctx):
        super().__init__(ctx)

    def _cmd_gift(self):
        """Toggles gifting for the current game."""
        if not isinstance(self.ctx, UndertaleContext) or self.ctx.slot is None:
            self.output("Connect to a multiworld room first before toggling gifting.")
            return
        self.ctx.gifting = not bool(getattr(self.ctx, "gifting", False))
        self.ctx.enable_gifting = self.ctx.gifting
        self.output(f"Gifting set to {self.ctx.gifting}")
        if self.ctx.save_game_folder and os.path.isdir(self.ctx.save_game_folder):
            atomic_write_text(
                os.path.join(self.ctx.save_game_folder, "allow_gifting"),
                str(self.ctx.gifting),
            )
        async_start(update_object(
            self.ctx,
            f"Giftboxes;{self.ctx.team}",
            {f"{self.ctx.slot}": {"IsOpen": self.ctx.gifting, **undertale_gifting_options}},
        ))

    def _cmd_resync(self):
        """Manually trigger a resync of items and checked locations."""
        if isinstance(self.ctx, UndertaleContext):
            self.output("Syncing items.")
            self.ctx.syncing = True

    def _cmd_patch(self):
        """Patch the game. Only use this command if /auto_patch fails."""
        if isinstance(self.ctx, UndertaleContext):
            os.makedirs(name=patched_game_dir(), exist_ok=True)
            if self.ctx.patch_game():
                self.output("Patched. Run /launch to start the game.")

    @mark_raw
    def _cmd_savepath(self, directory: typing.Optional[str] = ""):
        """Show the save data folder, or change it to the given one."""
        if isinstance(self.ctx, UndertaleContext):
            cleaned = _clean_user_path(directory)
            if not cleaned:
                self.output(f"Current save folder: {self.ctx.save_game_folder}")
                return
            try:
                os.makedirs(cleaned, exist_ok=True)
            except OSError as error:
                self.output(f"ERROR: Cannot use {cleaned}: {error}")
                return
            # The old folder's profile and exchange files do not belong to the new one.
            self.ctx._snapshot_save_profile()
            self.ctx.clear_undertale_files()
            self.ctx.active_profile_id = None
            self.ctx.save_game_folder = cleaned
            self.ctx.save_folder_detected = True
            self.output("Changed to the following directory: " + self.ctx.save_game_folder)
            if self.ctx.slot is not None:
                self.output("Reconnect to the room to set up this folder.")

    def _cmd_launch(self):
        """Launch the patched copy of UNDERTALE."""
        if isinstance(self.ctx, UndertaleContext):
            ok, msg = launch_patched_game()
            self.output(msg)

    @mark_raw
    def _cmd_auto_patch(self, steaminstall: typing.Optional[str] = ""):
        """Patch the game automatically."""
        if isinstance(self.ctx, UndertaleContext):
            target_dir = patched_game_dir()
            os.makedirs(name=target_dir, exist_ok=True)
            install_dir, native_linux_dir = find_steam_undertale_dir(steaminstall)
            if install_dir is None:
                if native_linux_dir is not None:
                    self.output(
                        f"ERROR: Found the native Linux build of UNDERTALE at {native_linux_dir} "
                        "(assets/game.unx), but the patch requires the Windows build. In Steam, "
                        "right-click UNDERTALE -> Properties -> Compatibility -> Force the use of "
                        "a specific Steam Play compatibility tool (Proton), let Steam download "
                        "the Windows version, then run /auto_patch again."
                    )
                else:
                    self.output(
                        "ERROR: Cannot find Undertale (data.win). Please rerun the command with "
                        "the correct folder: \"/auto_patch <Undertale directory>\"."
                    )
                return

            try:
                shutil.copytree(install_dir, target_dir, dirs_exist_ok=True)
                steam_api = os.path.join(target_dir, "steam_api.dll")
                if os.path.isfile(steam_api):
                    os.remove(steam_api)
                vanilla_exe = os.path.join(target_dir, "UNDERTALE.exe")
                patched_exe = os.path.join(target_dir, "UNDERTALEAP.exe")
                if os.path.isfile(vanilla_exe):
                    os.replace(vanilla_exe, patched_exe)
            except OSError as error:  # shutil.Error included
                logger.debug("Could not copy the game", exc_info=True)
                self.output(
                    f"ERROR: Could not copy the game from {install_dir} to {target_dir}. Close UNDERTALE if it "
                    f"is running, check that the two folders are different, then try again. ({str(error)[:300]})"
                )
                return

            if self.ctx.patch_game():
                if platform.system() == "Linux" and not self.ctx.save_folder_detected:
                    folder, detected = detect_save_game_folder("Linux")
                    self.ctx.save_game_folder = folder
                    self.ctx.save_folder_detected = detected
                self.output(f"Patching successful! Patched game is in {target_dir}. Run /launch to start the game.")

    def _cmd_online(self):
        """Toggles seeing other Undertale players."""
        if isinstance(self.ctx, UndertaleContext):
            self.ctx.update_online_mode(not ("Online" in self.ctx.tags))
            if "Online" in self.ctx.tags:
                self.output("Now online.")
            else:
                self.output("Now offline.")

    def _cmd_deathlink(self):
        """Toggles deathlink"""
        if isinstance(self.ctx, UndertaleContext):
            self.ctx.deathlink_status = not self.ctx.deathlink_status
            if self.ctx.deathlink_status:
                self.output("Deathlink enabled.")
            else:
                self.output("Deathlink disabled.")

    def _cmd_profiles(self):
        """List stored per-seed save profiles in the save folder."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        folder = self.ctx.save_game_folder
        profiles = list_save_profiles(folder)
        if not profiles:
            self.output(f"No save profiles stored in {folder} yet.")
            return
        self.output(f"Save profiles in {folder} (isolation={'on' if self.ctx.save_isolation else 'off'}):")
        for prof in profiles:
            marker = "*" if prof["active"] else " "
            slot_label = prof["slot_name"] or f"slot {prof['slot']}"
            seed_label = prof["seed_name"] or "unknown seed"
            self.output(
                f" {marker} {prof['profile_id']}  ({slot_label}, seed {seed_label}, {prof['file_count']} files)"
            )

    @mark_raw
    def _cmd_backup_save(self, label: typing.Optional[str] = ""):
        """Back up current UNDERTALEAP save files to _ap_profiles/_backups."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        backup_dir = backup_save_files(self.ctx.save_game_folder, label=label or "manual")
        if backup_dir:
            self.output(f"Backed up current save files to {backup_dir}")
        else:
            self.output(f"No player save files found in {self.ctx.save_game_folder} to back up.")

    def _cmd_save_isolation(self):
        """Toggle automatic per-seed save profile switching."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        self.ctx.save_isolation = not self.ctx.save_isolation
        state = "enabled" if self.ctx.save_isolation else "disabled"
        self.output(f"Per-seed save isolation {state}.")

    def _cmd_notifications(self):
        """Toggle in-game HUD item and check notifications."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        self.ctx.notifications_enabled = not self.ctx.notifications_enabled
        state = "enabled" if self.ctx.notifications_enabled else "disabled"
        self.output(f"In-game notifications {state}.")

    def _cmd_stats(self):
        """Show current run statistics."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        self.output(format_run_summary(self.ctx))

    def _cmd_support_bundle(self):
        """Export a password-redacted ZIP support bundle for troubleshooting."""
        if not isinstance(self.ctx, UndertaleContext):
            return
        try:
            zip_path = export_support_bundle(self.ctx)
            self.output(f"Support bundle exported to {zip_path}")
        except Exception as error:
            self.output(f"Could not export support bundle: {error}")

    def _cmd_diagnostics(self):
        """Alias for /support_bundle."""
        self._cmd_support_bundle()


class InGameCommandProcessor(UndertaleCommandProcessor):
    """Runs what the player types in the game and answers there too."""

    def output(self, text: str):
        super().output(text)
        add_chat_text(self.ctx, text)


class UndertaleContext(CommonContext):
    tags = {"AP", "Online"}
    game = "Undertale Beta"
    command_processor = UndertaleCommandProcessor
    items_handling = 0b111
    route = None
    pieces_needed = None
    completed_routes = None
    completed_count = 0
    kill_pack_size = None
    spare_pack_size = None
    spare_max = None
    giftbox_key = ""
    motherbox_key = ""
    enable_gifting = False
    gifting = False
    initialize_gifting = False
    entrances: List[Tuple[str, str]] = None
    locked_doors: List[str] = None
    save_game_folder: str = ""

    def __init__(self, server_address, password):
        super().__init__(server_address, password)
        self.pieces_needed = 0
        self.kill_pack_size = 1
        self.spare_pack_size = 1
        self.spare_max = 0
        self.finished_game = False
        self.game = "Undertale Beta"
        self.got_deathlink = False
        self.syncing = False
        self.giftbox_key = ""
        self.motherbox_key = ""
        self.enable_gifting = False
        self.gifting = False
        self.initialize_gifting = False
        self.deathlink_status = False
        self.death_link_amnesty = 1
        self.unsent_deaths = 0
        self.run_started_at: float = time.monotonic()
        self.total_deaths: int = 0
        self.deathlinks_sent: int = 0
        self.deathlinks_received: int = 0
        self.latest_release_version: Optional[str] = None
        self.tem_armor = False
        self.entrances = []
        self.initial_locked_doors: List[str] = []
        self.locked_doors = []
        self.completed_count = 0
        self.completed_routes = {"pacifist": 0, "genocide": 0, "neutral": 0}
        self.last_sent_position: Optional[tuple] = None
        self.last_room: Optional[str] = None
        self.last_status_write: float = 0.0
        self.other_undertale_status: Dict[int, dict] = {}
        # self.save_game_folder: files go in this path to pass data between us and the actual game
        self.save_game_folder, self.save_folder_detected = detect_save_game_folder()
        self.save_isolation: bool = True
        self.active_profile_id: Optional[str] = None
        self.notifications_enabled: bool = True
        self.notified_item_count: Optional[int] = None
        self.trap_link_enabled = False
        self.tracker_race = False
        self.logic_lock = asyncio.Lock()
        self.logic_slot_data: Optional[dict] = None
        self.logic_world: typing.Any = None
        self.logic_locations: Optional[set[int]] = None
        self.logic_item_count = -1
        self.chat_lines: deque[str] = deque(maxlen=CHAT_HISTORY)
        self.chat_changed = False
        self.randomize_fight_button = False
        self.chaos_trap_types: set[str] = set()
        self.recent_trap_links: dict[tuple[str, float, str], float] = {}
        self.package_lock = asyncio.Lock()

    def patch_game(self, game_dir: Optional[str] = None) -> bool:
        target_dir = game_dir or patched_game_dir()
        game = os.path.join(target_dir, "data.win")
        if not os.path.isfile(game):
            logger.error(f"Cannot patch: {game} not found. Run /auto_patch with your Steam UNDERTALE folder.")
            return False
        info = patch_info()
        with open(game, "rb") as f:
            original = f.read()
        digest = hashlib.sha256(original).hexdigest()
        if digest == info["patched_sha256"]:
            logger.info(f"The game is already patched (Undertale Decrypted {info['version']}).")
        elif digest != info["vanilla_sha256"]:
            logger.error("Cannot patch: this data.win is not the Steam release of UNDERTALE this patch is made "
                         "for (version 1.08, Steam build 4279148). If it is modded or already patched by another "
                         "Undertale randomizer, let Steam verify the game files, then run /auto_patch again. "
                         "GOG and itch.io builds are unsupported. Use /auto_patch with a clean Windows Steam install.")
            return False
        else:
            patched = bsdiff4.patch(original, data_path("patch.bsdiff"))
            if hashlib.sha256(patched).hexdigest() != info["patched_sha256"]:
                logger.error("Patching produced an unexpected game file; the original was left unchanged.")
                return False
            with open(game, "wb") as f:
                f.write(patched)
            logger.info(f"Patched the game to Undertale Decrypted {info['version']}.")
        custom_sprites_dir = os.path.join(target_dir, "Custom Sprites")
        os.makedirs(name=custom_sprites_dir, exist_ok=True)
        which_char = os.path.join(custom_sprites_dir, "which_character.txt")
        if not os.path.isfile(which_char):
            with open(which_char, "w", encoding="utf-8") as f:
                f.writelines(["// Put the folder name of the sprites you want to play as, make sure it is the only "
                              "line other than this one.\n", "frisk"])
        return True

    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def _snapshot_save_profile(self):
        if self.save_isolation and self.active_profile_id and self.save_game_folder:
            try:
                snapshot_active_profile(self.save_game_folder, self.active_profile_id)
            except OSError as error:
                logger.warning(f"Could not snapshot save profile {self.active_profile_id}: {error}")

    def reset_session_state(self):
        super().reset_session_state()
        self.completed_routes = {"pacifist": 0, "genocide": 0, "neutral": 0}
        self.unsent_deaths = 0
        self.run_started_at = time.monotonic()
        self.total_deaths = 0
        self.deathlinks_sent = 0
        self.deathlinks_received = 0

    def _keep_unsent_progress(self, path: str) -> None:
        """Remember checks and goals the game wrote while disconnected, before their files are deleted.

        CommonClient sends locations_checked and finished_game again after connecting, and clears both
        when the next room or slot is another one. Without an earlier connection nobody knows whose
        progress the files hold, so they are dropped.
        """
        if self.connected_identity is None:
            return
        self.locations_checked |= read_game_checks(path, self.server_locations)
        try:
            victories = [name for name in os.listdir(path) if name.endswith("victory")]
        except OSError:
            return
        for name in victories:
            if self.route == "all_routes":
                for route_name in self.completed_routes:
                    if route_name in name:
                        self.completed_routes[route_name] = 1
            elif self.route and self.route in name:
                self.finished_game = True

    def clear_undertale_files(self):
        path = self.save_game_folder
        self.last_sent_position = None
        self.last_room = None
        self.last_status_write = 0.0
        self.other_undertale_status = {}
        self.notified_item_count = None
        self.recent_trap_links.clear()
        self.reset_logic(None)
        self.chat_changed = bool(self.chat_lines)
        if not path or not os.path.isdir(path):
            return
        self._keep_unsent_progress(path)
        try:
            entries = list(os.scandir(path))
        except OSError as error:
            logger.warning(f"Could not scan save folder {path}: {error}")
            return
        for entry in entries:
            if not entry.is_file():
                continue
            if is_exchange_file(entry.name):
                try:
                    os.remove(entry.path)
                except OSError as error:
                    logger.debug(f"Could not remove {entry.path}: {error}")

    def reset_logic(self, slot_data: Optional[dict]) -> None:
        self.logic_slot_data = slot_data
        self.logic_world = None
        self.logic_locations = None
        self.logic_item_count = -1

    def prepare_connection(self) -> None:
        self.clear_undertale_files()
        check_patched_game()
        if platform.system() == "Linux" and not self.save_folder_detected:
            logger.warning(
                f"No Steam Proton prefix found for UNDERTALE (app {UNDERTALE_STEAM_APP_ID}); "
                f"using {self.save_game_folder}. If the game runs in Proton or Wine, point the "
                "client at its UNDERTALEAP save folder with /savepath <path>."
            )

    async def connect(self, address: typing.Optional[str] = None):
        self.prepare_connection()
        await super().connect(address)

    async def disconnect(self, allow_autoreconnect: bool = False):
        self._snapshot_save_profile()
        self.clear_undertale_files()
        await super().disconnect(allow_autoreconnect)

    async def connection_closed(self):
        self._snapshot_save_profile()
        self.clear_undertale_files()
        if self.save_game_folder:
            os.makedirs(self.save_game_folder, exist_ok=True)
            atomic_write_text(os.path.join(self.save_game_folder, "disconnected"), "")
        await super().connection_closed()

    async def shutdown(self):
        self._snapshot_save_profile()
        self.clear_undertale_files()
        await super().shutdown()

    def update_online_mode(self, online):
        old_tags = self.tags.copy()
        if online:
            self.tags.add("Online")
        else:
            self.tags -= {"Online"}
        if old_tags != self.tags and self.server and not self.server.socket.closed:
            async_start(self.send_msgs([{"cmd": "ConnectUpdate", "tags": self.tags}]))

    def on_package(self, cmd: str, args: dict):
        if cmd == "Connected":
            self.game = self.slot_info[self.slot].game
        async_start(self._process_package(cmd, args))

    async def _process_package(self, cmd: str, args: dict):
        # One at a time and in order: items must not be written halfway through the Connected setup.
        async with self.package_lock:
            try:
                await process_undertale_cmd(self, cmd, args)
            except Exception:
                logger.exception(f"Could not process {cmd} from the server. Type /resync, or reconnect if it persists.")
        if cmd in ("Connected", "ReceivedItems"):
            await refresh_logic(self)

    def on_print_json(self, args: dict):
        super().on_print_json(args)
        if is_chat_worthy(self, args):
            add_chat_text(self, self.rawjsontotextparser(copy.deepcopy(args["data"])))
        msg_type = args.get("type")
        if msg_type == "Chat" and args.get("slot") != self.slot:
            text = str(args.get("message", "")).strip()
            if text and not text.startswith("!"):
                queue_game_notification(self, "normal", f"{_lookup_player_name(self, args.get('slot'))}: {text}")
        elif msg_type == "Hint" and not args.get("found", False) and self.slot is not None:
            raw_item = args.get("item")
            receiving = args.get("receiving")
            net_item = None
            if isinstance(raw_item, NetworkItem):
                net_item = raw_item
            elif isinstance(raw_item, (list, tuple)) and len(raw_item) >= 4:
                net_item = NetworkItem(*raw_item[:4])
            elif isinstance(raw_item, dict) and "item" in raw_item and "player" in raw_item:
                net_item = NetworkItem(
                    raw_item["item"],
                    raw_item.get("location", 0),
                    raw_item["player"],
                    raw_item.get("flags", 0),
                )
            if net_item is not None and (receiving == self.slot or net_item.player == self.slot):
                item_name = _lookup_item_name(self, net_item.item, receiving)
                loc_name = self.location_names.lookup_in_slot(net_item.location, net_item.player)
                tag = item_notification_tag(net_item.flags)
                if receiving == self.slot:
                    finder = _lookup_player_name(self, net_item.player)
                    queue_game_notification(self, tag, f"Hint: {item_name} @ {loc_name} ({finder})")
                else:
                    receiver = _lookup_player_name(self, receiving)
                    queue_game_notification(self, tag, f"Hint: {receiver}'s {item_name} @ {loc_name}")

    def run_gui(self):
        from kvui import GameManager

        class UTManager(GameManager):
            logging_pairs = [
                ("Client", "Archipelago")
            ]
            base_title = "Archipelago Undertale Beta Client"

        self.ui = UTManager(self)
        self.ui_task = asyncio.create_task(self.ui.async_run(), name="UI")

    def on_deathlink(self, data: typing.Dict[str, typing.Any]):
        self.got_deathlink = True
        self.deathlinks_received += 1
        source = str(data.get("source") or "Someone").strip()
        cause = str(data.get("cause") or "").strip()
        msg = f"DeathLink: {cause}" if cause else f"DeathLink from {source}"
        queue_game_notification(self, "trap", msg)
        super().on_deathlink(data)


def death_is_shared(ctx: UndertaleContext) -> bool:
    """Count one own death against DeathLink Amnesty. True when this one goes out to the others."""
    ctx.unsent_deaths += 1
    left = ctx.death_link_amnesty - ctx.unsent_deaths
    if left > 0:
        logger.info(f"DeathLink Amnesty: {left} more death{'s' if left != 1 else ''} until one is sent.")
        return False
    ctx.unsent_deaths = 0
    return True


BOSS_DEATH_MESSAGES: Dict[int, str] = {
    20: "{player} was defeated by Napstablook.",
    22: "{player} somehow died to Toriel.",
    23: "{player} moved in front of Doggo.",
    24: "{player} was defeated by Lesser Dog.",
    25: "{player} was defeated by Dogamy and Dogaressa.",
    26: "{player} was tackled by Greater Dog.",
    27: "{player} was captured by the Great Papyrus.",
    45: "{player} was defeated by Mad Dummy.",
    47: "{player} was skewered by Undyne.",
    48: "{player} was defeated by Mettaton.",
    49: "{player} was defeated by RG 01 and RG 02.",
    56: "{player} got tangled in Muffet's web.",
    57: "{player} was defeated by Mettaton.",
    58: "{player} was skewered by Undyne.",
    76: "{player} was defeated by RG 01 and RG 02.",
    80: "{player} was defeated by Mettaton.",
    81: "{player} couldn't handle Mettaton EX's ratings.",
    82: "{player} was defeated by Lemon Bread.",
    83: "{player} was defeated by Reaper Bird.",
    84: "{player} was defeated by Snowdrake's Mother.",
    85: "{player} was defeated by Memoryhead.",
    86: "{player} was defeated by Endogeny.",
    87: "{player} was defeated by the Lost Souls.",
    88: "{player} was defeated by the Lost Souls.",
    89: "{player} was defeated by the Lost Souls.",
    90: "{player} was defeated by the Lost Souls.",
    92: "{player} was struck down by Undyne the Undying.",
    94: "{player} somehow died to Mettaton NEO.",
    95: "{player} had a bad time against Sans.",
    100: "{player} was struck down by ASGORE.",
    101: "{player} was struck down by ASGORE.",
    135: "{player} was defeated by Glyde.",
    140: "{player} was defeated by So Sorry.",
    255: "{player} was defeated by Asriel Dreemurr.",
    256: "{player} was defeated by Asriel Dreemurr.",
}


def _join_enemy_names(names: List[str]) -> str:
    unique: List[str] = []
    for raw in names:
        cleaned = raw.strip()
        if not cleaned or cleaned.lower() == "error":
            continue
        if cleaned not in unique:
            unique.append(cleaned)
    if not unique:
        return ""
    if len(unique) == 1:
        return unique[0]
    if len(unique) == 2:
        return f"{unique[0]} and {unique[1]}"
    return ", ".join(unique[:-1]) + f", and {unique[-1]}"


def format_death_cause(player_name: str, raw_payload: str = "") -> str:
    """Format a DeathLink cause message from the contents of dontbemad.mad."""
    player = (player_name or "Player").strip() or "Player"
    lines = [line.strip() for line in raw_payload.splitlines()]
    if not lines or not any(lines):
        return f"{player} lost their determination."

    try:
        in_battle = int(float(lines[0])) != 0
    except ValueError:
        return f"{player} lost their determination."

    battlegroup: Optional[int] = None
    if len(lines) >= 2 and lines[1]:
        try:
            battlegroup = int(float(lines[1]))
        except ValueError:
            battlegroup = None

    room_name = lines[2].lower() if len(lines) >= 3 else ""
    monster_names = lines[3:] if len(lines) >= 4 else []

    if in_battle:
        if battlegroup is not None and battlegroup in BOSS_DEATH_MESSAGES:
            return BOSS_DEATH_MESSAGES[battlegroup].format(player=player)
        enemies = _join_enemy_names(monster_names)
        if enemies:
            return f"{player} was defeated by {enemies}."
        return f"{player} fell in battle."

    if "undyne" in room_name or "spear" in room_name:
        return f"{player} was impaled by Undyne's spears."
    if "laser" in room_name:
        return f"{player} walked into a laser."
    if "fire" in room_name or "hotland" in room_name or "core" in room_name:
        return f"{player} perished in Hotland."
    if "ruins" in room_name:
        return f"{player} perished in the Ruins."
    return f"{player} died in the Underground."


def _resolve_progressive_weapon(index: int, route: Optional[str]) -> int:
    table = (77013, 77014, 77025, 77045, 77047, 77049)
    if index < len(table):
        return table[index]
    if index == 6:
        return 77052 if str(route) in ("genocide", "all_routes") else 77051
    return 77003


def _resolve_progressive_armor(index: int, route: Optional[str], tem_armor: bool) -> int:
    route_str = str(route)
    if index == 0:
        return 77012
    if index == 1:
        return 77015
    if index == 2:
        return 77024
    if index == 3:
        return 77044
    if index == 4:
        return 77048 if route_str == "genocide" else 77046
    if index == 5:
        return 77053 if route_str == "genocide" else 77048
    if index == 6 and (route_str != "genocide" or tem_armor):
        if route_str == "all_routes":
            return 77053
        if route_str == "genocide":
            return 77064
        return 77050
    if index == 7 and tem_armor and route_str != "genocide":
        return 77064
    return 77004


def item_notification_tag(flags: int) -> str:
    """Map Archipelago NetworkItem flags to an in-game HUD notification color tag."""
    if flags & 0b001:
        return "prog"
    if flags & 0b100:
        return "trap"
    if flags & 0b010:
        return "useful"
    return "normal"


def format_toast_line(tag: str, message: str, max_len: int = 56) -> str:
    """Format a single sanitized notification line for ap_notify.msg."""
    clean_tag = tag if tag in _VALID_NOTIFY_TAGS else "normal"
    cleaned = re.sub(r"\s+", " ", (message or "").replace("|", "/")).strip()
    if not cleaned:
        return ""
    if max_len > 3 and len(cleaned) > max_len:
        cleaned = cleaned[:max_len - 3].rstrip() + "..."
    # Escape '#' because GameMaker Studio 1.4 draw_text treats '#' as a newline.
    cleaned = cleaned.replace("#", r"\#")
    return f"{clean_tag}|{cleaned}\n"


def queue_game_notification(ctx: UndertaleContext, tag: str, message: str) -> bool:
    """Append an in-game HUD toast to ap_notify.msg when notifications are enabled."""
    if not getattr(ctx, "notifications_enabled", True):
        return False
    folder = getattr(ctx, "save_game_folder", "")
    if not folder:
        return False
    line = format_toast_line(tag, message)
    if not line:
        return False
    try:
        safe_append_lines(os.path.join(folder, NOTIFY_FILE_NAME), [line])
        return True
    except OSError as error:
        logger.debug(f"Could not write notification to {NOTIFY_FILE_NAME}: {error}")
        return False


def _lookup_item_name(ctx: UndertaleContext, item_id: int, slot: Optional[int]) -> str:
    item_names = getattr(ctx, "item_names", None)
    if item_names is not None:
        try:
            if slot is not None and hasattr(item_names, "lookup_in_slot"):
                return str(item_names.lookup_in_slot(item_id, slot))
            if hasattr(item_names, "lookup_in_game"):
                return str(item_names.lookup_in_game(item_id))
        except Exception:
            pass
    return f"Item {item_id}"


def _lookup_player_name(ctx: UndertaleContext, slot: Optional[int]) -> str:
    player_names = getattr(ctx, "player_names", None)
    if isinstance(player_names, dict) and slot in player_names:
        name = str(player_names[slot]).strip()
        if name:
            return name
    return f"Player {slot}" if slot is not None else "Player"


# A shop row is 22 characters wide, and the game appends ": " and the price.
SHOP_LABEL_LENGTH = 18
SHOP_OWNER_MIN_LENGTH = 6


def format_shop_label(ctx: UndertaleContext, item_id: int, owner: int) -> str:
    """Name a shop slot's item, followed by its owner when it belongs to another player."""
    label = _lookup_item_name(ctx, item_id, owner)
    if owner != ctx.slot:
        room = SHOP_LABEL_LENGTH - len(" ()")
        player = _lookup_player_name(ctx, owner)[:max(SHOP_OWNER_MIN_LENGTH, room - len(label))].strip()
        label = f"{label[:room - len(player)].strip()} ({player})"
    # draw_text treats a bare # as a line break.
    return label[:SHOP_LABEL_LENGTH].strip().replace("#", r"\#")


TRACKER_AREAS = {
    "hub": "Hub", "ruins": "Ruins", "snowdin": "Snowdin", "waterfall": "Waterfall",
    "hotland": "Hotland", "core": "CORE", "new_home": "New Home", "global": "Other",
}
CHECK_AREAS = {
    data.id: classify_room_area(data.er_region, name)
    for name, data in advancement_table.items() if not name.startswith("Approach Door ")
}
for name, data in advancement_table.items():
    if name.startswith("Approach Door "):
        source, destination = name.removeprefix("Approach Door ").split(" <-> ")
        area = classify_room_area(source)
        CHECK_AREAS[data.id] = area if area != "global" else classify_room_area(destination)


def write_game_tracker(ctx: UndertaleContext) -> None:
    remaining = Counter(CHECK_AREAS.get(code, "global") for code in ctx.server_locations - ctx.checked_locations)
    area_keys = ("Ruins Key", "Snowdin Key", "Waterfall Key", "Hotland Key", "Left Home Key", "Right Home Key")
    received_ids = {item.item for item in ctx.items_received}
    if ctx.pieces_needed and sum(item.item == item_table["Key Piece"].code for item in ctx.items_received) >= ctx.pieces_needed:
        received_ids.update(item_table[name].code for name in ("Left Home Key", "Right Home Key"))
    open_checks: List[Tuple[int, int]] = []
    if ctx.logic_locations is None:
        lines = ["Checks remaining"]
        lines.extend(f"{label}: {remaining[area]}" for area, label in TRACKER_AREAS.items())
    else:
        areas = list(TRACKER_AREAS)
        open_checks = sorted(
            (areas.index(CHECK_AREAS.get(code, "global")), code)
            for code in ctx.logic_locations & (ctx.server_locations - ctx.checked_locations)
        )
        open_counts = Counter(areas[index] for index, _ in open_checks)
        lines = [f"Checks open now: {len(open_checks)}", "Open now / remaining by area"]
        lines.extend(f"{label}: {open_counts[area]} / {remaining[area]}" for area, label in TRACKER_AREAS.items())
    lines.append("Area keys received")
    lines.extend([name for name in area_keys if item_table[name].code in received_ids] or ["None"])
    lines.append(f"Door locks opened: {len(ctx.initial_locked_doors) - len(ctx.locked_doors)} / {len(ctx.initial_locked_doors)}")
    remaining_doors = set(ctx.locked_doors)
    lines.extend(door.replace("room_", "") for door in ctx.initial_locked_doors if door not in remaining_doors)
    lines.append("Unfound hints")
    hints = []
    for hint in ctx.stored_data.get(f"_read_hints_{ctx.team}_{ctx.slot}") or ():
        if isinstance(hint, dict):
            values = [hint.get(key) for key in (
                "receiving_player", "finding_player", "location", "item", "found", "entrance")]
        elif isinstance(hint, (list, tuple)) and len(hint) >= 5:
            values = [*hint[:5], hint[5] if len(hint) > 5 else ""]
        else:
            continue
        receiver, finder, location, item, found, entrance = values
        if found or not all(type(value) is int for value in (receiver, finder, location, item)):
            continue
        location_name = ctx.location_names.lookup_in_slot(location, finder)
        way = f" via {entrance}" if entrance and isinstance(entrance, str) else ""
        hints.append(
            f"{_lookup_item_name(ctx, item, receiver)} @ {location_name}{way} ({_lookup_player_name(ctx, finder)})")
    lines.extend(sorted(hints) or ["None"])
    if ctx.logic_locations is not None:
        lines.append("Checks open now")
        labels = list(TRACKER_AREAS.values())
        lines.extend([
            f"{labels[index]}: {ctx.location_names.lookup_in_slot(code, ctx.slot).replace('room_', '')}"
            for index, code in open_checks
        ] or ["None"])
    if ctx.entrances and not ctx.tracker_race:
        lines.append("Entrance connections")
        for origin, destination in ctx.entrances:
            lines.append(f"{origin} > {destination}".replace("room_", ""))
    clean_lines = (re.sub(r"\s+", " ", line).replace("#", " ") for line in lines)
    atomic_write_text(os.path.join(ctx.save_game_folder, TRACKER_FILE_NAME), "\n".join(clean_lines) + "\n")


async def refresh_logic(ctx: UndertaleContext) -> None:
    """Work out which checks the received items open, in a thread, and rewrite the tracker with them."""
    async with ctx.logic_lock:
        slot_data = ctx.logic_slot_data
        items = [item.item for item in ctx.items_received]
        # In a race, counting the open checks would give the hidden entrances away.
        if slot_data is None or ctx.tracker_race or len(items) == ctx.logic_item_count:
            return
        try:
            from .tracker_logic import locations_in_logic, rebuild_multiworld
            if ctx.logic_world is None:
                ctx.logic_world = await asyncio.to_thread(rebuild_multiworld, slot_data)
            found = await asyncio.to_thread(locations_in_logic, ctx.logic_world, items)
        except Exception:
            logger.warning("The in-game tracker cannot tell which checks are open for this room.", exc_info=True)
            ctx.logic_slot_data = None
            return
        if ctx.slot is None or ctx.logic_slot_data is not slot_data:  # left the room in the meantime
            return
        ctx.logic_locations = found
        ctx.logic_item_count = len(items)
        write_game_tracker(ctx)


CHAT_LINE_LENGTH = 80
CHAT_HISTORY = 200
CHAT_MESSAGE_LENGTH = 200


def add_chat_text(ctx: UndertaleContext, text: str) -> None:
    """Add a message to the in-game chat window, wrapped to its width."""
    for paragraph in text.splitlines():
        for line in textwrap.wrap(paragraph, CHAT_LINE_LENGTH):
            ctx.chat_lines.append(line)
            ctx.chat_changed = True


def write_game_chat(ctx: UndertaleContext) -> None:
    if ctx.chat_changed:
        atomic_write_text(
            os.path.join(ctx.save_game_folder, CHAT_FILE_NAME),
            "".join(line.replace("#", r"\#") + "\n" for line in ctx.chat_lines),
        )
        ctx.chat_changed = False


def is_chat_worthy(ctx: UndertaleContext, args: dict) -> bool:
    """Skip the items other players find for each other, which would bury everything else."""
    if args.get("type") not in ("ItemSend", "ItemCheat"):
        return True
    item = args.get("item")
    finder = item.get("player") if isinstance(item, dict) else getattr(item, "player", None)
    return ctx.slot in (args.get("receiving"), finder)


def read_game_messages(folder: str) -> List[str]:
    """Take the messages typed in the game. The file is moved first, so one typed meanwhile is not lost."""
    path = os.path.join(folder, SAY_FILE_NAME)
    taken = path + ".tmp"
    try:
        os.replace(path, taken)
        with open(taken, "r", encoding="utf-8", errors="replace") as f:
            messages = [line.strip()[:CHAT_MESSAGE_LENGTH] for line in f]
        os.remove(taken)
    except OSError:  # nothing typed, or the game is still writing
        return []
    return [message for message in messages if message]


def receive_trap_link(ctx: UndertaleContext, data: dict) -> None:
    source, timestamp, trap = data.get("source"), data.get("time"), data.get("trap_name")
    if not isinstance(source, str) or not source or len(source) > 160 or source == ctx.auth:
        return
    if type(timestamp) not in (int, float) or not 0 < timestamp < 1e15:
        return
    if not isinstance(trap, str) or not trap or len(trap) > 160:
        return
    now = time.monotonic()
    ctx.recent_trap_links = {key: when for key, when in ctx.recent_trap_links.items() if now - when < 60}
    event = (source, timestamp, trap)
    if event in ctx.recent_trap_links or len(ctx.recent_trap_links) >= 32:
        return
    kind = LINKED_TRAP_TYPES.get(trap.strip().lower())
    name = chaos_traps[kind] if kind in ctx.chaos_trap_types else "Ice Trap"
    atomic_write_text(os.path.join(ctx.save_game_folder, f"ap_{uuid.uuid4().hex}.traplink"),
                      f"{item_table[name].code}\n")
    ctx.recent_trap_links[event] = now
    queue_game_notification(ctx, "trap", f"Linked {name} from {source}")


def write_received_items(ctx: UndertaleContext) -> None:
    """Rebuild items.itsem and doorlock.locked deterministically from ctx.items_received."""
    os.makedirs(ctx.save_game_folder, exist_ok=True)
    counter = -1
    placed_weapon = 0
    placed_armor = 0
    key_pieces = 0
    remaining_doors = list(ctx.initial_locked_doors)
    lines: List[str] = []

    for net_item in ctx.items_received:
        if net_item.item == item_table["FIGHT"].code:
            continue
        itm_id = net_item.location
        while net_item.location < 0 and counter <= itm_id:
            itm_id -= 1
        if net_item.location < 0:
            counter -= 1

        if net_item.item == 77000:
            key_pieces += 1

        if 1000 <= net_item.item <= 2000:
            door_name = ctx.item_names.lookup_in_game(net_item.item).removeprefix("Door Unlock - ")
            if door_name in remaining_doors:
                remaining_doors.remove(door_name)
        else:
            lines.append(f"{itm_id}plr{net_item.player}.item\n")
            if net_item.item == 77701:
                resolved = _resolve_progressive_weapon(placed_weapon, ctx.route)
                placed_weapon += 1
            elif net_item.item == 77702:
                resolved = _resolve_progressive_armor(placed_armor, ctx.route, ctx.tem_armor)
                placed_armor += 1
            else:
                resolved = net_item.item
            lines.append(f"{resolved}\n")

    if ctx.pieces_needed and key_pieces >= ctx.pieces_needed > 0:
        lines.append("-99999plr0.item\n77787\n")
        lines.append("-99998plr0.item\n77789\n")

    atomic_write_text(os.path.join(ctx.save_game_folder, "items.itsem"), "".join(lines))
    if ctx.randomize_fight_button and any(item.item == item_table["FIGHT"].code for item in ctx.items_received):
        atomic_write_text(os.path.join(ctx.save_game_folder, "fight_unlocked.flag"), "")
    ctx.locked_doors = remaining_doors
    atomic_write_text(
        os.path.join(ctx.save_game_folder, "doorlock.locked"),
        "".join(f"{door}\n" for door in remaining_doors),
    )


def route_done_message(ctx: UndertaleContext, route_name: str) -> dict:
    return {
        "cmd": "Set",
        "key": f"{ctx.slot} RoutesDone {route_name}",
        "default": 0,
        "want_reply": True,
        "operations": [{"operation": "max", "value": 1}],
    }


def parse_room_status(status: dict, own_slot: Optional[int]) -> Dict[int, dict]:
    """Other players' rooms from data storage, which any client in the room can write to."""
    return {
        int(slot): entry for slot, entry in status.items()
        if str(slot).isdecimal() and int(slot) != own_slot
        and isinstance(entry, dict) and isinstance(entry.get("time", 0), (int, float))
    }


async def process_undertale_cmd(ctx: UndertaleContext, cmd: str, args: dict):
    if cmd == "Connected":
        os.makedirs(ctx.save_game_folder, exist_ok=True)
        # CommonClient keeps the room's seed in server_seed_name; seed_name is only an expected value.
        seed_name = getattr(ctx, "server_seed_name", None) or getattr(ctx, "seed_name", None)
        if ctx.save_isolation and seed_name and ctx.slot is not None:
            slot_name = ctx.player_names.get(ctx.slot, "") if isinstance(ctx.player_names, dict) else ""
            profile_id, status, backup_path = switch_save_profile(
                ctx.save_game_folder,
                str(seed_name),
                ctx.team or 0,
                ctx.slot,
                slot_name,
                adopt_untracked=bool(args.get("checked_locations")),
            )
            ctx.active_profile_id = profile_id
            if backup_path:
                logger.info(f"Backed up previous untracked save to {backup_path}.")
            if status == "adopted":
                logger.info(f"This slot already has checks, so the current save became its profile {profile_id}.")
            if status == "restored":
                logger.info(f"Restored save profile {profile_id}.")
            elif status == "created":
                logger.info(f"Started new save profile {profile_id}.")

        slot_data = args["slot_data"]
        ctx.tracker_race = bool(slot_data.get("race"))
        ctx.reset_logic(slot_data)
        ctx.randomize_fight_button = bool(slot_data.get("rando_fight_button"))
        if ctx.randomize_fight_button:
            atomic_write_text(os.path.join(ctx.save_game_folder, "fight_randomized.flag"), "")
        ctx.entrances = []
        ctx.route = slot_data["route_required"]
        ctx.pieces_needed = slot_data["key_pieces"]
        atomic_write_text(os.path.join(ctx.save_game_folder, "total_pieces"), str(ctx.pieces_needed))
        ctx.kill_pack_size = slot_data["kill_sanity_pack_size"]
        ctx.spare_pack_size = slot_data["spare_sanity_pack_size"]
        ctx.spare_max = slot_data["spare_sanity_max"]
        ctx.tem_armor = slot_data["temy_include"]
        ctx.initial_locked_doors = list(slot_data["Locked Doors"])
        ctx.locked_doors = list(ctx.initial_locked_doors)
        if ctx.locked_doors:
            atomic_write_text(
                os.path.join(ctx.save_game_folder, "doorlock.locked"),
                "".join(f"{item}\n" for item in ctx.locked_doors),
            )

        route_keys = [
            f"{ctx.slot} RoutesDone neutral",
            f"{ctx.slot} RoutesDone pacifist",
            f"{ctx.slot} RoutesDone genocide",
        ]
        await ctx.send_msgs([{"cmd": "Get", "keys": route_keys}])
        await ctx.send_msgs([{"cmd": "SetNotify", "keys": route_keys}])
        for route_name, done in ctx.completed_routes.items():
            if done:  # possibly finished while disconnected
                await ctx.send_msgs([route_done_message(ctx, route_name)])
        if any(info.game == ctx.game and slot != ctx.slot for slot, info in ctx.slot_info.items()):
            ctx.set_notify(UNDERTALE_ROOM_STATUS_KEY)
        if slot_data["only_flakes"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "genonochest.flag"), "")
        if slot_data["spare_sanity"] not in ("off", False, None, 0):
            atomic_write_text(os.path.join(ctx.save_game_folder, "spare_sanity.flag"), "")
        if slot_data["key_hunt"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "key_hunt.flag"), "")
        if slot_data["kill_sanity"] not in ("off", False, None, 0):
            atomic_write_text(os.path.join(ctx.save_game_folder, "kill_sanity.flag"), "")
        if slot_data.get("entrance_rando") and slot_data.get("Entrance Rando"):
            ctx.entrances = slot_data["Entrance Rando"]
            atomic_write_text(os.path.join(ctx.save_game_folder, "roomrando.enabled"), "")
            atomic_write_text(
                os.path.join(ctx.save_game_folder, "entrance_rando.dest"),
                "".join(f"{item[0]}\n{item[1]}\n" for item in ctx.entrances),
            )
        ctx.enable_gifting = bool(slot_data.get("gifting", False))
        ctx.deathlink_status = bool(slot_data.get("death_link", False))
        ctx.death_link_amnesty = max(1, int(slot_data.get("death_link_amnesty", 1)))
        await ctx.update_death_link(ctx.deathlink_status)
        ctx.trap_link_enabled = bool(slot_data.get("trap_link", False))
        if ctx.trap_link_enabled:
            atomic_write_text(os.path.join(ctx.save_game_folder, "trap_link.flag"), "")
        if ctx.trap_link_enabled != ("TrapLink" in ctx.tags):
            if ctx.trap_link_enabled:
                ctx.tags.add("TrapLink")
            else:
                ctx.tags.discard("TrapLink")
            await ctx.send_msgs([{"cmd": "ConnectUpdate", "tags": sorted(ctx.tags)}])
        ctx.chaos_trap_types = set(slot_data.get("chaos_trap_types", ())) if slot_data.get("chaos_traps") else set()
        if slot_data.get("Music"):
            atomic_write_text(
                os.path.join(ctx.save_game_folder, MUSIC_FILE_NAME),
                "".join(f"music/{song}.ogg\nmusic/{replacement}.ogg\n" for song, replacement in slot_data["Music"]),
            )
        atomic_write_text(
            os.path.join(ctx.save_game_folder, MODIFIERS_FILE_NAME),
            "".join(f"{slot_data.get(key, 100)}\n" for key in (
                "encounter_rate", "gold_rate", "enemy_damage", "walk_speed", "enemy_health")),
        )
        enc = slot_data.get("Monster Encounters", ())
        atomic_write_text(
            os.path.join(ctx.save_game_folder, "monster_encounters.map"),
            "".join(f"{base}\n{replacement}\n" for base, replacement in enc),
        )
        atomic_write_text(
            os.path.join(ctx.save_game_folder, "starting_options.txt"),
            f"{slot_data.get('starting_gold', 0)}\n{slot_data.get('starting_fun', 0)}\n",
        )
        if slot_data.get("faster_story"):
            atomic_write_text(os.path.join(ctx.save_game_folder, "faster_story.flag"), "")

        if not slot_data["key_hunt"]:
            ctx.pieces_needed = 0
        if slot_data["rando_love"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "loverando.lv"), "")
        if slot_data["only_flakes"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "only_tem"), "")
        atomic_write_text(os.path.join(ctx.save_game_folder, "allow_gifting"), str(ctx.enable_gifting))
        atomic_write_text(
            os.path.join(ctx.save_game_folder, "hub_shop_cost"),
            str(slot_data["hub_shop_cost"]),
        )
        all_locs = ctx.server_locations
        counter = 1
        while counter in all_locs:
            counter += 1
        counter -= 1
        atomic_write_text(os.path.join(ctx.save_game_folder, "hub_shop_count"), str(counter))
        if slot_data["rando_stats"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "statrando.lv"), "")
        if not slot_data["bonus_locations"]:
            atomic_write_text(os.path.join(ctx.save_game_folder, "no_chest"), "")
        atomic_write_text(os.path.join(ctx.save_game_folder, f"{ctx.route}.route"), "")
        atomic_write_text(os.path.join(ctx.save_game_folder, "kill_size.pack"), f"{ctx.kill_pack_size}\n")
        atomic_write_text(os.path.join(ctx.save_game_folder, "spare_size.pack"), f"{ctx.spare_pack_size}\n")
        atomic_write_text(os.path.join(ctx.save_game_folder, "spare_max.pack"), f"{ctx.spare_max}\n")
        safe_append_lines(
            os.path.join(ctx.save_game_folder, "check.spot"),
            [f"{ss - 12000}\n" for ss in sorted(set(args["checked_locations"]))],
        )
        gift_recipients = [
            name for slot, name in ctx.player_names.items()
            if slot != 0 and slot != ctx.slot and name != "Archipelago"
        ]
        atomic_write_text(
            os.path.join(ctx.save_game_folder, "team_players"),
            f"{len(gift_recipients)}\n" + "".join(f"{name}\n" for name in gift_recipients),
        )
        atomic_write_text(
            os.path.join(ctx.save_game_folder, "kills.amount"),
            f"{slot_data.get('ruins_kill_count', 20)}\n"
            f"{slot_data.get('snowdin_kill_count', 16)}\n"
            f"{slot_data.get('waterfall_kill_count', 18)}\n"
            f"{slot_data.get('hotland_kill_count', 40)}\n",
        )
        spell_data = slot_data.get("Procedural_Spells", [])
        spell_lines: List[str] = []
        for temp_i, spl in enumerate(spell_data, start=1):
            spell_lines.append(f"Proc Spell {temp_i}\n")
            for idx in range(28):
                val = round(spl[idx]) if idx == 3 else spl[idx]
                spell_lines.append(f"{val}\n")
        atomic_write_text(os.path.join(ctx.save_game_folder, "proc_spell_data.spell"), "".join(spell_lines))
        ctx.giftbox_key = f"Giftbox;{ctx.team};{ctx.slot}"
        ctx.motherbox_key = f"Giftboxes;{ctx.team}"
        await initialize_giftboxes(ctx, ctx.giftbox_key, ctx.motherbox_key, ctx.enable_gifting)
        ctx.initialize_gifting = True
        atomic_write_text(os.path.join(ctx.save_game_folder, "connected"), "")
    elif cmd == "LocationInfo":
        for loc in args["locations"]:
            net_item = NetworkItem(*loc)
            filename = f"{net_item.location - 12000}.hint"
            label = format_shop_label(ctx, net_item.item, net_item.player)
            atomic_write_text(os.path.join(ctx.save_game_folder, filename), label)
    elif cmd == "Retrieved":
        for route_name in ("neutral", "genocide", "pacifist"):
            key = f"{ctx.slot} RoutesDone {route_name}"
            if key in args["keys"] and args["keys"][key] is not None:
                ctx.completed_routes[route_name] = args["keys"][key]
        status = args["keys"].get(UNDERTALE_ROOM_STATUS_KEY)
        if isinstance(status, dict):
            ctx.other_undertale_status = parse_room_status(status, ctx.slot)
    elif cmd == "SetReply":
        if args.get("value") is not None:
            for route_name in ("pacifist", "genocide", "neutral"):
                if f"{ctx.slot} RoutesDone {route_name}" == args["key"]:
                    ctx.completed_routes[route_name] = args["value"]
                    break
        if args.get("key") == UNDERTALE_ROOM_STATUS_KEY and isinstance(args.get("value"), dict):
            ctx.other_undertale_status = parse_room_status(args["value"], ctx.slot)
    elif cmd == "ReceivedItems":
        # CommonClient already updates ctx.items_received (and requests Sync on desync)
        # before calling on_package, so rebuild items.itsem and doorlock.locked from it.
        write_received_items(ctx)
        total_items = len(ctx.items_received)
        if ctx.notified_item_count is None or total_items < ctx.notified_item_count:
            # First sync after connect (or a resync shrink): establish baseline without flooding.
            ctx.notified_item_count = total_items
        elif total_items > ctx.notified_item_count:
            start_index = ctx.notified_item_count
            ctx.notified_item_count = total_items
            trap_messages = []
            for net_item in ctx.items_received[start_index:total_items]:
                item_name = _lookup_item_name(ctx, net_item.item, ctx.slot)
                tag = item_notification_tag(getattr(net_item, "flags", 0))
                if net_item.player == ctx.slot:
                    msg = f"Found {item_name}"
                elif net_item.player == 0:
                    msg = f"Received {item_name}"
                else:
                    sender = _lookup_player_name(ctx, net_item.player)
                    msg = f"Got {item_name} from {sender}"
                queue_game_notification(ctx, tag, msg)
                if ctx.trap_link_enabled and ctx.auth and net_item.item in TRAP_ITEMS:
                    trap_messages.append({
                        "cmd": "Bounce", "tags": ["TrapLink"], "data": {
                            "time": time.time(), "source": ctx.auth, "trap_name": TRAP_ITEMS[net_item.item],
                        },
                    })
            if trap_messages:
                await ctx.send_msgs(trap_messages)
        ctx.watcher_event.set()
    elif cmd == "PrintJSON":
        if args.get("type") == "ItemSend" and ctx.slot is not None:
            raw_item = args.get("item")
            receiving = args.get("receiving")
            net_item = None
            if isinstance(raw_item, NetworkItem):
                net_item = raw_item
            elif isinstance(raw_item, (list, tuple)) and len(raw_item) >= 4:
                net_item = NetworkItem(*raw_item[:4])
            elif isinstance(raw_item, dict) and "item" in raw_item and "player" in raw_item:
                net_item = NetworkItem(
                    raw_item["item"],
                    raw_item.get("location", 0),
                    raw_item["player"],
                    raw_item.get("flags", 0),
                )
            if (
                net_item is not None
                and net_item.player == ctx.slot
                and receiving is not None
                and receiving != ctx.slot
            ):
                item_name = _lookup_item_name(ctx, net_item.item, receiving)
                receiver = _lookup_player_name(ctx, receiving)
                queue_game_notification(ctx, "send", f"Sent {item_name} to {receiver}")
    elif cmd == "RoomUpdate":
        if "checked_locations" in args:
            safe_append_lines(
                os.path.join(ctx.save_game_folder, "check.spot"),
                [f"{ss - 12000}\n" for ss in sorted(set(args["checked_locations"]))],
            )
    elif cmd == "Bounced":
        data = args.get("data", {})
        if ctx.trap_link_enabled and "TrapLink" in args.get("tags", ()) and isinstance(data, dict):
            receive_trap_link(ctx, data)
        if isinstance(data, dict) and "x" in data and "room" in data:
            player = data.get("player")
            # The slot becomes part of a file name, so only accept a number.
            if type(player) is int and player != ctx.slot and "Online" in ctx.tags:
                filename = f"frisk{player}.playerspot"
                content = (
                    f"{data['x']}{data['y']}{data['room']}"
                    f"{data['spr']}{data['frm']}"
                )
                atomic_write_text(os.path.join(ctx.save_game_folder, filename), content)

    hint_key = f"_read_hints_{ctx.team}_{ctx.slot}"
    if ctx.slot is not None and (
        cmd in ("Connected", "ReceivedItems", "RoomUpdate")
        or (cmd == "Retrieved" and hint_key in args.get("keys", {}))
        or (cmd == "SetReply" and args.get("key") == hint_key)
    ):
        write_game_tracker(ctx)


async def multi_watcher(ctx: UndertaleContext):
    while not ctx.exit_event.is_set():
        if (
            ctx.slot is not None
            and ctx.server
            and not ctx.server.socket.closed
            and "Online" in ctx.tags
            and any(info.game == ctx.game and slot != ctx.slot for slot, info in ctx.slot_info.items())
        ):
            spots_path = os.path.join(ctx.save_game_folder, "spots.mine")
            if os.path.isfile(spots_path):
                try:
                    with open(spots_path, "r", encoding="utf-8") as mine:
                        this_x = mine.readline()
                        this_y = mine.readline()
                        this_room = mine.readline()
                        this_sprite = mine.readline()
                        this_frame = mine.readline()
                except (OSError, UnicodeDecodeError):
                    await asyncio.sleep(0.1)
                    continue

                if this_room:
                    now = time.time()
                    if this_room != ctx.last_room or now - ctx.last_status_write >= UNDERTALE_STATUS_INTERVAL:
                        ctx.last_room = this_room
                        ctx.last_status_write = now
                        await ctx.send_msgs([{
                            "cmd": "Set",
                            "key": UNDERTALE_ROOM_STATUS_KEY,
                            "default": {},
                            "want_reply": False,
                            "operations": [{
                                "operation": "update",
                                "value": {str(ctx.slot): {"room": this_room, "time": now}},
                            }],
                        }])

                    for slot, entry in ctx.other_undertale_status.items():
                        if (
                            entry.get("room") != this_room
                            or now - entry.get("time", now) > UNDERTALE_ONLINE_TIMEOUT
                        ):
                            playerspot = os.path.join(ctx.save_game_folder, f"frisk{slot}.playerspot")
                            if os.path.exists(playerspot):
                                try:
                                    os.remove(playerspot)
                                except OSError:
                                    pass

                    current_position = (this_x, this_y, this_room, this_sprite, this_frame)
                    if current_position != ctx.last_sent_position:
                        online_slots_in_room = [
                            slot for slot, entry in ctx.other_undertale_status.items()
                            if entry.get("room") == this_room
                            and now - entry.get("time", now) <= UNDERTALE_ONLINE_TIMEOUT
                        ]
                        if not ctx.other_undertale_status or online_slots_in_room:
                            bounce: Dict[str, typing.Any] = {
                                "cmd": "Bounce",
                                "data": {
                                    "player": ctx.slot,
                                    "x": this_x,
                                    "y": this_y,
                                    "room": this_room,
                                    "spr": this_sprite,
                                    "frm": this_frame,
                                },
                            }
                            if online_slots_in_room:
                                bounce["slots"] = online_slots_in_room
                            else:
                                bounce["games"] = [ctx.game]
                            await ctx.send_msgs([bounce])
                            ctx.last_sent_position = current_position

        await asyncio.sleep(0.1)


async def game_watcher(ctx: UndertaleContext):
    route_labels = (
        ("neutral", "Neutral"),
        ("pacifist", "Pacifist"),
        ("genocide", "Genocide"),
    )
    while not ctx.exit_event.is_set():
        await ctx.update_death_link(ctx.deathlink_status)
        path = ctx.save_game_folder
        connected = ctx.slot is not None and ctx.server and not ctx.server.socket.closed

        if ctx.syncing and connected:
            await ctx.check_locations(ctx.locations_checked)
            await ctx.send_msgs([{"cmd": "Sync"}])
            ctx.syncing = False

        if connected and path and os.path.isdir(path):
            for message in read_game_messages(path):
                InGameCommandProcessor(ctx)(message)
            write_game_chat(ctx)

        if ctx.got_deathlink:
            ctx.got_deathlink = False
            if path:
                os.makedirs(path, exist_ok=True)
                atomic_write_text(os.path.join(path, "welcometothedead.youdied"), "")

        if not connected or not path or not os.path.isdir(path):
            await asyncio.sleep(0.1)
            continue

        found_locations = read_game_checks(path, ctx.server_locations)
        victory = False
        if getattr(ctx, "gifting", False) and ctx.initialize_gifting:
            await pop_gift(ctx)

        try:
            entries = list(os.scandir(path))
        except OSError:
            await asyncio.sleep(0.1)
            continue

        for entry in entries:
            if not entry.is_file():
                continue
            file = entry.name
            full_path = entry.path

            if "dontbemad.mad" in file:
                death_payload = ""
                try:
                    with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                        death_payload = f.read()
                    os.remove(full_path)
                except OSError:
                    continue
                ctx.total_deaths += 1
                if "DeathLink" in ctx.tags and death_is_shared(ctx):
                    player_name = (
                        ctx.player_names.get(ctx.slot, "Player")
                        if isinstance(ctx.player_names, dict) and ctx.slot is not None
                        else "Player"
                    )
                    ctx.deathlinks_sent += 1
                    await ctx.send_death(format_death_cause(player_name, death_payload))
            if "remove.gift" in file:
                if getattr(ctx, "gifting", False) and ctx.initialize_gifting:
                    try:
                        with open(full_path, "r", encoding="utf-8") as f:
                            lines = f.readlines()
                        # Remove it first: a failed gift must not send the others again every tick.
                        os.remove(full_path)
                        for lin in lines:
                            await pick_gift_recipient(ctx, lin.rstrip("\n").rstrip(" "))
                    except Exception as error:
                        logger.warning(f"Error processing {file}: {error}")
            if file == "scout":
                scout_locations: List[int] = []
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        lines = f.readlines()
                    for lin in lines:
                        text = lin.strip()
                        if not text:
                            continue
                        loc_id = int(text) + 12000
                        if loc_id in ctx.server_locations:
                            scout_locations.append(loc_id)
                except Exception as error:
                    logger.warning(f"Error reading scout file: {error}")
                finally:
                    if scout_locations:
                        await ctx.send_msgs([{"cmd": "LocationScouts", "locations": scout_locations,
                                              "create_as_hint": 2}])
                    try:
                        os.remove(full_path)
                    except OSError:
                        pass
            if "victory" in file and str(ctx.route) in file:
                victory = True
            if ".playerspot" in file and "Online" not in ctx.tags:
                try:
                    os.remove(full_path)
                except OSError:
                    pass
            if "victory" in file and str(ctx.route) == "all_routes":
                for route_key, route_label in route_labels:
                    if route_key in file and ctx.completed_routes[route_key] != 1:
                        remaining = [
                            label for other_key, label in route_labels
                            if other_key != route_key and not ctx.completed_routes[other_key]
                        ]
                        if not remaining:
                            logger.info(f"Goal: Completed {route_label} route! Nothing is left.")
                        elif len(remaining) == 1:
                            logger.info(f"Goal: Completed {route_label} route! Only {remaining[0]} is left.")
                        else:
                            logger.info(f"Goal: Completed {route_label} route! {' and '.join(remaining)} are left.")
                        ctx.completed_routes[route_key] = 1
                        await ctx.send_msgs([route_done_message(ctx, route_key)])
                        break

        if found_locations:
            ctx.locations_checked |= found_locations
            await ctx.check_locations(found_locations)

        if str(ctx.route) == "all_routes":
            found_routes = (
                ctx.completed_routes["neutral"]
                + ctx.completed_routes["pacifist"]
                + ctx.completed_routes["genocide"]
            )
            if found_routes >= 3:
                victory = True

        if (not ctx.finished_game) and victory:
            await ctx.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])
            ctx.finished_game = True
            summary = format_run_summary(ctx)
            logger.info(f"Goal complete! {summary}")
            add_chat_text(ctx, f"Goal complete! {summary}")
            queue_game_notification(
                ctx,
                "prog",
                f"Goal! {len(ctx.checked_locations)}/{len(ctx.server_locations)} checks",
            )
        await asyncio.sleep(0.1)


UNDERTALE_RELEASES_API = "https://api.github.com/repos/Decryptu/undertale-decrypted/releases/latest"


def _parse_semver(raw: str) -> Optional[Tuple[int, int, int]]:
    if not raw:
        return None
    core = raw.strip().lstrip("vV").split("-", 1)[0].split("+", 1)[0]
    parts = core.split(".")
    if len(parts) < 2:
        return None
    try:
        major = int(parts[0])
        minor = int(parts[1])
        patch = int(parts[2]) if len(parts) >= 3 else 0
    except ValueError:
        return None
    return (major, minor, patch)


def _is_newer_version(candidate: str, current: str) -> bool:
    cand = _parse_semver(candidate)
    curr = _parse_semver(current)
    return bool(cand and curr and cand > curr)


def format_run_summary(ctx: UndertaleContext) -> str:
    elapsed = max(0, int(time.monotonic() - getattr(ctx, "run_started_at", time.monotonic())))
    hours, rem = divmod(elapsed, 3600)
    minutes, seconds = divmod(rem, 60)
    time_str = f"{hours}h {minutes:02d}m" if hours else f"{minutes}m {seconds:02d}s"
    checked = len(getattr(ctx, "checked_locations", ()))
    total = len(getattr(ctx, "server_locations", ()))
    items = len(getattr(ctx, "items_received", ()))
    traps = sum(1 for it in getattr(ctx, "items_received", ()) if it.item in TRAP_ITEMS)
    route = getattr(ctx, "route", None) or "unknown"
    parts = [
        f"Route: {route}",
        f"Checks: {checked}/{total}",
        f"Items: {items} (Traps: {traps})",
        f"Time: {time_str}",
        f"Deaths: {ctx.total_deaths} (DL {ctx.deathlinks_sent} sent / {ctx.deathlinks_received} recv)",
    ]
    if str(route) == "all_routes" and isinstance(ctx.completed_routes, dict):
        done_routes = [k for k, v in ctx.completed_routes.items() if v]
        parts.append(f"Routes done: {', '.join(done_routes) if done_routes else 'none'}")
    return " | ".join(parts)


def export_support_bundle(ctx: UndertaleContext) -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    out_dir = os.path.join(Utils.user_path("logs"), "support_bundles")
    os.makedirs(out_dir, exist_ok=True)
    zip_path = os.path.join(out_dir, f"undertale-support-{stamp}.zip")

    info = {}
    try:
        info = patch_info()
    except Exception:
        pass

    profiles = []
    if ctx.save_game_folder:
        try:
            profiles = list_save_profiles(ctx.save_game_folder)
        except Exception:
            pass

    diag = {
        "exported_utc": datetime.now(timezone.utc).isoformat(),
        "version": info.get("version", "unknown"),
        "platform": platform.platform(),
        "python": sys.version,
        "latest_release_version": ctx.latest_release_version,
        "server_address": str(ctx.server_address or "").split("@")[-1],
        "slot": ctx.slot,
        "team": ctx.team,
        "seed": getattr(ctx, "seed_name", None),
        "route": ctx.route,
        "tags": sorted(str(t) for t in getattr(ctx, "tags", ())),
        "save_game_folder": ctx.save_game_folder,
        "save_folder_detected": ctx.save_folder_detected,
        "save_isolation": ctx.save_isolation,
        "active_profile_id": ctx.active_profile_id,
        "profiles": profiles,
        "notifications_enabled": ctx.notifications_enabled,
        "deathlink_status": ctx.deathlink_status,
        "trap_link_enabled": ctx.trap_link_enabled,
        "gifting": ctx.gifting,
        "checked_count": len(ctx.checked_locations),
        "total_locations": len(ctx.server_locations),
        "items_received_count": len(ctx.items_received),
        "completed_routes": ctx.completed_routes,
        "finished_game": ctx.finished_game,
        "run_summary": format_run_summary(ctx),
    }

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("diagnostics.json", json.dumps(diag, indent=2, default=str))
        logs_dir = Utils.user_path("logs")
        if os.path.isdir(logs_dir):
            log_files = sorted(
                (
                    os.path.join(logs_dir, name)
                    for name in os.listdir(logs_dir)
                    if name.startswith("UndertaleClient") and name.endswith(".txt")
                ),
                key=lambda p: os.path.getmtime(p),
                reverse=True,
            )
            for log_file in log_files[:2]:
                try:
                    with open(log_file, "rb") as f:
                        f.seek(0, os.SEEK_END)
                        size = f.tell()
                        f.seek(max(0, size - 512 * 1024))
                        zf.writestr(f"logs/{os.path.basename(log_file)}", f.read())
                except OSError:
                    pass
        if ctx.save_game_folder and ctx.active_profile_id:
            meta_path = os.path.join(
                ctx.save_game_folder, PROFILES_DIR_NAME, ctx.active_profile_id, PROFILE_META_FILE
            )
            if os.path.isfile(meta_path):
                try:
                    zf.write(meta_path, arcname="active_profile_meta.json")
                except OSError:
                    pass
    return zip_path


def _fetch_latest_release() -> Optional[Tuple[str, str]]:
    current = patch_info().get("version", "")
    req = urllib.request.Request(
        UNDERTALE_RELEASES_API,
        headers={
            "User-Agent": f"UndertaleDecrypted/{current or 'dev'}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("draft") or data.get("prerelease"):
        return None
    tag = str(data.get("tag_name") or "").strip().lstrip("vV")
    url = str(data.get("html_url") or "").strip()
    if _is_newer_version(tag, current):
        return (tag, url)
    return None


async def check_for_updates(ctx: UndertaleContext) -> None:
    try:
        result = await asyncio.to_thread(_fetch_latest_release)
    except Exception as error:
        logger.debug(f"Update check skipped: {error}")
        return
    if not result:
        return
    latest, url = result
    ctx.latest_release_version = latest
    current = patch_info().get("version", "?")
    msg = f"Update available: Undertale Decrypted v{latest} (you have v{current}) — {url}"
    logger.info(msg)
    add_chat_text(ctx, f"Update available: v{latest} (current v{current})")
    queue_game_notification(ctx, "useful", f"Update available: v{latest}")


async def keep_running(watcher: typing.Callable[[UndertaleContext], typing.Awaitable[None]],
                       ctx: UndertaleContext) -> None:
    """Restart a watcher after an error, such as a dropped connection or a locked file."""
    while not ctx.exit_event.is_set():
        try:
            await watcher(ctx)
        except Exception:
            logger.exception(f"{watcher.__name__} hit an error and restarts.")
            await asyncio.sleep(1)


def main(*args: str):
    Utils.init_logging("UndertaleClient", exception_logger="Client")
    parser = get_base_parser(description="Undertale Beta Client, for text interfacing.")
    parser.add_argument("--name", default=None, help="Slot name to connect as.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    launch_args = handle_url_arg(parser.parse_args(args), parser=parser)

    async def _main():
        ctx = UndertaleContext(launch_args.connect, launch_args.password)
        ctx.auth = launch_args.name
        if launch_args.connect:  # opened from a room link
            ctx.prepare_connection()
        ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
        asyncio.create_task(
            keep_running(game_watcher, ctx), name="UndertaleProgressionWatcher")

        asyncio.create_task(
            keep_running(multi_watcher, ctx), name="UndertaleMultiplayerWatcher")
        asyncio.create_task(check_for_updates(ctx), name="UndertaleUpdateCheck")

        if gui_enabled:
            ctx.run_gui()
        ctx.run_cli()

        await ctx.exit_event.wait()
        await ctx.shutdown()

    import colorama

    colorama.just_fix_windows_console()

    asyncio.run(_main())
    colorama.deinit()


if __name__ == "__main__":
    main(*sys.argv[1:])
