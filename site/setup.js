// Setup decision tree and checklist. Answers and ticks stay in localStorage.
(() => {
  "use strict";
  const KEY = "undertale-decrypted-setup-v1";
  const $ = id => document.getElementById(id);
  const QUESTIONS = ["role", "room", "os", "fresh"];
  const AP = "https://github.com/ArchipelagoMW/Archipelago/releases/latest";
  const STEAM_DIR = "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Undertale";

  // Filled from world.json. apworld stays null until our first release.
  let world = { game: "Undertale Beta", archipelago: "0.6.8", release: null, apworld: null };
  const apworldLink = () => world.apworld
    ? `<a href="${world.apworld}">undertale_beta.apworld</a> (release ${world.release})`
    : `<code>undertale_beta.apworld</code> <span class="tag opt">Not released yet</span>`;

  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } };
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* private mode */ } };
  let state = Object.assign({ role: null, room: null, os: null, fresh: null, done: {} }, load());

  const cmd = text => `<span class="cmdrow"><pre class="cmd">${text.replace(/&/g, "&amp;").replace(/</g, "&lt;")}</pre><button type="button" class="copy" data-copy="${text.replace(/&/g, "&amp;").replace(/"/g, "&quot;")}">COPY</button></span>`;

  // Which questions apply, given the answers so far.
  function visible() {
    const q = ["role"];
    if (!state.role) return q;
    if (state.role !== "join") q.push("room");
    if (state.role !== "join" && !state.room) return q;
    q.push("os");
    if (!state.os) return q;
    q.push("fresh");
    return q;
  }
  const complete = () => visible().every(q => state[q]) && visible().includes("fresh");

  function steps() {
    if (!complete()) return [];
    const { role, room, os, fresh } = state;
    const linux = os === "linux";
    const hosting = role !== "join";
    const list = [];
    const add = (id, title, body, tag) => list.push({ id, title, body, tag });

    if (fresh === "new") {
      add("game", "Get the Windows version of UNDERTALE",
        linux
          ? `<p>Install UNDERTALE on Steam, then right-click it: <b>Properties → Compatibility → Force the use of a specific Steam Play compatibility tool</b>. Steam downloads the Windows version, which is the only one the patch supports. If Play is greyed out, turn on <b>Settings → Compatibility → Enable Steam Play for all other titles</b>.</p>`
          : `<p>Install UNDERTALE from <a href="https://store.steampowered.com/app/391540">Steam</a>. The patch is made for the current Steam version.</p>`);
      add("clean", "Start from untouched game files",
        `<p>If you ever modded UNDERTALE, verify it first: in Steam, right-click UNDERTALE → <b>Properties → Installed Files → Verify integrity of game files</b>. The game folder must contain only files: delete any folder inside it.</p>`);
      add("ap", `Install Archipelago ${world.archipelago} or newer`,
        `<p>Download Archipelago from <a href="${AP}">its releases page</a>${linux ? " (the AppImage works)" : " (the Windows installer, <code>Setup.Archipelago….exe</code>)"} and install it. Your saves, YAMLs and seeds live in its folder, usually <code>${linux ? "~/Archipelago" : "C:\\ProgramData\\Archipelago"}</code>.</p>`);
      add("world", "Add the Undertale Beta world",
        `<p>Download ${apworldLink()} and double-click it, or drag it onto the Archipelago Launcher window. Close and reopen the Launcher: it now lists <b>Undertale Beta Client</b>.</p><p class="muted">Archipelago ${world.archipelago} also has an older world called just "Undertale". Ignore it: everything here uses <b>Undertale Beta</b>.</p>`);
      if (linux) {
        add("patch", "Patch a copy of the game", `<p>The client's automatic patch looks for the native Linux game, so do it by hand for now:</p>
          <p>1. Find the Windows game folder: in Steam, right-click UNDERTALE → <b>Manage → Browse local files</b>.<br>
          2. Copy everything in it into a folder named <code>Undertale</code> in the folder you start Archipelago from.<br>
          3. Open the Launcher, click <b>Undertale Beta Client</b>, and type:</p>${cmd("/patch")}
          <p>4. Point the client at the Proton save folder (replace the start of the path with your Steam library):</p>${cmd("/savepath ~/.steam/steam/steamapps/compatdata/391540/pfx/drive_c/users/steamuser/AppData/Local/UNDERTALEAP")}
          <p class="muted">Run the patched <code>UNDERTALE.exe</code> from that <code>Undertale</code> folder with Proton or Wine. Fixing automatic patching on Linux is on the roadmap.</p>`, "Experimental");
      } else {
        add("patch", "Patch a copy of the game", `<p>Open Archipelago Launcher and click <b>Undertale Beta Client</b>. In the box at the bottom of the client, type:</p>${cmd(`/auto_patch ${STEAM_DIR}`)}
          <p>Use your own path if Steam installed the game elsewhere (Steam → right-click UNDERTALE → <b>Manage → Browse local files</b>). The client copies the game into an <code>Undertale</code> folder inside the Archipelago folder and patches that copy. Your Steam install and your normal saves are not changed.</p>`);
      }
    } else {
      add("update", "Check for updates",
        `<p>${world.release ? `The current world is <b>${world.release}</b> for` : "The world needs"} Archipelago ${world.archipelago} or newer. If a newer ${apworldLink()} is out, install it and restart the Launcher.</p>
         <p>After updating the world <em>or</em> Archipelago, patch again: ${linux ? "copy the game in again and run <code>/patch</code>" : `type <code>/auto_patch</code> with your game folder in the Undertale Beta Client`}. Everyone in a room should use the same world release.</p>`);
    }

    add("yaml", "Make your YAML",
      hosting
        ? `<p>Open the <a href="./yaml.html">YAML generator</a>, pick a preset, set your slot name and download the <code>.yaml</code>.</p>`
        : `<p>Open the <a href="./yaml.html">YAML generator</a>, pick a preset, set your slot name and download the <code>.yaml</code>. Send that file to your host. They generate the seed and send you back a room address and your slot name.</p>`);

    if (hosting) {
      add("players", role === "solo" ? "Put your YAML in the Players folder" : "Collect every YAML in the Players folder",
        `<p>In Archipelago Launcher click <b>Browse Files</b> and open <code>Players</code>. ${role === "solo" ? "Put your YAML there" : "Put your YAML and every player's YAML there, one file per player, each with a different name"}.</p><p><b>Every</b> <code>.yaml</code> in <code>Players</code> becomes a slot: move old files into another folder first.</p>`);
      add("generate", "Generate the seed",
        `<p>In the Launcher click <b>Generate</b>. A console runs and closes. The seed is a file named like <code>AP_12345678901234567890.zip</code> in the <code>output</code> folder. Do not unzip it.</p><p class="muted">If the window closes on an error, run <code>ArchipelagoGenerate.exe</code> from the Archipelago folder to read it. See <a href="#help">Help</a>.</p>`);
      if (room === "web") {
        add("room", "Open the room on archipelago.gg",
          `<p>Upload the <code>AP_….zip</code> at <a href="https://archipelago.gg/uploads">archipelago.gg/uploads</a> and click <b>Create New Room</b>. The room page shows an address such as <code>archipelago.gg:38281</code>. ${role === "host" ? "Send it to every player with their slot name." : "Keep that page: you connect with that address."}</p><p class="muted">The port changes if the room sleeps and wakes up. Check the room page when you come back.</p>`);
      } else if (room === "local") {
        add("room", "Host the room on this PC",
          `<p>In the Launcher click <b>Host</b> and pick the <code>AP_….zip</code>. A server window opens: keep it open while anyone plays. Connect with <code>localhost:38281</code> (the port is printed in the window).</p>${role === "host" ? `<p class="muted">Players on your local network use this PC's address instead of <code>localhost</code>.</p>` : ""}`);
      } else {
        add("room", "Host the room for other players",
          `<p>Start <b>Archipelago Server</b> with the <code>AP_….zip</code> on the machine that stays online. Forward TCP port <code>38281</code> on your router (or the port you chose) and allow it in the firewall. Give players your public address and port, their slot names, and the password if you set one.</p>`);
      }
    }

    add("launch", "Start the client, then the game",
      `<p>Open the Launcher and click <b>Undertale Beta Client</b>. Then start <b>the patched game</b>, ${linux ? "<code>UNDERTALE.exe</code> in your <code>Undertale</code> copy, with Proton or Wine" : "<code>UNDERTALEAP.exe</code> in the <code>Undertale</code> folder inside the Archipelago folder"}. Do not use Steam's Play button: that is the unpatched game.</p><p class="muted">Keep the client open the whole time. The game and the client exchange items through the save folder.</p>`);
    const address = !hosting ? "the address your host sent" : room === "web" ? "the room address, for example <code>archipelago.gg:38281</code>" : room === "local" ? "<code>localhost:38281</code>" : "your server's address and port";
    add("connect", "Connect to the room",
      `<p>In the client's top box, type ${address} and press <b>Connect</b>. When it asks, type your slot name in the bottom box${hosting && role === "solo" ? "" : ", and the room password if there is one"}. The client says when you have joined.</p><p>In game, start a new file. You begin in the flower room hub with the Cell: read <a href="#play">what is different</a>.</p>`);
    add("play", "Play, and keep it tidy",
      `<p>Your progress is saved in the game and on the server. To continue later, open the client, connect to the same room and slot, and load the same file.</p><p class="muted">Optional: <code>/deathlink</code> in the client links deaths with other DeathLink players. Report bugs on <a href="https://github.com/Decryptu/undertale-decrypted/issues">GitHub</a> with the client log.</p>`,
      null);
    return list;
  }

  function render() {
    const show = visible();
    document.querySelectorAll(".question").forEach(f => {
      const q = f.dataset.q;
      f.hidden = !show.includes(q);
      f.querySelectorAll("input").forEach(i => { i.checked = state[q] === i.value; });
    });
    document.querySelectorAll("[data-only]").forEach(el => { el.hidden = el.dataset.only !== state.role; });
    const list = steps();
    $("hint").hidden = list.length > 0;
    $("steps").innerHTML = list.map(s => `<li><label><input type="checkbox" data-id="${s.id}" ${state.done[s.id] ? "checked" : ""}><span class="tick"><svg class="soul"><use href="#soul"/></svg></span><span class="body"><b class="title">${s.title}${s.tag ? `<span class="tag">${s.tag}</span>` : ""}</b><span>${s.body}</span></span></label></li>`).join("");
    const n = list.filter(s => state.done[s.id]).length;
    $("count").textContent = `${n} / ${list.length}`;
    $("fill").style.width = list.length ? `${(n / list.length) * 100}%` : "0";
  }

  document.addEventListener("change", e => {
    const t = e.target;
    if (QUESTIONS.includes(t.name)) {
      state[t.name] = t.value;
      // Changing an earlier answer clears the answers that depended on it.
      if (t.name === "role") {
        if (t.value === "join") state.room = null;
        else if (state.room === "self" && t.value !== "host") state.room = null;
      }
    } else if (t.dataset.id) state.done[t.dataset.id] = t.checked;
    else return;
    save(); render();
  });
  document.addEventListener("click", async e => {
    const b = e.target.closest("[data-copy]");
    if (!b) return;
    e.preventDefault();
    try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "COPIED"; }
    catch { b.textContent = "SELECT IT"; }
    setTimeout(() => { b.textContent = "COPY"; }, 1500);
  });
  $("reset").addEventListener("click", () => { state = { role: null, room: null, os: null, fresh: null, done: {} }; save(); render(); });

  fetch("./world.json", { cache: "no-cache" }).then(r => r.json()).then(w => {
    world = Object.assign(world, w);
    const dl = $("dl-world");
    if (dl && world.apworld) { dl.href = world.apworld; dl.removeAttribute("aria-disabled"); dl.lastChild.textContent = "Get the world"; }
    const line = $("status-line");
    if (line) line.textContent = world.release
      ? `World ${world.game} ${world.release}, for Archipelago ${world.archipelago} or newer, on Windows.`
      : `No release yet. The first Undertale Decrypted release will be linked here.`;
    render();
  }).catch(() => {});
  render();
})();
