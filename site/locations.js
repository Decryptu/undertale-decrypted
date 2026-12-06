(() => {
  const STORAGE_KEY = "utd-locations-ticks-v1";
  let DATA = null;
  let ticks = loadTicks();

  const state = {
    route: "any",
    query: "",
    showBonus: true,
    showPools: true,
  };

  function loadTicks() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? new Set(JSON.parse(raw)) : new Set();
    } catch {
      return new Set();
    }
  }

  function saveTicks() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify([...ticks]));
    } catch {
      // ignore storage errors
    }
  }

  function esc(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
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
    };
    if (!labels[cat]) return "";
    return `<span class="tag cat-${esc(cat)}">${labels[cat]}</span>`;
  }

  function matchesRoute(routes) {
    return state.route === "any" || routes.includes(state.route);
  }

  function matchesQuery(parts) {
    if (!state.query) return true;
    const hay = parts.join(" ").toLowerCase();
    return hay.includes(state.query);
  }

  function render() {
    if (!DATA) return;
    const container = document.getElementById("areas-container");
    const jump = document.getElementById("area-jump");

    let visibleCount = 0;
    let tickedCount = 0;
    const areaHtml = [];
    const jumpHtml = [];

    for (const area of DATA.areas) {
      const locs = DATA.locations.filter((loc) => {
        if (loc.area !== area.id) return false;
        if (!state.showBonus && loc.category === "bonus") return false;
        if (!matchesRoute(loc.routes)) return false;
        return matchesQuery([loc.name, loc.room, String(loc.id), loc.note, loc.category]);
      });

      const pools = state.showPools
        ? DATA.pools.filter((p) => {
            if (p.area !== area.id) return false;
            if (!matchesRoute(p.routes)) return false;
            return matchesQuery([p.name, p.option, p.id_range, p.note]);
          })
        : [];

      const doors = state.showPools
        ? (DATA.doors_by_area[area.id] || []).filter((d) =>
            matchesQuery([d.name, d.door, String(d.id), "door lock"])
          )
        : [];

      if (locs.length === 0 && pools.length === 0 && doors.length === 0) {
        continue;
      }

      visibleCount += locs.length;
      for (const loc of locs) {
        if (ticks.has(loc.id)) tickedCount++;
      }

      const countLabel = locs.length > 0 ? `${locs.length}` : `${pools.length} pool${pools.length === 1 ? "" : "s"}`;
      jumpHtml.push(
        `<a class="area-pill" href="#area-${esc(area.id)}">${esc(area.name)} <b>(${countLabel})</b></a>`
      );

      let locListHtml = "";
      if (locs.length > 0) {
        locListHtml = `<ul class="loc-list">${locs
          .map((loc) => {
            const checked = ticks.has(loc.id) ? " checked" : "";
            return `<li class="loc-item">
              <label class="loc-label">
                <input type="checkbox" data-loc-id="${loc.id}"${checked}>
                <span class="tick" aria-hidden="true"><svg class="soul"><use href="#soul"/></svg></span>
                <span class="loc-main">
                  <span class="loc-name">${esc(loc.name)}</span>
                  <span class="loc-meta">
                    <span><code>${esc(loc.room)}</code></span>
                    <span>ID <code>${loc.id}</code></span>
                    ${loc.note ? `<span class="loc-note">${esc(loc.note)}</span>` : ""}
                  </span>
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
          .map(
            (p) => `<tr>
              <td><b>${esc(p.name)}</b></td>
              <td><code>${esc(p.option)}</code></td>
              <td><code>${esc(p.id_range)}</code></td>
              <td>${esc(p.note)}</td>
            </tr>`
          )
          .join("");

        const doorHtml =
          doors.length > 0
            ? `<details class="door-details">
                <summary>Approach Door locks in ${esc(area.name)} (${doors.length})</summary>
                <ul class="door-grid">${doors
                  .map((d) => `<li><code>${d.id}</code> ${esc(d.door)}</li>`)
                  .join("")}</ul>
              </details>`
            : "";

        poolHtml = `<div class="pool-block">
          <h3>Dynamic pools &amp; door locks</h3>
          ${
            rows
              ? `<table class="pool-table">
                  <thead><tr><th>Pool</th><th>Option</th><th>IDs</th><th>Notes</th></tr></thead>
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

    jump.innerHTML = jumpHtml.join("");
    container.innerHTML =
      areaHtml.length > 0
        ? areaHtml.join("")
        : '<section class="box"><p class="say">No locations match the current filter.</p></section>';

    updateHp(tickedCount, visibleCount);
  }

  function updateHp(done, total) {
    const pct = total > 0 ? Math.round((done / total) * 100) : 0;
    document.getElementById("hp-fill").style.width = `${pct}%`;
    document.getElementById("hp-count").textContent = `${done} / ${total}`;
  }

  function wireEvents() {
    document.querySelectorAll('input[name="route"]').forEach((el) => {
      el.addEventListener("change", () => {
        state.route = el.value;
        render();
      });
    });

    const search = document.getElementById("search");
    search.addEventListener("input", () => {
      state.query = search.value.trim().toLowerCase();
      render();
    });

    const bonus = document.getElementById("show-bonus");
    bonus.addEventListener("change", () => {
      state.showBonus = bonus.checked;
      render();
    });

    const pools = document.getElementById("show-pools");
    pools.addEventListener("change", () => {
      state.showPools = pools.checked;
      render();
    });

    document.getElementById("areas-container").addEventListener("change", (ev) => {
      const target = ev.target;
      if (!(target instanceof HTMLInputElement) || !target.dataset.locId) return;
      const id = Number(target.dataset.locId);
      if (target.checked) ticks.add(id);
      else ticks.delete(id);
      saveTicks();

      const inputs = document.querySelectorAll('#areas-container input[data-loc-id]');
      let done = 0;
      inputs.forEach((inp) => {
        if (inp.checked) done++;
      });
      updateHp(done, inputs.length);
    });

    document.getElementById("clear-ticks").addEventListener("click", () => {
      ticks.clear();
      saveTicks();
      render();
    });
  }

  async function init() {
    wireEvents();
    try {
      const resp = await fetch("./locations-data.json");
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      DATA = await resp.json();
      render();
    } catch (err) {
      document.getElementById("areas-container").innerHTML = `<section class="box"><p class="say">Could not load location data (${esc(err.message)}).</p></section>`;
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
