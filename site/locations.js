import { parseSpoiler, RoomTracker } from "./tracker.js";

const TICKS_KEY = "utd-locations-ticks-v1";
const ROOM_KEY = "utd-map-room-v1";
const SPOILER_KEY = "utd-map-spoiler-v1";
const SVG_NS = "http://www.w3.org/2000/svg";
const MAP_IMAGE = "./assets/maps/underground.png";

const AREA_COLORS = {
  hub:       { fill: "#383418", stroke: "#ffff00" },
  ruins:     { fill: "#481c58", stroke: "#d56be8" },
  snowdin:   { fill: "#18405c", stroke: "#5cdcff" },
  waterfall: { fill: "#183068", stroke: "#5698ff" },
  hotland:   { fill: "#5c2612", stroke: "#ff8634" },
  core:      { fill: "#26384c", stroke: "#9ac4e4" },
  new_home:  { fill: "#4e4018", stroke: "#ffda56" },
  global:    { fill: "#4a1414", stroke: "#ff4444" },
};

const ROUTE_MAP = {
  0: "neutral",
  1: "pacifist",
  2: "genocide",
  3: "all_routes",
  neutral: "neutral",
  pacifist: "pacifist",
  genocide: "genocide",
  all_routes: "all_routes",
};

// Optional checks that would crowd the list; always listed when the tracked seed has them.
const EXTRA_CATEGORIES = new Set(["save", "miniboss", "monster", "visit"]);

// Dynamic pool ID ranges for live room counting
const POOL_ID_RANGES = {
  "Hub Shop 1 – 500": [1, 500],
  "Ruins Spare 1 – 100": [78013, 78112],
  "Ruins Kill 1 – 100": [6000, 6099],
  "Snowdin Spare 1 – 100": [78113, 78212],
  "Snowdin Kill 1 – 100": [7000, 7099],
  "Waterfall Spare 1 – 100": [78213, 78312],
  "Waterfall Kill 1 – 100": [8000, 8099],
  "Hotland Spare 1 – 100": [78313, 78412],
  "Hotland Kill 1 – 100": [9000, 9099],
  "LOVE 2 – 20": [79902, 79920],
  "ATK 2 – 20": [79800, 79818],
  "DEF 5, 9, 13, 17, 20": [79700, 79704],
  "HP 2 – 20": [79600, 79618],
};

const storage = {
  get(key) {
    try {
      return JSON.parse(localStorage.getItem(key) ?? "null");
    } catch {
      return null;
    }
  },
  set(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // ignore storage errors
    }
  },
};

let DATA = null;
let MAPS_META = null;
let ticks = new Set(storage.get(TICKS_KEY) ?? []);
let viewState = null;
let recent = new Set();
let litTimer = null;
let atlas = null;

const tracking = {
  room: null,
  spoiler: null,
  get live() {
    return Boolean(this.room);
  },
  get spoilerItems() {
    return this.spoiler?.players[this.spoiler.player]?.items ?? null;
  },
  get seedChecks() {
    return this.room?.locations ?? this.spoilerItems ?? null;
  },
  found(id) {
    return this.room ? this.room.found.has(id) : ticks.has(id);
  },
  item(id) {
    return this.room?.items.get(id) ?? this.spoilerItems?.get(id) ?? "";
  },
};

const state = {
  route: "any",
  area: "",
  room: "",
  query: "",
  status: "",
  showBonus: true,
  showExtra: false,
  showPools: true,
};

const statusMessages = { room: "", spoiler: "" };

function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function svgEl(tag, attrs = {}) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== undefined && v !== null) node.setAttribute(k, String(v));
  }
  return node;
}

function saveTicks() {
  storage.set(TICKS_KEY, [...ticks]);
}

function routeBadge(routes) {
  if (routes.length === 4) return "";
  if (routes.length === 2 && routes.includes("pacifist") && routes.includes("all_routes")) {
    return '<span class="tag route-pacifist">Pacifist / All</span>';
  }
  if (routes.length === 2 && routes.includes("genocide") && routes.includes("all_routes")) {
    return '<span class="tag route-genocide">Genocide / All</span>';
  }
  if (routes.length === 3 && !routes.includes("genocide")) {
    return '<span class="tag">Non-Genocide</span>';
  }
  return `<span class="tag">${esc(routes.join(", "))}</span>`;
}

function categoryBadge(cat) {
  const labels = {
    bonus: "Bonus",
    boss: "Boss / Date",
    shop: "Shop",
    artifact: "Artifact",
    save: "SAVE",
    miniboss: "Mini-boss",
    monster: "Monster",
    visit: "Visit",
  };
  if (!labels[cat]) return "";
  return `<span class="tag cat-${esc(cat)}">${labels[cat]}</span>`;
}

function matchesRoute(routes) {
  return state.route === "any" || routes.includes(state.route);
}

function matchesQuery(parts) {
  if (!state.query) return true;
  const hay = parts.filter(Boolean).join(" ").toLowerCase();
  return hay.includes(state.query);
}

function showStatus() {
  const el = document.getElementById("tracking-status");
  const text = [statusMessages.room, statusMessages.spoiler].filter(Boolean).join(" · ");
  el.textContent = text;
  el.classList.toggle("is-live", tracking.live);
}

function updateSeedSummary() {
  const box = document.getElementById("seed-summary");
  if (!tracking.room) {
    box.hidden = true;
    box.innerHTML = "";
    return;
  }
  const sd = tracking.room.slotData || {};
  const pills = [];
  if (tracking.room.seedName) pills.push(`<span>Seed <code>${esc(tracking.room.seedName)}</code></span>`);
  const routeKey = ROUTE_MAP[sd.route_required];
  if (routeKey) pills.push(`<span>Route <b>${esc(routeKey.replace("_", " "))}</b></span>`);
  pills.push(`<span>Checks <b>${tracking.room.found.size} / ${tracking.room.locations.size}</b></span>`);
  if (sd.bonus_locations) pills.push(`<span>Bonus chests <b>ON</b></span>`);
  const on = (value) => Boolean(value) && value !== "off";
  if (on(sd.spare_sanity)) pills.push(`<span>Spare sanity <b>ON</b></span>`);
  if (on(sd.kill_sanity)) pills.push(`<span>Kill sanity <b>ON</b></span>`);
  if (on(sd.save_point_checks)) pills.push(`<span>SAVE points <b>ON</b></span>`);
  if (on(sd.mini_boss_checks)) pills.push(`<span>Mini-bosses <b>ON</b></span>`);
  if (on(sd.monster_checks)) pills.push(`<span>Monsters <b>ON</b></span>`);
  if (on(sd.exploration_checks)) pills.push(`<span>Exploration <b>${esc(String(sd.exploration_checks).replace("_", " "))}</b></span>`);
  box.innerHTML = pills.join("");
  box.hidden = false;
}

function attachPanZoom(viewport, svg, baseW, baseH) {
  if (!viewState) {
    viewState = { x: 0, y: 0, w: baseW, h: baseH };
  }

  function apply() {
    viewState.w = Math.min(baseW, Math.max(baseW / 6, viewState.w));
    viewState.h = viewState.w * (baseH / baseW);
    viewState.x = Math.max(0, Math.min(baseW - viewState.w, viewState.x));
    viewState.y = Math.max(0, Math.min(baseH - viewState.h, viewState.y));
    svg.setAttribute(
      "viewBox",
      `${viewState.x.toFixed(1)} ${viewState.y.toFixed(1)} ${viewState.w.toFixed(1)} ${viewState.h.toFixed(1)}`
    );
    // The whole map is visible: leave vertical swipes to the page.
    viewport.style.touchAction = viewState.w >= baseW ? "pan-y" : "none";
    const scale = Math.sqrt(viewState.w / baseW).toFixed(3);
    for (const pin of svg.querySelectorAll(".atlas-pin")) {
      pin.setAttribute("transform", `translate(${pin.dataset.x}, ${pin.dataset.y}) scale(${scale})`);
    }
  }
  apply();

  function zoomBy(factor, clientX, clientY) {
    const rect = svg.getBoundingClientRect();
    const rx = rect.width ? (clientX - rect.left) / rect.width : 0.5;
    const ry = rect.height ? (clientY - rect.top) / rect.height : 0.5;
    const oldW = viewState.w;
    const oldH = viewState.h;
    const newW = Math.min(baseW, Math.max(baseW / 6, oldW * factor));
    const newH = newW * (baseH / baseW);
    viewState.x += (oldW - newW) * rx;
    viewState.y += (oldH - newH) * ry;
    viewState.w = newW;
    viewState.h = newH;
    apply();
  }

  viewport.addEventListener(
    "wheel",
    (event) => {
      if (event.deltaY > 0 && viewState.w >= baseW) return; // Fully zoomed out: scroll the page.
      event.preventDefault();
      zoomBy(event.deltaY > 0 ? 1.2 : 1 / 1.2, event.clientX, event.clientY);
    },
    { passive: false }
  );

  let drag = null;
  const touches = new Map();
  const spread = () => {
    const [a, b] = [...touches.values()];
    return { size: Math.hypot(a.x - b.x, a.y - b.y) || 1, x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
  };
  viewport.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "touch") {
      touches.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (touches.size === 2) {
        drag = null; // Two fingers zoom instead.
        viewport.classList.remove("dragging");
        return;
      }
    }
    if (event.button !== 0 || event.target.closest(".atlas-pin")) return;
    drag = { id: event.pointerId, sx: event.clientX, sy: event.clientY, ox: viewState.x, oy: viewState.y };
    viewport.setPointerCapture(event.pointerId);
    viewport.classList.add("dragging");
  });
  viewport.addEventListener("pointermove", (event) => {
    if (touches.has(event.pointerId)) {
      const before = touches.size === 2 ? spread() : null;
      touches.set(event.pointerId, { x: event.clientX, y: event.clientY });
      if (before) {
        const now = spread();
        zoomBy(before.size / now.size, now.x, now.y);
        return;
      }
    }
    if (!drag || event.pointerId !== drag.id) return;
    const rect = svg.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    viewState.x = drag.ox - (event.clientX - drag.sx) * (viewState.w / rect.width);
    viewState.y = drag.oy - (event.clientY - drag.sy) * (viewState.h / rect.height);
    apply();
  });
  const endDrag = (event) => {
    touches.delete(event.pointerId);
    if (!drag || event.pointerId !== drag.id) return;
    drag = null;
    viewport.classList.remove("dragging");
  };
  viewport.addEventListener("pointerup", endDrag);
  viewport.addEventListener("pointercancel", endDrag);
  viewport.addEventListener("pointerleave", endDrag);

  return {
    apply,
    zoomIn() {
      const rect = svg.getBoundingClientRect();
      zoomBy(1 / 1.35, rect.left + rect.width / 2, rect.top + rect.height / 2);
    },
    zoomOut() {
      const rect = svg.getBoundingClientRect();
      zoomBy(1.35, rect.left + rect.width / 2, rect.top + rect.height / 2);
    },
    reset() {
      viewState.x = 0;
      viewState.y = 0;
      viewState.w = baseW;
      viewState.h = baseH;
      apply();
    },
  };
}

function getRevealState() {
  const form = document.getElementById("spoiler-form");
  return Boolean(form?.elements.reveal?.checked && tracking.spoilerItems);
}

function filterStaticLocations({ ignoreArea = false, ignoreRoom = false } = {}) {
  if (!DATA) return [];
  const seedChecks = tracking.seedChecks;
  const reveal = getRevealState();
  return DATA.locations.filter((loc) => {
    if (seedChecks && !seedChecks.has(loc.id)) return false;
    if (!state.showBonus && loc.category === "bonus") return false;
    if (!seedChecks && !state.showExtra && EXTRA_CATEGORIES.has(loc.category)) return false;
    if (!matchesRoute(loc.routes)) return false;
    if (!ignoreArea && state.area && loc.area !== state.area) return false;
    if (!ignoreRoom && state.room && (loc.scene || loc.room) !== state.room) return false;
    if (state.status) {
      const isFound = tracking.found(loc.id);
      if (state.status === "found" && !isFound) return false;
      if (state.status === "missing" && isFound) return false;
    }
    const knownItem = tracking.found(loc.id) || reveal ? tracking.item(loc.id) : "";
    return matchesQuery([loc.name, loc.room, loc.scene, String(loc.id), loc.note, loc.category, knownItem]);
  });
}

// The map, its zoom handlers and toolbar are built once; only the pins follow the filters.
function buildAtlas(stage) {
  const { width, height } = MAPS_META.projection;
  const viewport = document.createElement("div");
  viewport.className = "atlas-viewport";
  viewport.setAttribute("role", "region");
  viewport.setAttribute("aria-label", "Interactive Underground room map");

  const svg = svgEl("svg", {
    class: "atlas-svg",
    viewBox: `0 0 ${width} ${height}`,
    preserveAspectRatio: "xMidYMid meet",
  });
  const pinLayer = svgEl("g", { class: "atlas-pins" });
  svg.append(svgEl("image", { href: MAP_IMAGE, x: 0, y: 0, width, height }), pinLayer);
  viewport.append(svg);

  const tooltip = document.createElement("div");
  tooltip.className = "atlas-tooltip";
  tooltip.hidden = true;

  const controls = attachPanZoom(viewport, svg, width, height);
  const toolbar = document.createElement("div");
  toolbar.className = "atlas-toolbar";
  toolbar.innerHTML = `
    <button type="button" data-zoom="in" title="Zoom in" aria-label="Zoom in">+</button>
    <button type="button" data-zoom="out" title="Zoom out" aria-label="Zoom out">−</button>
    <button type="button" data-zoom="reset" title="Reset view">Reset</button>
  `;
  toolbar.querySelector('[data-zoom="in"]').addEventListener("click", controls.zoomIn);
  toolbar.querySelector('[data-zoom="out"]').addEventListener("click", controls.zoomOut);
  toolbar.querySelector('[data-zoom="reset"]').addEventListener("click", controls.reset);

  stage.replaceChildren(viewport, toolbar, tooltip);
  return { pinLayer, tooltip, controls };
}

function renderAtlas(mapLocations) {
  const stage = document.getElementById("atlas-stage");
  const banner = document.getElementById("room-banner");
  if (!MAPS_META) return;
  atlas ??= buildAtlas(stage);
  const { tooltip } = atlas;
  tooltip.hidden = true;
  const pins = [];

  // Group matching checks by game scene
  const byRoom = new Map();
  for (const loc of mapLocations) {
    const scene = loc.scene || loc.room;
    const roomInfo = MAPS_META.rooms[scene];
    if (!roomInfo) continue;
    if (!byRoom.has(scene)) {
      byRoom.set(scene, { scene, info: roomInfo, locs: [] });
    }
    byRoom.get(scene).locs.push(loc);
  }

  for (const group of byRoom.values()) {
    const { scene, info, locs } = group;
    const total = locs.length;
    let found = 0;
    let isLit = false;
    for (const loc of locs) {
      if (tracking.found(loc.id)) found++;
      if (recent.has(loc.id)) isLit = true;
    }
    const remaining = total - found;
    const colors = AREA_COLORS[info.area] || AREA_COLORS.hub;
    const isSelected = state.room === scene;
    const isDimmed = Boolean(state.area && info.area !== state.area);

    const g = svgEl("g", {
      class: "atlas-pin",
      transform: `translate(${info.x.toFixed(1)}, ${info.y.toFixed(1)})`,
      tabindex: "0",
      role: "button",
      "aria-label": `${scene}: ${found} of ${total} checks`,
    });
    g.dataset.x = info.x.toFixed(1);
    g.dataset.y = info.y.toFixed(1);
    g.dataset.room = scene;
    g.dataset.area = info.area;

    if (isSelected) g.classList.add("selected");
    if (isDimmed) g.classList.add("dimmed");
    if (isLit) g.classList.add("lit");
    if (found === total) g.classList.add("cleared");
    else if (found > 0) g.classList.add("partial");

    const r = total >= 6 ? 15 : total >= 3 ? 13 : 11;
    if (isSelected) {
      g.append(svgEl("circle", { class: "pin-ring", r: r + 6 }));
    }
    g.append(
      svgEl("circle", {
        class: "pin-body",
        r,
        style: `fill:${found === total ? "#102814" : colors.fill};stroke:${isLit ? "#ffff00" : found === total ? "#00c000" : colors.stroke}`,
      })
    );

    const label = svgEl("text", {});
    label.textContent = found === total ? "✓" : String(remaining);
    g.append(label);

    const previewNames = locs.slice(0, 3).map((l) => l.name).join(" · ") + (locs.length > 3 ? ` (+${locs.length - 3})` : "");
    const showTip = (event) => {
      const areaName = MAPS_META.areas[info.area]?.name || info.area;
      tooltip.innerHTML = `
        <strong>${esc(areaName)} · <code>${esc(scene)}</code></strong>
        <small>${found} / ${total} checked${info.savepoint ? " · ★ SAVE Point" : ""}</small>
        <small class="tip-preview">${esc(previewNames)}</small>
      `;
      tooltip.hidden = false;
      const rect = stage.getBoundingClientRect();
      const px = (event.clientX ?? rect.left + rect.width / 2) - rect.left + 16;
      const py = (event.clientY ?? rect.top + rect.height / 2) - rect.top + 16;
      tooltip.style.left = `${Math.min(Math.max(8, rect.width - 290), Math.max(8, px))}px`;
      tooltip.style.top = `${Math.min(Math.max(8, rect.height - 96), Math.max(8, py))}px`;
    };
    g.addEventListener("pointerenter", showTip);
    g.addEventListener("pointermove", showTip);
    g.addEventListener("pointerleave", () => { tooltip.hidden = true; });
    g.addEventListener("focus", showTip);
    g.addEventListener("blur", () => { tooltip.hidden = true; });
    g.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        g.dispatchEvent(new MouseEvent("click", { bubbles: true }));
      }
    });

    pins.push(g);
  }

  atlas.pinLayer.replaceChildren(...pins);
  atlas.controls.apply();

  // Room banner when a room pin is selected
  if (state.room && MAPS_META.rooms[state.room]) {
    const info = MAPS_META.rooms[state.room];
    const areaName = MAPS_META.areas[info.area]?.name || info.area;
    banner.innerHTML = `
      <span>Room <code>${esc(state.room)}</code> (${esc(areaName)}, ${info.pixel_w}×${info.pixel_h}px${info.savepoint ? ", ★ SAVE" : ""})</span>
      <button type="button" class="btn small" id="clear-room"><svg class="soul"><use href="#soul"/></svg>Show all rooms</button>
    `;
    banner.hidden = false;
    banner.querySelector("#clear-room").addEventListener("click", () => {
      state.room = "";
      render();
    });
  } else {
    banner.hidden = true;
    banner.innerHTML = "";
  }
}

function renderAreaChips(allMatching) {
  const chipsEl = document.getElementById("area-chips");
  const counts = new Map();
  for (const area of DATA.areas) counts.set(area.id, { total: 0, found: 0, lit: false });
  for (const loc of allMatching) {
    const c = counts.get(loc.area);
    if (!c) continue;
    c.total++;
    if (tracking.found(loc.id)) c.found++;
    if (recent.has(loc.id)) c.lit = true;
  }

  const parts = DATA.areas
    .filter((a) => counts.get(a.id).total > 0 || a.id === "hub" || a.id === "global")
    .map((area) => {
      const c = counts.get(area.id);
      const pressed = state.area === area.id;
      const pct = c.total > 0 ? Math.round((c.found / c.total) * 100) : 0;
      const cleared = c.total > 0 && c.found === c.total;
      const cls = ["area-chip", `area-${area.id}`, cleared ? "cleared" : "", c.lit ? "lit" : ""]
        .filter(Boolean)
        .join(" ");
      const countText = c.total > 0 ? `${c.found}/${c.total}` : "pool";
      return `<button type="button" class="${cls}" data-area="${esc(area.id)}" aria-pressed="${pressed}" style="--found:${pct}%">
        <span>${esc(area.name)}</span>
        <small>${countText}</small>
      </button>`;
    });

  chipsEl.innerHTML = parts.join("");
}

function poolLiveStats(poolName) {
  if (!tracking.room) return null;
  const range = POOL_ID_RANGES[poolName];
  if (!range) return null;
  const [lo, hi] = range;
  let total = 0;
  let found = 0;
  for (const id of tracking.room.locations) {
    if (id >= lo && id <= hi) {
      total++;
      if (tracking.room.found.has(id)) found++;
    }
  }
  return { total, found };
}

/** Selector that finds the focused control again after its part of the page is rebuilt. */
function focusSelector() {
  const el = document.activeElement;
  if (el?.dataset.locId) return `[data-loc-id="${el.dataset.locId}"]`;
  if (el?.matches(".atlas-pin")) return `.atlas-pin[data-room="${el.dataset.room}"]`;
  if (el?.matches(".area-chip")) return `.area-chip[data-area="${el.dataset.area}"]`;
  if (el?.matches(".door-details > summary")) return `.door-details[data-doors="${el.parentElement.dataset.doors}"] > summary`;
  return "";
}

function render() {
  if (!DATA) return;
  const focused = focusSelector();
  const openDoors = new Set(
    [...document.querySelectorAll(".door-details[open]")].map((el) => el.dataset.doors)
  );

  const mapLocations = filterStaticLocations({ ignoreArea: true, ignoreRoom: true });
  renderAtlas(mapLocations);
  renderAreaChips(mapLocations);

  const visibleLocations = filterStaticLocations();
  const container = document.getElementById("areas-container");
  const reveal = getRevealState();

  const clearBtn = document.getElementById("clear-ticks");
  if (clearBtn) clearBtn.hidden = tracking.live;

  let visibleCount = 0;
  let checkedCount = 0;
  const areaHtml = [];

  for (const area of DATA.areas) {
    if (state.area && area.id !== state.area) continue;

    const locs = visibleLocations.filter((loc) => loc.area === area.id);

    const pools =
      state.showPools && !state.room
        ? DATA.pools.filter((p) => {
            if (p.area !== area.id) return false;
            if (!matchesRoute(p.routes)) return false;
            const live = poolLiveStats(p.name);
            if (live && live.total === 0) return false;
            return matchesQuery([p.name, p.option, p.id_range, p.note]);
          })
        : [];

    const doors =
      state.showPools && !state.room
        ? (DATA.doors_by_area[area.id] || []).filter((d) => {
            if (tracking.room && !tracking.room.locations.has(d.id)) return false;
            return matchesQuery([d.name, d.door, String(d.id), "door lock"]);
          })
        : [];

    if (locs.length === 0 && pools.length === 0 && doors.length === 0) continue;

    visibleCount += locs.length;
    for (const loc of locs) {
      if (tracking.found(loc.id)) checkedCount++;
    }

    let locListHtml = "";
    if (locs.length > 0) {
      locListHtml = `<ul class="loc-list">${locs
        .map((loc) => {
          const isFound = tracking.found(loc.id);
          const isLit = recent.has(loc.id);
          const checked = isFound ? " checked" : "";
          const disabled = tracking.live ? " disabled" : "";
          const item = tracking.item(loc.id);
          const itemHtml =
            item && (isFound || reveal)
              ? `<span class="loc-item-found">Holds <b>${esc(item)}</b></span>`
              : "";
          return `<li class="loc-item${isLit ? " lit" : ""}${isFound ? " is-found" : ""}">
            <label class="loc-label${tracking.live ? " is-live" : ""}">
              <input type="checkbox" data-loc-id="${loc.id}"${checked}${disabled}>
              <span class="tick" aria-hidden="true"><svg class="soul"><use href="#soul"/></svg></span>
              <span class="loc-main">
                <span class="loc-name">${esc(loc.name)}</span>
                <span class="loc-meta">
                  <span><code>${esc(loc.scene || loc.room)}</code></span>
                  <span>ID <code>${loc.id}</code></span>
                  ${loc.note ? `<span class="loc-note">${esc(loc.note)}</span>` : ""}
                </span>
                ${itemHtml}
              </span>
              <span class="tags">
                ${categoryBadge(loc.category)}
                ${routeBadge(loc.routes)}
              </span>
            </label>
          </li>`;
        })
        .join("")}</ul>`;
    }

    let poolHtml = "";
    if (pools.length > 0 || doors.length > 0) {
      const rows = pools
        .map((p) => {
          const live = poolLiveStats(p.name);
          const progressCell = live
            ? `<td><b>${live.found} / ${live.total}</b></td>`
            : `<td><code>${esc(p.id_range)}</code></td>`;
          return `<tr>
            <td><b>${esc(p.name)}</b></td>
            <td><code>${esc(p.option)}</code></td>
            ${progressCell}
            <td>${esc(p.note)}</td>
          </tr>`;
        })
        .join("");

      const doorHtml =
        doors.length > 0
          ? `<details class="door-details" data-doors="${esc(area.id)}"${openDoors.has(area.id) ? " open" : ""}>
              <summary>Approach Door locks in ${esc(area.name)} (${doors.length})</summary>
              <ul class="door-grid">${doors
                .map((d) => {
                  const found = tracking.room?.found.has(d.id);
                  return `<li class="${found ? "door-found" : ""}">${found ? "✓ " : ""}<code>${d.id}</code> ${esc(d.door)}</li>`;
                })
                .join("")}</ul>
            </details>`
          : "";

      poolHtml = `<div class="pool-block">
        <h3>Dynamic pools &amp; door locks</h3>
        ${
          rows
            ? `<table class="pool-table">
                <thead><tr><th>Pool</th><th>Option</th><th>${tracking.live ? "Progress" : "IDs"}</th><th>Notes</th></tr></thead>
                <tbody>${rows}</tbody>
              </table>`
            : ""
        }
        ${doorHtml}
      </div>`;
    }

    areaHtml.push(`<section class="box" id="area-${esc(area.id)}">
      <div class="area-head">
        <h2>${esc(area.name)}</h2>
        <span class="area-key">Key: ${esc(area.key)}</span>
      </div>
      <p class="area-summary">${esc(area.summary)}</p>
      ${locListHtml}
      ${poolHtml}
    </section>`);
  }

  container.innerHTML =
    areaHtml.length > 0
      ? areaHtml.join("")
      : '<section class="box"><p class="say">No locations match the current filter.</p></section>';

  updateHp(checkedCount, visibleCount);
  updateSeedSummary();
  if (focused) document.querySelector(focused)?.focus({ preventScroll: true });
}

function updateHp(done, total) {
  const pct = total > 0 ? Math.round((done / total) * 100) : 0;
  document.getElementById("hp-fill").style.width = `${pct}%`;
  document.getElementById("hp-count").textContent = `${done} / ${total}`;
}

function showSpoilerUi() {
  const form = document.getElementById("spoiler-form");
  const spoiler = tracking.spoiler;
  for (const node of form.querySelectorAll("[data-spoiler-only]")) node.hidden = !spoiler;
  form.querySelector("[data-spoiler-player]").hidden = !spoiler || spoiler.players.length < 2;
  if (spoiler) {
    const select = form.elements.player;
    select.innerHTML = spoiler.players
      .map((entry, idx) => `<option value="${idx}">${esc(entry.name || "Player 1")}</option>`)
      .join("");
    select.value = String(spoiler.player);
    const entry = spoiler.players[spoiler.player];
    statusMessages.spoiler =
      `Spoiler${spoiler.seed ? ` (${spoiler.seed})` : ""}` +
      `${entry.name ? ` · ${entry.name}` : ""}: ${entry.items.size} checks loaded`;
  } else {
    statusMessages.spoiler = "";
  }
  showStatus();
}

function saveSpoiler() {
  const spoiler = tracking.spoiler;
  storage.set(
    SPOILER_KEY,
    spoiler && {
      seed: spoiler.seed,
      player: spoiler.player,
      players: spoiler.players.map((entry) => ({ name: entry.name, items: [...entry.items] })),
    }
  );
}

// Buttons that throw work away ask once more before they do it.
function confirmClick(button, action) {
  const label = button.lastChild, text = label.textContent;
  let timer = 0;
  const calm = () => { clearTimeout(timer); timer = 0; label.textContent = text; };
  button.addEventListener("click", () => {
    if (timer) { calm(); action(); return; }
    label.textContent = "Really?";
    timer = setTimeout(calm, 3000);
  });
}

function wireEvents(roomTracker) {
  // Room tracking form
  const roomForm = document.getElementById("room-form");
  const savedRoom = storage.get(ROOM_KEY);
  if (savedRoom) {
    roomForm.elements.address.value = savedRoom.address ?? "";
    roomForm.elements.slot.value = savedRoom.slot ?? "";
  }
  roomForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const { address, slot, password } = roomForm.elements;
    try {
      roomTracker.connect(address.value, slot.value, password.value, location.protocol === "https:");
      storage.set(ROOM_KEY, { address: address.value.trim(), slot: slot.value.trim() });
    } catch (err) {
      statusMessages.room = err.message;
      showStatus();
    }
  });
  roomForm.elements.disconnect.addEventListener("click", () => {
    roomTracker.disconnect();
    roomForm.elements.connect.focus();
  });

  // Spoiler form
  const spoilerForm = document.getElementById("spoiler-form");
  spoilerForm.addEventListener("submit", (event) => event.preventDefault());
  spoilerForm.elements.file.addEventListener("change", async () => {
    const [file] = spoilerForm.elements.file.files;
    if (!file || !DATA) return;
    try {
      const parsed = parseSpoiler(await file.text(), DATA);
      const slot = tracking.room?.slotName;
      const preferred = parsed.players.findIndex((entry) => entry.name === slot);
      tracking.spoiler = { ...parsed, player: Math.max(0, preferred) };
      spoilerForm.elements.reveal.checked = false;
      saveSpoiler();
      showSpoilerUi();
      render();
    } catch (err) {
      statusMessages.spoiler = `${file.name}: ${err.message}`;
      showStatus();
    } finally {
      spoilerForm.elements.file.value = "";
    }
  });
  spoilerForm.elements.player.addEventListener("change", () => {
    if (!tracking.spoiler) return;
    tracking.spoiler.player = Number(spoilerForm.elements.player.value);
    saveSpoiler();
    showSpoilerUi();
    render();
  });
  spoilerForm.elements.reveal.addEventListener("change", render);
  spoilerForm.elements.forget.addEventListener("click", () => {
    tracking.spoiler = null;
    saveSpoiler();
    showSpoilerUi();
    render();
  });

  // Atlas pin clicks
  document.getElementById("atlas-stage").addEventListener("click", (event) => {
    const pin = event.target.closest(".atlas-pin");
    if (!pin) return;
    const pinRoom = pin.dataset.room || "";
    const pinArea = pin.dataset.area || "";
    if (pinRoom) {
      const same = state.room === pinRoom;
      state.room = same ? "" : pinRoom;
      if (!same && pinArea) state.area = pinArea;
      render();
      if (state.room) {
        document.getElementById("areas-container").scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }
  });

  // Area chip clicks
  document.getElementById("area-chips").addEventListener("click", (event) => {
    const btn = event.target.closest("button[data-area]");
    if (!btn) return;
    const areaId = btn.dataset.area;
    state.area = state.area === areaId ? "" : areaId;
    state.room = "";
    render();
  });

  // Filters
  document.querySelectorAll('input[name="route"]').forEach((el) => {
    el.addEventListener("change", () => {
      state.route = el.value;
      render();
    });
  });

  let searchTimer = 0;
  document.getElementById("search").addEventListener("input", (ev) => {
    state.query = ev.target.value.trim().toLowerCase();
    clearTimeout(searchTimer);
    searchTimer = setTimeout(render, 120);
  });

  document.getElementById("status-filter").addEventListener("change", (ev) => {
    state.status = ev.target.value;
    render();
  });

  document.getElementById("show-bonus").addEventListener("change", (ev) => {
    state.showBonus = ev.target.checked;
    render();
  });

  document.getElementById("show-extra").addEventListener("change", (ev) => {
    state.showExtra = ev.target.checked;
    render();
  });

  document.getElementById("show-pools").addEventListener("change", (ev) => {
    state.showPools = ev.target.checked;
    render();
  });

  // Local ticks (when not connected to live room)
  document.getElementById("areas-container").addEventListener("change", (ev) => {
    if (tracking.live) return;
    const target = ev.target;
    if (!(target instanceof HTMLInputElement) || !target.dataset.locId) return;
    const id = Number(target.dataset.locId);
    if (target.checked) ticks.add(id);
    else ticks.delete(id);
    saveTicks();
    render();
  });

  confirmClick(document.getElementById("clear-ticks"), () => {
    ticks.clear();
    saveTicks();
    render();
  });
}

async function init() {
  const roomForm = document.getElementById("room-form");
  const roomTracker = new RoomTracker(
    { game: "Undertale Beta", minimumArchipelago: "0.6.8" },
    {
      onChange(roomState) {
        const firstConnect = !tracking.room;
        tracking.room = roomState;

        // Auto-select route from slot_data on initial connect
        if (firstConnect && roomState.slotData) {
          const detectedRoute = ROUTE_MAP[roomState.slotData.route_required];
          if (detectedRoute) {
            state.route = detectedRoute;
            const radio = document.querySelector(`input[name="route"][value="${detectedRoute}"]`);
            if (radio) radio.checked = true;
          }
        }

        if (roomState.recent.length) {
          recent = new Set([...recent, ...roomState.recent]);
          clearTimeout(litTimer);
          litTimer = setTimeout(() => {
            recent = new Set();
            document.querySelectorAll(".lit").forEach((el) => el.classList.remove("lit"));
          }, 4000);
        }
        render();
      },
      onStatus(kind, message) {
        statusMessages.room = message;
        const following = kind === "connecting" || kind === "connected" || kind === "retrying";
        roomForm.elements.connect.hidden = following;
        roomForm.elements.disconnect.hidden = !following;
        for (const name of ["address", "slot", "password"]) {
          roomForm.elements[name].disabled = following;
        }
        if (kind === "error" || kind === "closed") {
          tracking.room = null;
          recent = new Set();
          render();
        }
        showStatus();
      },
    }
  );

  // Restore saved spoiler if any
  const savedSpoiler = storage.get(SPOILER_KEY);
  if (Array.isArray(savedSpoiler?.players) && savedSpoiler.players.length) {
    tracking.spoiler = {
      seed: String(savedSpoiler.seed ?? ""),
      player: Math.min(Number(savedSpoiler.player) || 0, savedSpoiler.players.length - 1),
      players: savedSpoiler.players.map((entry) => ({ ...entry, items: new Map(entry.items) })),
    };
  }

  wireEvents(roomTracker);
  showSpoilerUi();

  try {
    const [locResp, mapResp] = await Promise.all([
      fetch("./locations-data.json"),
      fetch("./assets/maps/maps_meta.json"),
    ]);
    if (!locResp.ok) throw new Error(`locations-data.json HTTP ${locResp.status}`);
    if (!mapResp.ok) throw new Error(`maps_meta.json HTTP ${mapResp.status}`);
    DATA = await locResp.json();
    MAPS_META = await mapResp.json();
    render();
  } catch (err) {
    document.getElementById("atlas-stage").innerHTML = `<p class="say">Could not load Underground map (${esc(err.message)}).</p>`;
    document.getElementById("areas-container").innerHTML = `<section class="box"><p class="say">Could not load location data (${esc(err.message)}).</p></section>`;
  }
}

document.addEventListener("DOMContentLoaded", init);
