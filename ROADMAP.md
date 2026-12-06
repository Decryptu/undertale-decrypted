# Roadmap

Planned work. Finished work is not listed: git history and the release notes have it. Add an item when work starts, delete it when it ships.

## Goal

The most complete Undertale randomizer for Archipelago that a group can install, configure and play from first-party resources: a maintained `undertale_beta.apworld`, a reliable client and game patch, and a self-hosted player hub with a YAML generator and setup checklist.

## Baseline

Imported Undertale Beta `2.0.0-3.2-fix` unchanged (world, client, docs, `patch.bsdiff`). Verified on Archipelago 0.6.8: solo seeds for the default, Pacifist with SOUL abilities and locked Spare Sanity, Genocide with locked Kill Sanity, LOVE and stats, and All Routes with Key Piece Hunt, 40 door locks and procedural spells, then all four in one multiworld (`tools/apworld-test.ps1`). The patch applies to the Steam `data.win` (build 4279148). Not yet played in game.

## Planned

In priority order.

1. **Play the baseline.** A full Neutral run and the first areas of Pacifist and Genocide on a fresh `UNDERTALEAP` save, with a live room: items received in the Infinite Box, checks sent, hub keys, the save-point warp menu, reconnecting after a restart. Write down every bug before changing code.
2. **Own the game patch.** `patch.bsdiff` is a binary diff with no published source. Decompile the patched and vanilla `data.win` with UndertaleModTool's CLI, keep the diff as GML scripts we wrote (never vanilla code), and rebuild `patch.bsdiff` from the Steam `data.win` with one command. Every later game-side fix depends on this.
3. **Client reliability.**
   - Patch into Archipelago's user folder (`Utils.user_path`) instead of the client's working directory, which depends on how the Launcher was started.
   - Check the `data.win` hash before patching and name the problem (modded copy, wrong version) instead of producing a broken game.
   - A `/launch` command, or launching the patched game after connecting.
   - Linux and Steam Deck: `/auto_patch` looks for the native Linux game (`assets/game.unx`), but the patch needs the Windows build under Proton. Detect the Proton install and its save folder.
4. **Our own releases.** CI builds `undertale_beta.apworld`; tagged releases (`Undertale Decrypted <version>`) attach it with a checksum, and `site/world.json` points the site at it. Until then the site links no download.
5. **Follow upstream.** The `undertale-beta` branch has unreleased work after `3.2-fix` (a rule parser with `data/location_rules.json`, location rewrites). Port each upstream release file by file once it is tagged, and offer our fixes back.
6. **World tests.** Archipelago `WorldTestBase` tests for each route goal, option conflicts (Genocide with the yellow shot, door-lock caps, trap counts) and that every location is reachable with `accessibility: full`.
7. **Tracking.** A PopTracker pack with Archipelago auto-tracking, and Universal Tracker support (`interpret_slot_data` exists). Then a location list per area on the site.
8. **Up-to-date in-world docs.** `docs/en_Undertale.md` and `docs/setup_en.md` still describe 1.x. Cover the hub shop, spells, door locks, sanity packs and the Beta client.
9. **Finish the hidden options.** `entrance_rando` and `gifting` exist in `Options.py` but are commented out upstream. Evaluate them once the patch source is ours.

## Decisions

- Base on Undertale Beta (Mewlif, `jonloveslegos/Archipelago`), the actively developed successor of the core Undertale world, which Archipelago removed after 0.6.8. Port upstream code file by file with provenance headers; never merge upstream history.
- Keep the game name `Undertale Beta`, its item and location IDs, the `UNDERTALEAP` save folder and the client protocol, so seeds, the upstream patch and the upstream client stay interchangeable. Rename only if we ship a patch that is no longer compatible.
- Target Archipelago 0.6.8 or newer and the Windows Steam build of UNDERTALE. Never commit game files, decompiled game code or saves.
- Player-facing tools are self-hosted on GitHub Pages and deployed by GitHub Actions. The YAML generator reads `site/yaml-schema.json`, exported from the world's own option classes.
