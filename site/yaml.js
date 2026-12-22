// Undertale Decrypted YAML generator. The options, groups, route conditions and presets come
// from yaml-schema.json, exported from the world by tools/export_yaml_schema.py.
(() => {
  "use strict";
  const STORE = "undertale-decrypted-yaml-v1";
  const $ = id => document.getElementById(id);
  const soul = '<svg class="soul" aria-hidden="true"><use href="#soul"/></svg>';
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  let schema = null;
  let state = { name: "", description: "", mode: "compact", values: {}, extra: {}, extraTop: {} };

  const load = () => { try { return JSON.parse(localStorage.getItem(STORE)) || null; } catch { return null; } };
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(state)); } catch { /* private mode */ } };

  const opt = key => schema.options[key];
  const value = key => (key in state.values ? state.values[key] : opt(key).default);
  const same = (a, b) => JSON.stringify(Array.isArray(a) ? [...a].sort() : a) === JSON.stringify(Array.isArray(b) ? [...b].sort() : b);
  const changed = key => key in state.values && !same(state.values[key], opt(key).default);

  function setValue(key, v) {
    if (same(v, opt(key).default)) delete state.values[key];
    else state.values[key] = v;
  }

  function active(key) {
    const when = opt(key).when || [];
    return when.filter(c => !c.values.some(v => same(v, value(c.option))));
  }

  function describeUnmet(unmet) {
    return unmet.map(c => {
      const o = opt(c.option);
      if (o.kind === "toggle") return `${o.displayName} on`;
      const labels = c.values.map(v => (o.choices || []).find(ch => ch.value === v)?.label || v);
      return `${o.displayName}: ${labels.join(" or ")}`;
    }).join(", and ");
  }

  // ---------- rendering ----------
  function control(o) {
    const id = `o-${o.key}`;
    if (o.kind === "toggle") {
      return `<label class="toggle"><input type="checkbox" id="${id}" data-key="${o.key}"><span class="tick">${soul}</span><span class="state"></span></label>`;
    }
    if (o.kind === "choice") {
      return `<select id="${id}" data-key="${o.key}" aria-label="${esc(o.displayName)}">${o.choices.map(c => `<option value="${esc(c.value)}">${esc(c.label)}</option>`).join("")}</select>`;
    }
    if (o.kind === "range") {
      const specials = o.specialValues ? `<div class="specials">${Object.entries(o.specialValues).map(([n, v]) => `<button type="button" data-key="${o.key}" data-special="${v}">${esc(n)}</button>`).join("")}</div>` : "";
      return `<div class="range"><input type="range" id="${id}" data-key="${o.key}" min="${o.min}" max="${o.max}" aria-label="${esc(o.displayName)}"><input type="number" data-key="${o.key}" data-num min="${o.min}" max="${o.max}" aria-label="${esc(o.displayName)} value"></div>${specials}`;
    }
    if (o.kind === "set") {
      const long = o.validKeys.length > 12;
      const tools = long ? `<div class="set-tools"><input type="search" placeholder="Filter" data-filter="${o.key}" aria-label="Filter ${esc(o.displayName)}"><small data-setcount="${o.key}"></small></div>` : "";
      return `${tools}<div class="set${long ? " long" : ""}" id="${id}">${o.validKeys.map(k => `<label class="toggle" data-item="${esc(k.toLowerCase())}"><input type="checkbox" data-key="${o.key}" data-member="${esc(k)}"><span class="tick">${soul}</span><span>${esc(k)}</span></label>`).join("")}</div>`;
    }
    return "";
  }

  function renderForm() {
    $("options").innerHTML = schema.groups.map(g => `
      <details class="box group" data-group="${g.id}" ${g.startCollapsed ? "" : "open"}>
        <summary>${esc(g.name)}<span class="count" data-count="${g.id}"></span></summary>
        ${g.options.map(key => {
          const o = opt(key);
          return `<div class="opt" data-opt="${key}">
            <div class="name"><b>${esc(o.displayName)}</b><code>${key}</code></div>
            <div class="desc">${esc(o.description)}</div>
            <div class="ctl">${control(o)}</div>
            <div class="why" hidden></div>
          </div>`;
        }).join("")}
      </details>`).join("");
    $("presets").innerHTML = schema.presets.map(p => `<button type="button" class="btn" data-preset="${p.id}"><b>${soul} ${esc(p.name)}</b><small>${esc(p.description)}</small></button>`).join("");
  }

  // `typing` is the number field being typed in: rewriting it would turn "50" into "200" when the minimum is 20.
  function syncForm(typing = null) {
    for (const key of Object.keys(schema.options)) {
      const o = opt(key), v = value(key);
      const row = document.querySelector(`[data-opt="${key}"]`);
      if (o.kind === "toggle") {
        const box = $(`o-${key}`);
        box.checked = !!v;
        row.querySelector(".state").textContent = v ? "On" : "Off";
      } else if (o.kind === "choice") {
        $(`o-${key}`).value = v;
      } else if (o.kind === "range") {
        row.querySelectorAll("input").forEach(i => { if (i !== typing) i.value = v; });
      } else if (o.kind === "set") {
        const picked = new Set(v);
        row.querySelectorAll("input[data-member]").forEach(i => { i.checked = picked.has(i.dataset.member); });
        const counter = row.querySelector("[data-setcount]");
        if (counter) counter.textContent = `${v.length} picked`;
      }
      row.classList.toggle("changed", changed(key));
      const unmet = active(key);
      row.classList.toggle("inactive", unmet.length > 0);
      const why = row.querySelector(".why");
      why.hidden = unmet.length === 0;
      why.textContent = unmet.length ? `No effect unless ${describeUnmet(unmet)}.` : "";
    }
    for (const g of schema.groups) {
      const n = g.options.filter(changed).length;
      document.querySelector(`[data-count="${g.id}"]`).textContent = n ? `${n} changed` : "";
    }
    $("slot-name").value = state.name;
    $("slot-desc").value = state.description;
    document.querySelectorAll('input[name="mode"]').forEach(i => { i.checked = i.value === state.mode; });
    document.querySelectorAll("[data-preset]").forEach(b => b.setAttribute("aria-pressed", String(matchesPreset(b.dataset.preset))));
    renderOutput();
  }

  function matchesPreset(id) {
    const p = schema.presets.find(x => x.id === id);
    const keys = new Set([...Object.keys(p.values), ...Object.keys(state.values)]);
    return [...keys].every(k => same(value(k), k in p.values ? p.values[k] : opt(k).default));
  }

  // ---------- validation ----------
  function issues() {
    const out = [];
    const name = state.name.trim();
    if (!name) out.push({ level: "error", text: "Give your slot a name." });
    else if (name.length > 16) out.push({ level: "error", text: "Slot names can be 16 characters at most." });
    else if (/[{}]/.test(name.replace(/\{(player|PLAYER|number|NUMBER)\}/g, ""))) out.push({ level: "error", text: "Braces in a name only work as {player} or {number} placeholders." });
    const both = value("mandatory_door_locks").filter(d => value("excluded_door_locks").includes(d));
    if (both.length) out.push({ level: "error", text: `${both.length} door(s) are both mandatory and excluded.`, fix: "Keep them mandatory", apply: () => setValue("excluded_door_locks", value("excluded_door_locks").filter(d => !both.includes(d))) });
    // Doors in rooms a single-route goal never opens cannot be locked (er_data.py).
    const doorCap = { neutral: 213, genocide: 201 }[value("route_required")];
    if (doorCap && value("door_locks") > doorCap) out.push({ level: "warn", text: `Only ${doorCap} doors can be locked with this route.`, fix: `Set ${doorCap}`, apply: () => setValue("door_locks", doorCap) });
    if (value("spare_sanity") !== "off" && !active("spare_sanity_max").length && value("spare_sanity_max") > 25) out.push({ level: "warn", text: `Spare Sanity with ${value("spare_sanity_max")} spares per area adds up to ${value("spare_sanity_max") * 4} spare checks.` });
    if (value("no_equips") && (value("prog_weapons") || value("prog_armor"))) out.push({ level: "warn", text: "No Equippables removes weapons and armor, so the progressive settings do nothing." });
    if (value("route_required") === "genocide" && value("rando_shoot")) out.push({ level: "warn", text: "Yellow SOUL shooting is forced off when Genocide is the only goal." });
    if (value("entrance_rando") && (value("door_locks") > 0 || value("mandatory_door_locks").length > 0)) {
      out.push({
        level: "warn",
        text: "Door Locks are forced off while Entrance Rando is enabled.",
        fix: "Clear door locks",
        apply: () => { setValue("door_locks", 0); setValue("mandatory_door_locks", []); }
      });
    }
    const traps = ["love_reduction_traps", "max_hp_reduction_traps", "atk_reduction_traps", "def_reduction_traps"].reduce((n, k) => n + (active(k).length ? 0 : value(k)), 0);
    if (traps > 20) out.push({ level: "warn", text: `${traps} stat traps: high values move many items into the Hub shop.` });
    if (value("procedural_spell_amount") > 0) out.push({ level: "warn", text: "Procedural spells are an early feature upstream and may be unstable." });
    return out;
  }

  // ---------- YAML ----------
  const PLAIN = /^[A-Za-z0-9_][A-Za-z0-9_ .\-]*$/;
  const quote = s => {
    s = String(s);
    if (PLAIN.test(s) && !/^(true|false|yes|no|on|off|null|\d.*)$/i.test(s) && !/[ .]$/.test(s)) return s;
    return `'${s.replace(/'/g, "''")}'`;
  };
  const scalar = (o, v) => (o && o.kind === "toggle" ? (v ? "true" : "false") : typeof v === "number" ? String(v) : quote(v));

  function dumpExtra(v, indent) {
    if (typeof jsyaml === "undefined") return " " + JSON.stringify(v);
    const text = jsyaml.dump(v, { lineWidth: -1 }).trimEnd();
    if (v === null || typeof v !== "object") return " " + text;
    return "\n" + text.split("\n").map(l => " ".repeat(indent) + l).join("\n");
  }

  function buildYaml() {
    const game = schema.game;
    const lines = [];
    lines.push(`name: ${quote(state.name.trim() || "Frisk")}`);
    if (state.description.trim()) lines.push(`description: ${quote(state.description.trim())}`);
    lines.push(`game: ${quote(game)}`);
    lines.push("requires:", "  version: 0.6.8");
    for (const [k, v] of Object.entries(state.extraTop)) lines.push(`${quote(k)}:${dumpExtra(v, 2)}`);
    const keys = Object.keys(schema.options).filter(k => state.mode === "full" || changed(k));
    const extraKeys = Object.keys(state.extra);
    if (!keys.length && !extraKeys.length) {
      lines.push(`${quote(game)}: {}`);
      return lines.join("\n") + "\n";
    }
    lines.push(`${quote(game)}:`);
    for (const g of schema.groups) {
      const inGroup = g.options.filter(k => keys.includes(k));
      if (!inGroup.length) continue;
      if (state.mode === "full") lines.push(`  # ${g.name}`);
      for (const k of inGroup) {
        const o = opt(k), v = value(k);
        if (o.kind === "set") {
          if (!v.length) lines.push(`  ${k}: []`);
          else { lines.push(`  ${k}:`); [...v].sort().forEach(m => lines.push(`    - ${quote(m)}`)); }
        } else lines.push(`  ${k}: ${scalar(o, v)}`);
      }
    }
    for (const k of extraKeys) lines.push(`  ${quote(k)}:${dumpExtra(state.extra[k], 4)}`);
    return lines.join("\n") + "\n";
  }

  function highlight(text) {
    return text.split("\n").map(line => {
      const e = esc(line);
      if (/^\s*#/.test(line)) return `<span class="c">${e}</span>`;
      return e.replace(/^(\s*)([^:\s-][^:]*):/, '$1<span class="k">$2</span>:');
    }).join("\n");
  }

  function renderOutput() {
    const list = issues();
    $("issues").innerHTML = list.map((i, n) => `<li class="${i.level}">${esc(i.text)}${i.fix ? `<button type="button" data-fix="${n}">${esc(i.fix)}</button>` : ""}</li>`).join("");
    $("issues").fixes = list;
    $("yaml-out").innerHTML = highlight(buildYaml());
    const bad = list.some(i => i.level === "error");
    $("download").disabled = bad;
    const nameBad = !state.name.trim() || state.name.trim().length > 16;
    $("name-note").classList.toggle("bad", nameBad && state.name !== "");
  }

  // ---------- import ----------
  function coerce(o, raw) {
    if (raw && typeof raw === "object" && !Array.isArray(raw)) {
      // Weighted option: keep the heaviest entry.
      const [best] = Object.entries(raw).sort((a, b) => b[1] - a[1]);
      if (!best) return { value: undefined, note: `${o.key} was empty, kept the default` };
      return { value: coerce(o, best[0]).value, note: `${o.key} had weights; kept "${best[0]}"` };
    }
    if (o.kind === "toggle") {
      const t = String(raw).toLowerCase();
      if (["true", "on", "1", "yes"].includes(t)) return { value: true };
      if (["false", "off", "0", "no"].includes(t)) return { value: false };
    } else if (o.kind === "choice") {
      const t = String(raw).toLowerCase();
      if (o.choices.some(c => c.value === t)) return { value: t };
      if (o.aliases && o.aliases[t]) return { value: o.aliases[t] };
      const byNumber = o.choices[Number(raw)];
      if (typeof raw === "number" && byNumber) return { value: byNumber.value };
    } else if (o.kind === "range") {
      const t = String(raw).toLowerCase();
      if (o.specialValues && t in o.specialValues) return { value: o.specialValues[t] };
      const n = Number(raw);
      if (Number.isFinite(n)) return { value: Math.min(o.max, Math.max(o.min, Math.round(n))), note: n < o.min || n > o.max ? `${o.key} clamped to ${o.min}–${o.max}` : null };
    } else if (o.kind === "set") {
      const list = Array.isArray(raw) ? raw : [];
      const ok = list.map(String).filter(x => o.validKeys.includes(x));
      return { value: ok, note: ok.length < list.length ? `${o.key}: dropped ${list.length - ok.length} unknown entr${list.length - ok.length === 1 ? "y" : "ies"}` : null };
    }
    return { value: undefined, note: `${o.key}: "${raw}" is not valid, kept the default` };
  }

  function importYaml(text) {
    if (typeof jsyaml === "undefined") throw new Error("The YAML reader did not load. Check your connection and reload.");
    const docs = jsyaml.loadAll(text).filter(Boolean);
    const doc = docs[0];
    if (!doc || typeof doc !== "object") throw new Error("This file is not a player YAML.");
    let section = doc[schema.game];
    let fromCore = false;
    if (!section && doc.Undertale) { section = doc.Undertale; fromCore = true; }
    if (section === undefined) throw new Error(`No "${schema.game}" section in this YAML.`);
    section = section || {};
    const next = { name: String(doc.name ?? ""), description: String(doc.description ?? ""), mode: state.mode, values: {}, extra: {}, extraTop: {} };
    for (const [k, v] of Object.entries(doc)) {
      if (!["name", "description", "game", "requires", schema.game, "Undertale"].includes(k)) next.extraTop[k] = v;
    }
    const notes = docs.length > 1 ? [`The file has ${docs.length} players; only the first was read`] : [];
    for (const [k, raw] of Object.entries(section)) {
      const o = schema.options[k];
      if (!o) { next.extra[k] = raw; continue; }
      const { value: v, note } = coerce(o, raw);
      if (note) notes.push(note);
      if (v !== undefined && !same(v, o.default)) next.values[k] = v;
    }
    state = next;
    save(); syncForm();
    const kept = Object.keys(next.extra).length;
    status([fromCore ? "Converted from the old core Undertale world" : "Imported", kept ? `${kept} other setting(s) kept as written` : "", ...notes].filter(Boolean).join(". ") + ".");
  }

  function status(text) { $("status").textContent = text; }

  // ---------- events ----------
  function onInput(e) {
    const t = e.target;
    if (t.id === "slot-name") { state.name = t.value; save(); renderOutput(); return; }
    if (t.id === "slot-desc") { state.description = t.value; save(); renderOutput(); return; }
    if (t.name === "mode") { state.mode = t.value; save(); renderOutput(); return; }
    if (t.dataset.filter) {
      const q = t.value.trim().toLowerCase();
      document.querySelectorAll(`#o-${t.dataset.filter} [data-item]`).forEach(l => { l.hidden = q && !l.dataset.item.includes(q); });
      return;
    }
    const key = t.dataset.key;
    if (!key) return;
    const o = opt(key);
    const typing = e.type === "input" && t.type === "number" ? t : null;
    if (o.kind === "toggle") setValue(key, t.checked);
    else if (o.kind === "choice") setValue(key, t.value);
    else if (o.kind === "range") {
      if (t.value === "") { if (!typing) syncForm(); return; }
      const n = Math.min(o.max, Math.max(o.min, Math.round(Number(t.value))));
      if (!Number.isFinite(n)) return;
      setValue(key, n);
    } else if (o.kind === "set") {
      const cur = new Set(value(key));
      t.checked ? cur.add(t.dataset.member) : cur.delete(t.dataset.member);
      setValue(key, [...cur].sort());
    }
    save(); syncForm(typing);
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

  function bind() {
    document.addEventListener("input", onInput);
    document.addEventListener("change", e => { if (e.target.type === "number") onInput(e); });
    document.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.special !== undefined) { setValue(b.dataset.key, Number(b.dataset.special)); save(); syncForm(); }
      else if (b.dataset.preset) {
        const p = schema.presets.find(x => x.id === b.dataset.preset);
        state.values = {};
        for (const [k, v] of Object.entries(p.values)) setValue(k, v);
        save(); syncForm(); status(`Preset: ${p.name}.`);
      } else if (b.dataset.fix !== undefined) {
        $("issues").fixes[Number(b.dataset.fix)].apply(); save(); syncForm();
      }
    });
    $("download").addEventListener("click", () => {
      const blob = new Blob([buildYaml()], { type: "text/yaml" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${(state.name.trim() || "Frisk").replace(/[^\w.-]+/g, "_")}_Undertale.yaml`;
      document.body.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      status("Downloaded. Send this file to your host, or put it in Archipelago's Players folder if you host.");
    });
    $("copy").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(buildYaml()); status("Copied to the clipboard."); }
      catch { status("Copy failed: select the text and copy it by hand."); }
    });
    confirmClick($("reset"), () => {
      state = { name: "", description: "", mode: state.mode, values: {}, extra: {}, extraTop: {} };
      save(); syncForm(); status("Everything is back to the defaults.");
    });
    $("import").addEventListener("change", async e => {
      const file = e.target.files[0];
      e.target.value = "";
      if (!file) return;
      try { importYaml(await file.text()); } catch (err) { status(`Import failed: ${err.message}`); }
    });
  }

  async function init() {
    const preview = new URLSearchParams(location.search).get("preview") === "1";
    try {
      const readJson = async path => {
        const res = await fetch(path, { cache: "no-cache" });
        if (!res.ok) throw new Error(`Could not load ${path}`);
        return res.json();
      };
      const [options, world] = await Promise.all([
        readJson("./yaml-schema.json"),
        readJson("./world.json").catch(() => ({})),
      ]);
      schema = options;
      if (!preview) {
        const version = world.release || "0.0.0";
        const versionOrder = new Intl.Collator("en", { numeric: true });
        for (const [key, option] of Object.entries(schema.options)) {
          if (option.sinceRelease && versionOrder.compare(option.sinceRelease, version) > 0) delete schema.options[key];
        }
        for (const group of schema.groups) group.options = group.options.filter(key => key in schema.options);
        schema.groups = schema.groups.filter(group => group.options.length > 0);
        schema.presets = schema.presets.filter(p => Object.keys(p.values).every(key => key in schema.options));
      }
    } catch {
      $("world-line").textContent = "Could not load the option list. Reload the page.";
      return;
    }
    $("world-line").textContent = `${preview ? "Development preview" : "World"}: ${schema.game} ${schema.worldVersion} · ${Object.keys(schema.options).length} options · needs Archipelago 0.6.8 or newer.`;
    const saved = load();
    if (saved) {
      state = Object.assign(state, saved);
      // Values saved by an older version of the page may no longer fit the options.
      for (const [k, raw] of Object.entries(state.values)) {
        const v = schema.options[k] ? coerce(schema.options[k], raw).value : undefined;
        if (v === undefined) delete state.values[k];
        else setValue(k, v);
      }
    }
    renderForm();
    bind();
    syncForm();
  }

  init();
})();
