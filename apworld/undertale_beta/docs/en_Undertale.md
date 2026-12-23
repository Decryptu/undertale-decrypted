# Undertale Beta

## Where is the options page?

The [player options page for this game](../player-options) contains all the options you need to configure and export a
YAML config file.

## What is considered a location check in Undertale Beta?

Location checks cover item pickups, shops, bosses, and event rewards across the Underground that are reachable on your
chosen route, plus optional pools controlled by your YAML:

- **Standard checks:** Overworld pickups, shop slots, boss fights, and route milestones (such as Pacifist dates and True
  Lab items).
- **Extra locations (`bonus_locations`):** Extra chests placed at dead ends across every area (enabled by default).
- **Dog Residue (`rando_dog_residue`):** When enabled, `Deploy Dog at Artifact` becomes a check and `Dog Residue` is
  shuffled into the pool.
- **Hub Shop:** If your options add more items than standard locations can hold (for example, high trap counts or
  guaranteed filler), overflow locations (`Hub Shop 1`, `Hub Shop 2`, ...) are added automatically to the shop in the Hub.
- **Door Locks (`door_locks` / `mandatory_door_locks`):** Each locked transition adds an `Approach Door` check triggered
  by walking up to the locked door from either side.
- **Spare Sanity (`spare_sanity`):** Turns random-encounter spares in Ruins, Snowdin, Waterfall, and Hotland into checks
  (Neutral, Pacifist, and All Routes).
- **Kill Sanity (`kill_sanity`), `rando_love`, and `rando_stats`:** Turn random-encounter kills, LOVE level-ups, and
  EXP stat increases (`ATK`, `DEF`, `HP`) into checks (Genocide and All Routes).

## When the player receives an item, what happens?

Received items are delivered to your **Infinite Box** inside the **Cell** menu (available from the start of the run).
Key items, SOUL abilities, spells, door unlocks, sanity packs, and stat upgrades take effect automatically; consumables
and equipment can be pulled out of the Infinite Box at any time.

## What is the victory condition?

Victory is achieved when you complete your chosen `route_required`:

- **`neutral`:** Defeat Asgore (and reach the ending).
- **`pacifist`:** Complete the True Pacifist route without killing anyone (spare Papyrus, Undyne, and Mettaton EX;
  complete the Papyrus, Undyne, and Alphys hangouts/dates; finish the True Lab; defeat Asriel). A prior Neutral run is
  not required.
- **`genocide`:** Defeat Sans in the Last Corridor.
- **`all_routes`:** Complete all three major routes (`Neutral`, `Pacifist`, and `Genocide`) on the same slot.

## What is different from the vanilla game?

### The Hub and Area Keys

The first flower room (`room_area1`) serves as the **Hub** with five doors leading to **Ruins**, **Snowdin**,
**Waterfall**, **Hotland**, and **New Home** (left to right).

- Ruins, Snowdin, Waterfall, and Hotland each require their matching Area Key (`Ruins Key`, `Snowdin Key`,
  `Waterfall Key`, `Hotland Key`). New Home is always open.
- You start with the Area Key chosen by `starting_area` (`ruins`, `snowdin`, `waterfall`, `hotland`, `all`, or `none`).
- **Key Piece Hunt (`key_hunt`):** Replaces `Left Home Key` and `Right Home Key` with a configurable number of
  `Key Piece` items needed to unlock the basement padlock in New Home.

### Shops

Each shop slot shows the item it holds and its price. If the item belongs to another player, their name follows in
brackets, for example `Hookshot (Bob)`. Long names are shortened to fit the shop window.

### Hub Shop

When the item pool requires extra locations, the **Hub Shop** in the Hub stocks overflow checks (`Hub Shop 1..N`). The
price of each check is controlled by `hub_shop_cost` (default `50G`, or `0` for free).

### Spells and TP

Enabling spell categories in `enabled_spells` (`attack`, `pacifist`, `violent`, `heal`, `gimmick`) adds equippable
spells to the item pool. Equipping a spell enables a Deltarune-style **TP**, **Grazing**, and **Defend** system in
battle: cast equipped spells from the `ACT` menu and `Defend` from the `SPARE` menu to build TP. You can also add
experimental procedurally-generated spells with `procedural_spell_amount`.

### SOUL Abilities and the Battle ITEM Button

You can shuffle core battle mechanics into the pool:

- `rando_jump`: Blue SOUL jump (`Jump`).
- `rando_shoot`: Yellow SOUL shoot (`Yellow Bullets`, forced off on Genocide-only seeds).
- `rando_strings`: Purple SOUL string switching (`Loose Strings`).
- `rando_shield`: Green SOUL shield (`Spear Shield`).
- `rando_item_button`: Battle `ITEM` button (`ITEM`).

### Door Locks

`door_locks` adds locks to up to 217 random room transitions (capped at 213 on Neutral and 201 on Genocide; Hub doors
are never locked). Specific transitions can be pinned with `mandatory_door_locks` or skipped with `excluded_door_locks`.

- Each locked door requires its matching `Door Unlock - <room A> <-> <room B>` item to open.
- Approaching a locked door from either side sends its `Approach Door` check (even after unlocking it).
- Whenever you are in a room with a locked door, press **`W`** to warp back to the Hub so you cannot be softlocked.

### Entrance Rando

`entrance_rando` shuffles room transitions as coupled two-way connections.

- Hub doors stay connected to their vanilla areas, and Door Locks are forced off while Entrance Rando is active.
- Press **`W`** in any room to warp back to the Hub at any time.
- Hints for checks behind shuffled doors name the last door to take, for example `ruins5, door to ruins6`: the door in
  that room that leads to `ruins6` in the normal game.

### Sanity Packs and Genocide Options

- **Spare Sanity (`spare_sanity`):** On `unlocked`, every random-encounter spare up to `spare_sanity_max` per area is a
  check. On `locked`, you must also receive `Ruins/Snowdin/Waterfall/Hotland Spare` packs (`spare_sanity_pack_size`
  spares per pack) to send those checks.
- **Kill Sanity (`kill_sanity`):** On `unlocked`, every random-encounter kill is a check. On `locked`, encounters are
  gated behind `Ruins/Snowdin/Waterfall/Hotland Population Pack` items (`kill_sanity_pack_size` kills per pack).
- **Custom Kill Counts:** `ruins_kill_count`, `snowdin_kill_count`, `waterfall_kill_count`, and `hotland_kill_count`
  customize the required Genocide kill count in each area (defaults match vanilla: 20 / 16 / 18 / 40).
- **LOVE, Stats, and Traps:** `rando_love` and `rando_stats` turn Genocide level-ups and stat gains into items and
  checks. Optional traps include `Ice Trap` and permanent stat-reduction traps (`love_reduction_traps`,
  `max_hp_reduction_traps`, `atk_reduction_traps`, `def_reduction_traps`).

### Pacifist Requirements

In Pacifist, you do not need to spare Toriel in the Ruins; the required spares are Papyrus, Undyne, and Mettaton EX.
Custom progression items gate the hangouts and True Lab: `Complete Skeleton` (Papyrus), `Fish` (Undyne),
`Undyne Letter` (Alphys), and `DT Extractor` (True Lab).

### Gifting

When `gifting` is enabled, you can send consumable items to other players in the multiworld from the **Cell** menu while
standing in the Hub, and receive compatible gifts (or Ice Traps) in your Infinite Box. You can also toggle gifting
mid-session with `/gift` in the client.

### Route Helper

The overworld menu (**C**) has a fourth entry, **ROUTE**: a to-do list for each area of the route you want to finish.

- **Route:** Press **Z** to follow Neutral, Pacifist or Genocide. By default it follows the route of your file. This only
  changes the list, not the route itself.
- **Areas:** Pick an area to see its bosses, hangouts, keys and remaining kills. The box below explains the selected line,
  including which item you still need to receive. Lines marked `OPTIONAL` are checks or fights the ending does not need.
- **Popup:** Turn it on to keep the list of the current area in the top-left corner while you walk. In battle it shows how
  to spare each monster, or your kill count on Genocide. It is off by default, and the setting is kept for all saves.
- A red warning appears when the chosen ending is no longer possible on this file, for example after a kill on Pacifist.

### Universal Changes

- **Riverperson:** Only travels to docks you have already visited on that save.
- **Save-Point Warp Menu:** Press **`W`** inside any save-point menu to warp to any save point you have visited.
- **Separate Save Folder:** Undertale Beta uses `%LOCALAPPDATA%\UNDERTALEAP` (not vanilla `UNDERTALE`), so your vanilla
  saves stay untouched.

## Tracking

- **Universal Tracker:** Supported without needing a local YAML (options, locked doors, Hub Shop count, and Entrance
  Rando pairings are restored automatically from slot data).
- **PopTracker:** A PopTracker pack with Archipelago auto-tracking is available alongside the world.

## Undertale Beta Client Commands

The following local commands are available in **Undertale Beta Client**:

- `/auto_patch [Steam folder]` Automatically finds UNDERTALE (or uses the given folder), copies it into the Archipelago
  `Undertale` directory, and applies the randomizer patch.
- `/launch` Starts the patched game (`UNDERTALEAP.exe`, or via Proton/Wine on Linux).
- `/patch` Applies the patch manually to an existing `Undertale` folder if `/auto_patch` cannot locate Steam.
- `/savepath [folder]` Shows or overrides the `UNDERTALEAP` save folder path (useful for custom Wine/Proton prefixes on
  Linux).
- `/resync` Re-syncs received items and checked locations with the server.
- `/online` Toggles seeing other Undertale Beta players in the same room.
- `/deathlink` Toggles DeathLink.
- `/gift` Toggles Archipelago Gifting for the current session.

## Playing with the 0.3.0 options

- **Monster randomization** shuffles selected regular encounter groups within each area. Each group keeps its size, and scripted fights and the Snowdrake encounters stay available.
- **Randomize FIGHT button** places a FIGHT unlock for regular battles in Neutral and Pacifist seeds. Scripted battles retain FIGHT. An unlock received mid-battle takes effect in the next battle.
- **Faster story scenes** shortens selected waits around Alphys, Mettaton, the tile puzzle, and the CORE laser sequence.
- **Starting gold and FUN** apply when you start a fresh game after connecting to your room. **Minimum Hub Shop Checks** adds shop checks when the item pool would otherwise need fewer.
- **Balanced procedural spells** remove duplicate effects and self-defense penalties and set a 10% minimum TP cost.
- **TrapLink** shares newly received traps with other players who opt in. Incoming linked traps trigger the existing Ice Trap effect.
- Press **F6** to open or close the tracker and **Page Up** or **Page Down** to scroll. For each area it shows how many checks you can do now with the items you have, and how many remain. Below are received keys, opened door locks, active hints, the list of checks open now and the entrance map. Race seeds hide the entrance map and the open checks.
- Press **F7** while walking around to open the chat. Type a message, a server command such as `!hint Jump`, or a client command such as `/resync`, and press **Enter**. The answers appear in the same window. **Escape** closes it. Chat from other players also shows as a notification.
