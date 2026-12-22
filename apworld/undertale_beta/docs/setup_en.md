# Undertale Beta Randomizer Setup Guide

## Required Software

- **UNDERTALE** (Windows Steam build) from the [Steam store page](https://store.steampowered.com/app/391540)
- **Archipelago** (0.6.8 or newer) from the [Archipelago Releases Page](https://github.com/ArchipelagoMW/Archipelago/releases)
- **`undertale_beta.apworld`** installed in your Archipelago `custom_worlds` folder

## Please Read First

Read the [Undertale Beta Game Info Page](/games/Undertale%20Beta/info/en) before playing. It explains the Hub,
Infinite Box, Hub Shop, Spells, Door Locks, Entrance Rando, Sanity Packs, Gifting, and save-point warping.

## Install the World

1. Copy `undertale_beta.apworld` into your Archipelago `custom_worlds` directory (or double-click the `.apworld` file if
   Archipelago is registered to install worlds).
2. Open the **Archipelago Launcher** and start **Undertale Beta Client**.
   - Note: Use **Undertale Beta Client**, not the older core `Undertale Client`.

## Patch the Game (First-Time Setup)

1. In **Undertale Beta Client**, run:
   ```text
   /auto_patch
   ```
   The client automatically searches your Steam libraries for UNDERTALE (including Steam Play / Proton libraries on
   Linux). If it cannot find your install automatically, pass the folder explicitly:
   ```text
   /auto_patch C:\Program Files (x86)\Steam\steamapps\common\Undertale
   ```
   You can find this folder in Steam by right-clicking **UNDERTALE** -> `Manage -> Browse local files`.
2. The client copies the game into Archipelago's own `Undertale` folder, replaces `UNDERTALE.exe` with
   `UNDERTALEAP.exe`, applies `patch.bsdiff` to `data.win`, and verifies the patched file hash.
   - Your Steam installation is **never modified**.
   - Whenever you update `undertale_beta.apworld` to a newer patch version, run `/auto_patch` again.

### Linux and Steam Deck Users

The randomizer patches the **Windows** Steam build of UNDERTALE.
Use a clean version 1.08 install (Steam build 4279148). GOG and itch.io copies are unsupported. If a Steam copy fails the version check, verify the game files in Steam and run `/auto_patch` again.

1. In Steam, right-click **UNDERTALE** -> `Properties -> Compatibility` and enable **Force the use of a specific Steam
   Play compatibility tool** (for example, Proton Experimental). Steam will download the Windows build.
   - If the option is greyed out, enable Steam Play for all titles under `Steam -> Settings -> Compatibility`.
2. Run `/auto_patch` in **Undertale Beta Client** (pass the Steam `Undertale` folder path if needed).
3. The client automatically detects the Proton `compatdata/391540` save folder for `UNDERTALEAP`. If you use a custom
   Wine or Proton prefix, run `/savepath <path/to/UNDERTALEAP>` before connecting:
   - **Steam / Proton:** `<SteamLibrary>/steamapps/compatdata/391540/pfx/drive_c/users/steamuser/AppData/Local/UNDERTALEAP`
   - **Wine:** `~/.wine/drive_c/users/<USER>/AppData/Local/UNDERTALEAP`

## Launch and Connect to the MultiServer

On a room page, click your slot name and choose **Undertale Beta Client** to open the client already connected. Or
connect by hand:

1. Start the patched game using `/launch` in **Undertale Beta Client** (or run `UNDERTALEAP.exe` directly from the
   Archipelago `Undertale` folder).
   - Undertale Beta stores its saves in `%LOCALAPPDATA%\UNDERTALEAP`, separate from vanilla `UNDERTALE` saves.
2. In the top bar of **Undertale Beta Client**, enter the server address and port (for example,
   `archipelago.gg:38281`) and click **Connect**.
3. Enter your slot name (and room password if prompted) in the bottom input box.
4. Once the client reports that you are connected and synced, you are ready to play.

## Useful Client Commands

- `/auto_patch [Steam folder]` — Copy and patch UNDERTALE into Archipelago's `Undertale` folder.
- `/launch` — Launch the patched game.
- `/patch` — Manual fallback if `/auto_patch` cannot locate Steam.
- `/savepath [folder]` — Show or override the `UNDERTALEAP` save directory.
- `/resync` — Re-sync received items and checked locations with the server.
- `/online` — Toggle seeing other Undertale Beta players in the same room.
- `/deathlink` — Toggle DeathLink at runtime (initial state comes from the `death_link` YAML option).
- `/gift` — Toggle Archipelago Gifting during a session.
- `/notifications` — Toggle in-game HUD toast notifications when receiving items or sending checks.

## Troubleshooting

### The game opens in widescreen or freezes on the title screen

The vanilla Steam `data.win` was modified before patching. In Steam, right-click **UNDERTALE** -> `Properties ->
Installed Files -> Verify integrity of game files`, then run `/auto_patch` again.

### `/auto_patch` fails with a "Permission Denied" error

Remove any leftover subdirectories inside your Steam `Undertale` folder, verify game files in Steam, and run
`/auto_patch` again.

### The client warns that the patched game is a different version

Run `/auto_patch` to update your patched `Undertale` folder to match the installed `undertale_beta.apworld`.

### Items or checks did not appear after reconnecting

Run `/resync` in **Undertale Beta Client** and press **`V`** in-game if needed to pull queued items into your Infinite
Box.

## Where do I get a YAML file?

Configure and export your options from the [Undertale Beta Player Options Page](/games/Undertale%20Beta/player-options).
