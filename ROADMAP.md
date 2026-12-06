# Roadmap

Planned work. Finished work is not listed: git history and the release notes have it. Add an item when work starts, delete it when it ships.

## Goal

The most complete Undertale randomizer for Archipelago that a group can install, configure and play from first-party resources: a maintained `undertale_beta.apworld`, a reliable client and game patch, and a self-hosted player hub with a YAML generator and setup checklist.

## Baseline

Imported Undertale Beta `2.0.0-3.2-fix` unchanged (world, client, docs, `patch.bsdiff`). Verified on Archipelago 0.6.8: solo seeds for the default, Pacifist with SOUL abilities and locked Spare Sanity, Genocide with locked Kill Sanity, LOVE and stats, and All Routes with Key Piece Hunt, 40 door locks and procedural spells, then all four in one multiworld (`tools/apworld-test.ps1`). The patch applies to the Steam `data.win` (build 4279148). `patch.bsdiff` is rebuilt from source in `patch/` by `tools/build_patch.py`: same assets and decompiled code as upstream's plus a version line, and the game boots. Released as Undertale Decrypted 0.1.0. Not yet played in game.

## Planned

In priority order.

1. **Play the baseline.** A full Neutral run and the first areas of Pacifist and Genocide on a fresh `UNDERTALEAP` save, with a live room: items received in the Infinite Box, checks sent, hub keys, the save-point warp menu, reconnecting after a restart. Write down every bug before changing code.
2. **Import and fix upstream beta work.** Cherry-pick the real fixes and features from `undertale-beta` after `3.2-fix` without waiting for upstream releases, finish what needs game-side GML in `patch/`, and skip half-baked prototypes:
   - Ready to pull into the world/client: `items.itsem` truncation fix on incremental `ReceivedItems`, `Procedural_Spells` key guard, Neutral/Genocide door-lock room exclusions (`neutral_missing_rooms`, `room_dogshrine`), `room_water_dogroom` and Castle portal additions (raising door-lock caps), and Undyne Fight rule cleanup.
   - Needs matching GML in `patch/`: configurable Genocide kill counts (`ruins/snowdin/waterfall/hotland_kill_count` via `kills.amount`) and `rando_dog_residue`.
   - Skip upstream's unwired, AND-only `Rule_Parser.py` / `data/location_rules.json` prototype unless we build a complete rule format ourselves.
3. **World tests.** Archipelago `WorldTestBase` tests for each route goal, option conflicts (Genocide with the yellow shot, door-lock caps, trap counts) and that every location is reachable with `accessibility: full`.
4. **Tracking.** A PopTracker pack with Archipelago auto-tracking, and Universal Tracker support (`interpret_slot_data` exists; reference Archipelago PR #5899 for client integration and PR #3493 for tracker layout). Then a location list per area on the site.
5. **Up-to-date in-world docs.** `docs/en_Undertale.md` and `docs/setup_en.md` still describe 1.x. Cover the hub shop, spells, door locks, sanity packs and the Beta client.
6. **Finish the hidden options.** `entrance_rando` and `gifting` are commented out in `Options.py` but already have substantial client and GML hooks in `patch/` (`global.roomrando`, `entrance_rando.dest`, `allow_gifting`, `add.gift`/`remove.gift`). Audit, fix and finish them (or drop gifting cleanly — upstream deleted its client code in WIP).

## Decisions

- Undertale Decrypted is an independent fork with its own vision, starting from Undertale Beta (Mewlif, `jonloveslegos/Archipelago`, `2.0.0-3.2-fix`), which replaced the core Undertale world removed after Archipelago 0.6.8. We do not wait on upstream releases or contribute back; we selectively import useful upstream code file by file with provenance headers and never merge raw upstream history.
- Keep the game name `Undertale Beta`, its item and location IDs, the `UNDERTALEAP` save folder and the client protocol while compatible; diverge and rename cleanly when our own patch or features require it.
- Target Archipelago 0.6.8 or newer and the Windows Steam build of UNDERTALE. Never commit game files, decompiled game code or saves.
- Player-facing tools are self-hosted on GitHub Pages and deployed by GitHub Actions. The YAML generator reads `site/yaml-schema.json`, exported from the world's own option classes.
