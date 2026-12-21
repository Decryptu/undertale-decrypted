// Live tracking for the Undertale Decrypted Underground Map:
// - Read-only Archipelago room connection (WebSocket Tracker tag; never sends checks or items)
// - Archipelago Spoiler.txt log parser (single-player and multiworld)

const DEFAULT_PORT = 38281;
const RETRY_DELAYS = [2, 5, 10, 20, 30];

function isLocalHost(host) {
  return /^(localhost|127\.\d+\.\d+\.\d+|\[::1\])$/i.test(host);
}

/**
 * WebSocket URLs to try for a player-entered address, such as
 * `archipelago.gg:38281`, `/connect localhost:38281`, or `wss://host:port`.
 */
export function roomUrls(address, securePage) {
  const text = address.trim().replace(/^\/connect\s+/i, "").replace(/\/+$/, "");
  if (!text) throw new Error("Enter the room address, such as archipelago.gg:38281.");
  if (/^wss?:\/\//i.test(text)) {
    const url = new URL(text);
    if (url.username || url.password) throw new Error("Enter the room password in the Password field.");
    return [url.href];
  }
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(text)) {
    throw new Error("Enter the room address shown on the room page, such as archipelago.gg:38281.");
  }
  const url = new URL(`ws://${text}`);
  if (!url.hostname || url.username || url.password || url.pathname !== "/" || url.search || url.hash) {
    throw new Error("Enter the room address shown on the room page, such as archipelago.gg:38281.");
  }
  const port = url.port || (/:0*80$/.test(text) ? 80 : DEFAULT_PORT);
  const host = `${url.hostname}:${port}`;
  if (securePage && !isLocalHost(url.hostname)) return [`wss://${host}/`];
  return [`wss://${host}/`, `ws://${host}/`];
}

function parseVersion(text) {
  const [major = 0, minor = 0, build = 0] = String(text).split(".").map(Number);
  return { major, minor, build, class: "Version" };
}

function newestVersion(a, b) {
  for (const key of ["major", "minor", "build"]) {
    if ((a[key] ?? 0) !== (b[key] ?? 0)) return (a[key] ?? 0) > (b[key] ?? 0) ? a : b;
  }
  return a;
}

function makeUuid() {
  if (globalThis.crypto?.randomUUID) return crypto.randomUUID();
  return Array.from({ length: 32 }, () => Math.floor(Math.random() * 16).toString(16)).join("");
}

const REFUSALS = {
  InvalidSlot: "No player with that slot name is in this room. Slot names are case-sensitive.",
  InvalidGame: "That slot is not an Undertale Beta slot.",
  IncompatibleVersion: "This room runs an Archipelago version the map cannot follow.",
  InvalidPassword: "The room password is wrong.",
  InvalidItemsHandling: "The room refused the tracker connection.",
};

/**
 * Read-only Archipelago tracker connection for one Undertale Beta slot.
 * Never sends checks or items; listens to Connected, DataPackage, LocationInfo, and RoomUpdate.
 */
export class RoomTracker {
  constructor({ game = "Undertale Beta", minimumArchipelago = "0.6.8" }, { onChange, onStatus }) {
    this.game = game;
    this.minimumArchipelago = minimumArchipelago;
    this.onChange = onChange;
    this.onStatus = onStatus;
    this.socket = null;
    this.stopped = true;
    this.retryTimer = null;
    this.reset();
  }

  connect(address, slot, password, securePage) {
    this.disconnect(false);
    this.urls = roomUrls(address, securePage);
    this.slot = slot.trim();
    if (!this.slot) throw new Error("Enter your slot name.");
    this.password = password;
    this.stopped = false;
    this.attempt = 0;
    this.everConnected = false;
    this.liveUrl = "";
    this.reset();
    this.open(0);
  }

  reset() {
    this.found = new Set();
    this.locations = new Set();
    this.items = new Map();
    this.names = { items: new Map(), players: new Map() };
    this.slotGames = new Map();
    this.slotData = {};
    this.ownSlot = 0;
    this.seedName = "";
    this.serverVersion = parseVersion("0.0.0");
  }

  disconnect(report = true) {
    this.stopped = true;
    clearTimeout(this.retryTimer);
    const socket = this.socket;
    this.socket = null;
    if (socket) {
      socket.onclose = socket.onerror = socket.onmessage = socket.onopen = null;
      socket.close();
    }
    if (report) this.onStatus("closed", "Disconnected from the room.");
  }

  open(index) {
    const url = this.urls[index];
    this.onStatus("connecting", `Connecting to ${new URL(url).host}…`);
    let opened = false;
    let socket;
    try {
      socket = new WebSocket(url);
    } catch {
      this.failed(index, false);
      return;
    }
    this.socket = socket;
    socket.onopen = () => { opened = true; };
    socket.onmessage = (event) => {
      let packets;
      try {
        packets = JSON.parse(event.data);
      } catch {
        return;
      }
      if (!Array.isArray(packets)) return;
      for (const packet of packets) {
        if (this.socket !== socket) return;
        this.receive(packet);
      }
    };
    socket.onerror = () => {};
    socket.onclose = () => {
      if (this.socket !== socket) return;
      this.socket = null;
      this.failed(index, opened);
    };
  }

  failed(index, opened) {
    if (this.stopped) return;
    if (!opened && !this.everConnected && index + 1 < this.urls.length) {
      this.open(index + 1);
      return;
    }
    if (!this.everConnected) {
      this.stopped = true;
      this.onStatus(
        "error",
        opened
          ? "The room closed the connection."
          : "Could not reach the room. Check the address and port, and verify the room is running."
      );
      return;
    }
    const delay = RETRY_DELAYS[Math.min(this.attempt++, RETRY_DELAYS.length - 1)];
    this.onStatus("retrying", `Connection lost. Reconnecting in ${delay}s…`);
    this.retryTimer = setTimeout(() => {
      if (!this.stopped) this.open(Math.max(0, this.urls.indexOf(this.liveUrl)));
    }, delay * 1000);
  }

  send(packet) {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify([packet]));
    }
  }

  receive(packet) {
    switch (packet?.cmd) {
      case "RoomInfo": return this.roomInfo(packet);
      case "Connected": return this.connected(packet);
      case "ConnectionRefused": return this.refused(packet);
      case "DataPackage": return this.dataPackage(packet);
      case "LocationInfo": return this.locationInfo(packet);
      case "RoomUpdate": return this.roomUpdate(packet);
      default: return undefined;
    }
  }

  roomInfo(packet) {
    this.seedName = String(packet.seed_name ?? "");
    this.serverVersion = packet.version ?? this.serverVersion;
    if (packet.password && !this.password) {
      this.stop("This room needs a password.");
      return;
    }
    this.send({
      cmd: "Connect",
      game: this.game,
      name: this.slot,
      password: this.password || null,
      uuid: makeUuid(),
      version: newestVersion(parseVersion(this.minimumArchipelago), this.serverVersion),
      items_handling: 0,
      tags: ["Tracker"],
      slot_data: true,
    });
  }

  stop(message) {
    this.disconnect(false);
    this.onStatus("error", message);
  }

  connected(packet) {
    const own = packet.slot_info?.[packet.slot];
    if (own?.game && own.game !== this.game) {
      this.stop(`That slot plays ${own.game}, not ${this.game}.`);
      return;
    }
    this.ownSlot = packet.slot;
    this.liveUrl = this.socket.url;
    this.everConnected = true;
    this.attempt = 0;
    this.slotData = packet.slot_data && typeof packet.slot_data === "object" ? packet.slot_data : {};

    const team = packet.team;
    this.names.players = new Map(
      (packet.players ?? [])
        .filter((p) => p.team === team)
        .map((p) => [p.slot, p.alias || p.name])
    );
    const games = new Set(Object.values(packet.slot_info ?? {}).map((info) => info.game).filter(Boolean));
    this.slotGames = new Map(
      Object.entries(packet.slot_info ?? {}).map(([slot, info]) => [Number(slot), info.game])
    );
    const checked = packet.checked_locations ?? [];
    this.locations = new Set([...(packet.missing_locations ?? []), ...checked]);
    this.found = new Set(checked);
    this.items = new Map();
    this.names.items.clear();

    const playerName = this.names.players.get(this.ownSlot) ?? this.slot;
    this.onStatus("connected", `Following ${playerName} live (${this.found.size} / ${this.locations.size} checks).`);
    this.send({ cmd: "GetDataPackage", games: [...games] });
    this.changed([]);
  }

  refused(packet) {
    const reasons = (packet.errors ?? []).map((err) => REFUSALS[err] ?? `The room refused the connection (${err}).`);
    this.stop(reasons.join(" ") || "The room refused the connection.");
  }

  dataPackage(packet) {
    for (const [game, data] of Object.entries(packet.data?.games ?? {})) {
      const names = new Map(Object.entries(data.item_name_to_id ?? {}).map(([name, id]) => [id, name]));
      this.names.items.set(game, names);
    }
    this.scout([...this.found]);
  }

  scout(ids) {
    const unknown = ids.filter((id) => !this.items.has(id));
    if (unknown.length && this.names.items.size) {
      this.send({ cmd: "LocationScouts", locations: unknown, create_as_hint: 0 });
    }
  }

  locationInfo(packet) {
    for (const item of packet.locations ?? []) {
      const game = this.slotGames.get(item.player);
      const name = this.names.items.get(game)?.get(item.item) ?? `Item ${item.item}`;
      const owner = item.player === this.ownSlot ? "" : this.names.players.get(item.player) ?? `Player ${item.player}`;
      this.items.set(item.location, owner ? `${name} (${owner})` : name);
    }
    this.changed([]);
  }

  roomUpdate(packet) {
    const fresh = (packet.checked_locations ?? []).filter((id) => !this.found.has(id));
    if (!fresh.length) return;
    for (const id of fresh) this.found.add(id);
    const playerName = this.names.players.get(this.ownSlot) ?? this.slot;
    this.onStatus("connected", `Following ${playerName} live (${this.found.size} / ${this.locations.size} checks).`);
    this.scout(fresh);
    this.changed(fresh);
  }

  changed(recent) {
    this.onChange({
      seedName: this.seedName,
      slotName: this.names.players.get(this.ownSlot) ?? this.slot,
      slotData: this.slotData,
      locations: this.locations,
      found: this.found,
      items: this.items,
      recent,
    });
  }
}

/**
 * Parse an Archipelago Spoiler.txt log for Undertale Beta slots.
 * Returns { seed, players: [{ name, items: Map(locationId -> itemLabel) }] }.
 */
export function parseSpoiler(text, locationsData) {
  const gameName = locationsData.world || "Undertale Beta";
  const lines = text.replace(/\r\n?/g, "\n").split("\n");
  const seed = lines[0]?.match(/Seed:\s*(\S+)/)?.[1] ?? "";
  const players = [];
  let current = null;
  let index = 0;

  for (; index < lines.length; index++) {
    const line = lines[index];
    if (/^Locations:\s*$/.test(line)) break;
    const player = line.match(/^Player \d+: (.+)$/);
    if (player) current = { name: player[1].trim(), game: "" };
    const game = line.match(/^Game:\s+(.+)$/);
    if (game) {
      current ??= { name: "", game: "" };
      current.game = game[1].trim();
      players.push(current);
      current = null;
    }
  }
  if (index >= lines.length) {
    throw new Error("This file has no Locations section. Open the Spoiler.txt from the seed's output.");
  }

  const ours = players.filter((p) => p.game === gameName);
  if (!ours.length) throw new Error(`No ${gameName} player is in this spoiler log.`);

  const multi = players.length > 1;
  const ids = new Map();
  for (const loc of locationsData.locations) {
    ids.set(loc.name, loc.id);
  }
  for (const doorList of Object.values(locationsData.doors_by_area || {})) {
    for (const d of doorList) ids.set(d.name, d.id);
  }

  const byName = new Map(ours.map((p) => [p.name, { name: p.name, items: new Map() }]));
  for (index++; index < lines.length; index++) {
    const line = lines[index];
    if (!line.trim()) continue;
    if (/^[A-Z][A-Za-z ]*:\s*$/.test(line)) break;
    const entry = splitSpoilerEntry(line, multi, byName, ids);
    if (!entry) continue;
    if (entry.id !== undefined) byName.get(entry.player).items.set(entry.id, entry.item);
  }

  const result = [...byName.values()];
  if (!result.some((p) => p.items.size)) {
    throw new Error("None of this log's locations match the map. Is it from a different world version?");
  }
  return { seed, players: result };
}

function splitSpoilerEntry(line, multi, byName, ids) {
  let at = line.indexOf(": ");
  while (at !== -1) {
    const left = line.slice(0, at);
    const item = line.slice(at + 2).trim();
    if (multi) {
      const match = left.match(/^(.*) \((.+)\)$/);
      if (match && byName.has(match[2])) {
        const own = ` (${match[2]})`;
        return {
          player: match[2],
          id: ids.get(match[1]),
          item: item.endsWith(own) ? item.slice(0, -own.length) : item,
        };
      }
    } else if (ids.has(left) || !line.slice(at + 2).includes(": ")) {
      return { player: [...byName.keys()][0], id: ids.get(left), item };
    }
    at = line.indexOf(": ", at + 2);
  }
  return null;
}
