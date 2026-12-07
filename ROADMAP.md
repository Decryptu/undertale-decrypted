# Roadmap

Planned work. Finished work is not listed: git history and the release notes have it. Add an item when work starts, delete it when it ships.

## Goal

The most complete Undertale randomizer for Archipelago that a group can install, configure and play from first-party resources: a maintained `undertale_beta.apworld`, a reliable client and game patch, and a self-hosted player hub with a YAML generator and setup checklist.

## Baseline

Imported Undertale Beta `2.0.0-3.2-fix` unchanged (world, client, docs, `patch.bsdiff`). Verified on Archipelago 0.6.8: solo seeds for the default, Pacifist with SOUL abilities and locked Spare Sanity, Genocide with locked Kill Sanity, LOVE and stats, and All Routes with Key Piece Hunt, 40 door locks and procedural spells, then all four in one multiworld (`tools/apworld-test.ps1`). The patch applies to the Steam `data.win` (build 4279148). `patch.bsdiff` is rebuilt from source in `patch/` by `tools/build_patch.py` and the game boots. Not yet played in game.

## Planned

In priority order.

1. **Play the baseline.** A full Neutral run and the first areas of Pacifist and Genocide on a fresh `UNDERTALEAP` save, with a live room: items received in the Infinite Box, checks sent, hub keys, the save-point warp menu, reconnecting after a restart. Write down every bug before changing code.
2. **Ship `v0.1.0`.** Tag and publish the first release after baseline playtesting, and verify the GitHub Actions release pipeline and player hub download and checksum flow.
3. **DeathLink YAML option and death messages.** Promote DeathLink from a runtime `/deathlink` client toggle to an option in `Options.py`, and include enemy/boss cause-of-death messages.
4. **In-game item and check notifications.** Display a non-intrusive HUD toast in the patched game when receiving items or sending checks so players do not need to alt-tab to the client.
5. **Cutscene and pacing speed-ups.** Add QoL toggles to skip or speed up repetitive multiworld friction (Alphys phone updates, Mettaton segments, long cutscenes, puzzle and laser waits).
6. **In-game tracker and hint viewer.** Show remaining checks per area, unlocked door keys, and Entrance Rando connections in-game (e.g. from the Cell menu or hub).
7. **Finish loose ends in `Options.py`.** Decide on and wire up (or remove) unused `AllBosses`, stabilize `ProceduralSpells`, and evaluate enabling `BalanceProceduralSpells`.
8. **TrapLink and expanded progression options.** Wire Archipelago's `TrapLink` tag to existing traps, and add further battle and progression toggles (other battle buttons beyond `ITEM`, shop tweaks, starting gold, FUN-value options).
9. **Non-Steam `data.win` support.** Support GOG/itch.io builds or provide clear version-mismatch guidance alongside the Steam build hash check.
