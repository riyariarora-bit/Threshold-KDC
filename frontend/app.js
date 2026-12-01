const DEFAULT_TOKENS = {
  1: "token-sub-a",
  2: "token-sub-b",
  3: "token-sub-c",
  4: "token-sub-d",
  5: "token-sub-e",
};

const state = {
  initialized: false,
  controllers: [],
  tokens: { ...DEFAULT_TOKENS },
  auditLogs: [],
  math: { p: 97, a1: 19, a2: 37, selected: new Set([1, 2, 3]) },
};

const $ = (id) => document.getElementById(id);

function showBanner(message, type = "ok") {
  const banner = $("banner");
  $("banner-text").textContent = message;
  banner.className = `banner ${type}`;
}

function hideBanner() {
  $("banner").className = "banner hidden";
}

async function apiFetch(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  let data = null;
  try {
    data = await res.json();
  } catch {
    data = null;
  }
  if (!res.ok) {
    const detail = data?.detail || `HTTP ${res.status}`;
    throw new Error(detail);
  }
  return data;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function loadAll() {
  await Promise.all([loadStatus(), loadKeyInfo(), loadAuditLogs()]);
}

async function loadStatus() {
  try {
    const data = await apiFetch("/system/status");
    state.initialized = true;
    state.controllers = data.controllers;
    renderStatus(data);
  } catch {
    state.initialized = false;
    state.controllers = [];
    renderUninitialized();
  }
}

async function loadKeyInfo() {
  try {
    const key = await apiFetch("/system/key-info");
    $("kpi-version").textContent = `v${key.version}`;
    const badge = $("kpi-key-status");
    badge.textContent = key.status;
    badge.className = `badge ${key.status === "ACTIVE" ? "badge-ok" : "badge-muted"}`;
    const created = key.created_at ? key.created_at.replace("T", " ").slice(0, 19) : "";
    $("kpi-created").textContent = `Created: ${created} · Threshold ${key.threshold}-of-${key.total_shares}`;
  } catch {
    $("kpi-version").textContent = "—";
    $("kpi-key-status").textContent = "NO KEY";
    $("kpi-key-status").className = "badge badge-muted";
    $("kpi-created").textContent = "No active key in database";
  }
}

async function loadAuditLogs() {
  try {
    const logs = await apiFetch("/system/audit-logs?limit=40");
    state.auditLogs = logs;
    renderAuditLogs();
  } catch (err) {
    $("audit-list").innerHTML = `<div class="empty-state">Unable to load audit logs: ${escapeHtml(err.message)}</div>`;
  }
}

function renderUninitialized() {
  $("global-status-pill").textContent = "Uninitialized";
  $("global-status-pill").className = "pill pill-muted";
  $("btn-init").disabled = false;
  $("btn-rotate").disabled = true;
  $("btn-reconstruct").disabled = true;
  $("kpi-online").textContent = "0 / 5";
  $("kpi-threshold-badge").textContent = "NOT READY";
  $("kpi-threshold-badge").className = "badge badge-warn";
  $("threshold-bar").style.width = "0%";
  $("svg-kdc-sub").textContent = "Uninitialized";
  renderTopology([]);
  $("controllers-grid").innerHTML = `
    <div class="empty-state">
      KDC is not initialized in server memory yet. Click <strong>Initialize KDC</strong> or <strong>Run Simulation</strong>.
    </div>`;
}

function renderStatus(data) {
  const { controllers, online_count, total } = data;
  const ready = online_count >= 3;

  $("global-status-pill").textContent = ready ? "Threshold Ready" : "Below Threshold";
  $("global-status-pill").className = `pill ${ready ? "pill-ok" : "pill-err"}`;
  $("btn-init").disabled = true;
  $("btn-rotate").disabled = false;
  $("btn-reconstruct").disabled = false;

  $("kpi-online").textContent = `${online_count} / ${total}`;
  $("kpi-threshold-badge").textContent = ready ? "RECONSTRUCTION READY" : "BLOCKED (< 3)";
  $("kpi-threshold-badge").className = `badge ${ready ? "badge-ok" : "badge-err"}`;
  $("threshold-bar").style.width = `${Math.round((online_count / Math.max(total, 1)) * 100)}%`;
  $("svg-kdc-sub").textContent = `${online_count}/${total} Substations Online`;

  renderTopology(controllers);
  renderControllers(controllers);
}

function renderTopology(controllers) {
  const edgesEl = $("topology-edges");
  const packetsEl = $("topology-packets");
  const nodesEl = $("topology-nodes");
  if (!controllers.length) {
    edgesEl.innerHTML = "";
    packetsEl.innerHTML = "";
    nodesEl.innerHTML = "";
    return;
  }

  const count = controllers.length;
  const spacing = 760 / (count + 1);
  let edgesHtml = "";
  let packetsHtml = "";
  let nodesHtml = "";

  controllers.forEach((c, idx) => {
    const cx = Math.round(spacing * (idx + 1));
    const cy = 176;
    const statusClass = !c.is_online ? "offline" : c.is_tampered ? "tampered" : "online";
    const statusLabel = !c.is_online ? "OFFLINE" : c.is_tampered ? "TAMPERED" : "SHARE OK";
    const pathId = `kdc-edge-${c.controller_id}`;
    const d = `M ${cx} 145 C ${cx} 102, 380 112, 380 73`;

    edgesHtml += `
      <path d="${d}" class="edge-glow ${statusClass}" />
      <path id="${pathId}" d="${d}" class="edge-line ${statusClass}" />`;

    if (c.is_online && !c.is_tampered) {
      const dur = (1.6 + idx * 0.18).toFixed(2);
      const begin = (idx * 0.3).toFixed(2);
      packetsHtml += `
        <circle r="4" class="packet-dot online">
          <animateMotion dur="${dur}s" begin="${begin}s" repeatCount="indefinite" rotate="auto">
            <mpath href="#${pathId}" />
          </animateMotion>
        </circle>
        <circle r="2.5" class="packet-dot online" opacity="0.65">
          <animateMotion dur="${dur}s" begin="${(Number(begin) + Number(dur) / 2).toFixed(2)}s" repeatCount="indefinite" rotate="auto">
            <mpath href="#${pathId}" />
          </animateMotion>
        </circle>`;
    } else if (c.is_online && c.is_tampered) {
      const midX = Math.round((cx + 380) / 2);
      const midY = 109;
      packetsHtml += `
        <circle r="4" class="packet-dot tampered">
          <animateMotion dur="1.1s" repeatCount="indefinite" keyPoints="0;0.48;0.42;0" keyTimes="0;0.45;0.6;1" calcMode="linear">
            <mpath href="#${pathId}" />
          </animateMotion>
        </circle>
        <g transform="translate(${midX}, ${midY})">
          <circle r="8" fill="#1f1610" stroke="#f59e0b" stroke-width="1.4" />
          <text x="0" y="3.5" text-anchor="middle" fill="#fbbf24" font-size="10" font-weight="700">!</text>
        </g>`;
    }

    const delay = (idx * 0.35).toFixed(2);
    nodesHtml += `
      <g class="node-sub-group" data-node-id="${c.controller_id}" transform="translate(${cx}, ${cy})">
        <rect x="-66" y="-31" width="132" height="62" rx="10" class="node-ring ${statusClass}" style="animation-delay:${delay}s" />
        <rect x="-64" y="-29" width="128" height="58" rx="9" class="node-sub ${statusClass}" />
        <circle cx="-48" cy="-12" r="4" class="status-beacon ${statusClass}" />
        <text x="4" y="-8" text-anchor="middle" class="svg-title">${escapeHtml(c.name)}</text>
        <text x="0" y="13" text-anchor="middle" class="svg-sub">x=${c.controller_id} · ${statusLabel}</text>
      </g>`;
  });

  edgesEl.innerHTML = edgesHtml;
  packetsEl.innerHTML = packetsHtml;
  nodesEl.innerHTML = nodesHtml;
}

function renderControllers(controllers) {
  const grid = $("controllers-grid");
  grid.innerHTML = controllers
    .map((c, idx) => {
      const id = c.controller_id;
      const tokenVal = state.tokens[id] ?? DEFAULT_TOKENS[id] ?? "";
      const isBadToken = tokenVal !== DEFAULT_TOKENS[id];
      const statusState = !c.is_online ? "offline" : c.is_tampered ? "tampered" : "online";
      const cardClass = [
        "sub-card",
        c.is_online ? "is-online" : "is-offline",
        c.is_tampered ? "is-tampered" : "",
      ].join(" ");

      return `
      <div class="${cardClass}" data-card-id="${id}" style="animation-delay:${(idx * 0.06).toFixed(2)}s">
        <div class="sub-top">
          <div>
            <div class="sub-name-row">
              <span class="live-dot ${statusState}"></span>
              <span class="sub-name">${escapeHtml(c.name)}</span>
            </div>
            <div class="sub-id mono">Controller #${id} · Share (x=${id}, y)</div>
          </div>
          <div class="sub-badges">
            <span class="badge ${c.is_online ? "badge-ok" : "badge-err"}">${c.is_online ? "ONLINE" : "OFFLINE"}</span>
            ${c.is_tampered ? '<span class="badge badge-warn">TAMPERED</span>' : '<span class="badge badge-cyan">VALID</span>'}
          </div>
        </div>

        <div class="share-stream-bar" title="Share link health">
          <div class="share-stream-fill ${statusState}"></div>
        </div>

        <div class="token-row">
          <input
            class="token-input"
            data-token-id="${id}"
            value="${escapeHtml(tokenVal)}"
            aria-label="Authentication token for controller ${id}"
          />
          <button
            class="btn btn-sm ${isBadToken ? "btn-ok-soft" : "btn-warn-soft"}"
            type="button"
            data-action="toggle-token"
            data-id="${id}"
          >${isBadToken ? "Fix Token" : "Bad Token"}</button>
        </div>

        <div class="sub-actions">
          <button
            class="btn btn-sm ${c.is_online ? "btn-danger-soft" : "btn-ok-soft"}"
            type="button"
            data-action="${c.is_online ? "offline" : "online"}"
            data-id="${id}"
          >${c.is_online ? "Take Offline" : "Bring Online"}</button>
          <button
            class="btn btn-sm ${c.is_tampered ? "btn-ok-soft" : "btn-warn-soft"}"
            type="button"
            data-action="${c.is_tampered ? "restore" : "tamper"}"
            data-id="${id}"
          >${c.is_tampered ? "Restore Share" : "Tamper Share"}</button>
        </div>
      </div>`;
    })
    .join("");
}

function renderAuditLogs() {
  const filter = $("audit-filter").value;
  const list = $("audit-list");
  const filtered = filter === "ALL"
    ? state.auditLogs
    : state.auditLogs.filter((item) => item.event_type === filter);

  if (!filtered.length) {
    list.innerHTML = `<div class="empty-state">No matching audit log events.</div>`;
    return;
  }

  list.innerHTML = filtered
    .map((log) => {
      const ev = log.event_type || "";
      let badgeClass = "badge-muted";
      if (ev.includes("MET") || ev.includes("INIT") || ev.includes("ONLINE")) badgeClass = "badge-ok";
      if (ev.includes("TAMPER") || ev.includes("REVOKED")) badgeClass = "badge-warn";
      if (ev.includes("FAILED") || ev.includes("NOT_MET") || ev.includes("OFFLINE")) badgeClass = "badge-err";

      const ts = String(log.timestamp || "").replace("T", " ").slice(0, 19);
      return `
      <div class="audit-item">
        <div class="audit-top">
          <span class="badge ${badgeClass}">${escapeHtml(ev)}</span>
          <span class="audit-meta mono">${escapeHtml(ts)}</span>
        </div>
        <div class="audit-meta mono">Actor: ${escapeHtml(log.actor)}</div>
        <div class="audit-details mono">${escapeHtml(JSON.stringify(log.details))}</div>
      </div>`;
    })
    .join("");
}

async function handleInit(endpoint, label) {
  hideBanner();
  try {
    const res = await apiFetch(endpoint, { method: "POST" });
    showBanner(`${label}: ${res.message}`, "ok");
    await loadAll();
  } catch (err) {
    showBanner(err.message, "err");
  }
}

async function handleControllerAction(action, id) {
  hideBanner();
  if (action === "toggle-token") {
    const isDefault = state.tokens[id] === DEFAULT_TOKENS[id];
    state.tokens[id] = isDefault ? "invalid-token" : DEFAULT_TOKENS[id];
    renderControllers(state.controllers);
    return;
  }

  try {
    const endpoint = `/controllers/${id}/${action}`;
    const options = action === "tamper" ? { method: "POST", body: JSON.stringify({ new_y: 99999 }) } : { method: "POST" };
    await apiFetch(endpoint, options);
    await loadAll();
  } catch (err) {
    showBanner(err.message, "err");
  }
}

async function handleReconstruct() {
  hideBanner();
  const box = $("recon-result");
  const topoWrap = $("topology-wrap");
  topoWrap.classList.add("reconstructing");
  try {
    const res = await apiFetch("/reconstruction/", {
      method: "POST",
      body: JSON.stringify({ tokens: state.tokens }),
    });
    box.className = "recon-result success";
    box.innerHTML = `
      <div class="kpi-row">
        <strong>Master Key Reconstructed Successfully</strong>
        <span class="badge badge-ok">${res.shares_used} Valid Shares Used</span>
      </div>
      <div class="key-box mono">${escapeHtml(res.key_hex)}</div>
    `;
    await loadAuditLogs();
  } catch (err) {
    box.className = "recon-result error";
    box.innerHTML = `
      <div class="kpi-row">
        <strong>Reconstruction Blocked</strong>
        <span class="badge badge-err">THRESHOLD / INTEGRITY CHECK</span>
      </div>
      <div class="audit-details">${escapeHtml(err.message)}</div>
    `;
    await loadAuditLogs();
  } finally {
    setTimeout(() => topoWrap.classList.remove("reconstructing"), 900);
  }
}

async function handleSimulation() {
  hideBanner();
  $("btn-sim").disabled = true;
  $("btn-sim-tab").disabled = true;
  try {
    const res = await apiFetch("/simulation/run-all", { method: "POST" });
    $("sim-console").textContent = res.logs || res.details;
    document.querySelector('.tab-btn[data-tab="simulation"]').click();
    showBanner(res.success ? "Simulation completed and synced with KDC." : res.details, res.success ? "ok" : "err");
    await loadAll();
  } catch (err) {
    showBanner(err.message, "err");
  } finally {
    $("btn-sim").disabled = false;
    $("btn-sim-tab").disabled = false;
  }
}

/* Interactive GF(97) Shamir + EEA Math Playground */
function mod(n, p) {
  return ((n % p) + p) % p;
}

function eeaModInverse(a, p) {
  let oldR = mod(a, p), r = p;
  let oldS = 1, s = 0;
  while (r !== 0) {
    const q = Math.floor(oldR / r);
    [oldR, r] = [r, oldR - q * r];
    [oldS, s] = [s, oldS - q * s];
  }
  return mod(oldS, p);
}

function renderMathPlayground() {
  const p = state.math.p;
  const s = Math.max(0, Math.min(96, Number($("math-secret").value) || 0));
  const { a1, a2, selected } = state.math;

  $("math-poly").innerHTML = `f(x) = ${s} + ${a1}x + ${a2}x² (mod ${p})`;

  const shares = [];
  for (let x = 1; x <= 5; x++) {
    const y = mod(s + a1 * x + a2 * x * x, p);
    shares.push([x, y]);
  }

  $("math-shares").innerHTML = shares
    .map(([x, y]) => {
      const cls = selected.has(x) ? "share-chip selected" : "share-chip";
      return `<button type="button" class="${cls}" data-math-x="${x}">(${x}, ${y})</button>`;
    })
    .join("");

  const chosen = shares.filter(([x]) => selected.has(x));
  if (chosen.length === 0) {
    $("math-result").textContent = "Select shares above to run Lagrange interpolation at x = 0.";
    return;
  }

  let acc = 0;
  for (let i = 0; i < chosen.length; i++) {
    const [xi, yi] = chosen[i];
    let num = 1;
    let den = 1;
    for (let j = 0; j < chosen.length; j++) {
      if (i === j) continue;
      const [xj] = chosen[j];
      num = mod(num * mod(-xj, p), p);
      den = mod(den * mod(xi - xj, p), p);
    }
    const inv = eeaModInverse(den, p);
    acc = mod(acc + mod(yi * mod(num * inv, p), p), p);
  }

  const enough = chosen.length >= 3;
  $("math-result").innerHTML = enough
    ? `<strong>Shares used (${chosen.length} ≥ 3):</strong> Recovered f(0) = <strong>${acc}</strong> (matches secret ${s} ✓)`
    : `<strong>Only ${chosen.length} share(s) selected:</strong> Interpolated f(0) = ${acc} ≠ ${s} (underdetermined — degree-2 curve needs 3 points).`;
}

function wireEvents() {
  $("banner-close").addEventListener("click", hideBanner);
  $("btn-init").addEventListener("click", () => handleInit("/system/init", "KDC Initialized"));
  $("btn-rotate").addEventListener("click", () => handleInit("/system/rotate", "Key Rotated"));
  $("btn-refresh").addEventListener("click", loadAll);
  $("btn-audit-refresh").addEventListener("click", loadAuditLogs);
  $("audit-filter").addEventListener("change", renderAuditLogs);
  $("btn-reconstruct").addEventListener("click", handleReconstruct);
  $("btn-sim").addEventListener("click", handleSimulation);
  $("btn-sim-tab").addEventListener("click", handleSimulation);

  $("btn-tokens-valid").addEventListener("click", () => {
    state.tokens = { ...DEFAULT_TOKENS };
    if (state.controllers.length) renderControllers(state.controllers);
  });

  $("controllers-grid").addEventListener("input", (e) => {
    const id = e.target.dataset.tokenId;
    if (id) state.tokens[Number(id)] = e.target.value;
  });

  $("controllers-grid").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-action]");
    if (!btn) return;
    handleControllerAction(btn.dataset.action, Number(btn.dataset.id));
  });

  const setHighlight = (id, active) => {
    const node = document.querySelector(`.node-sub-group[data-node-id="${id}"]`);
    const card = document.querySelector(`.sub-card[data-card-id="${id}"]`);
    if (node) node.classList.toggle("highlighted", active);
    if (card) card.classList.toggle("highlighted", active);
  };

  $("topology-nodes").addEventListener("mouseover", (e) => {
    const g = e.target.closest(".node-sub-group[data-node-id]");
    if (g) setHighlight(g.dataset.nodeId, true);
  });
  $("topology-nodes").addEventListener("mouseout", (e) => {
    const g = e.target.closest(".node-sub-group[data-node-id]");
    if (g) setHighlight(g.dataset.nodeId, false);
  });
  $("topology-nodes").addEventListener("click", (e) => {
    const g = e.target.closest(".node-sub-group[data-node-id]");
    if (!g) return;
    const card = document.querySelector(`.sub-card[data-card-id="${g.dataset.nodeId}"]`);
    if (card) card.scrollIntoView({ behavior: "smooth", block: "nearest" });
  });
  $("controllers-grid").addEventListener("mouseover", (e) => {
    const card = e.target.closest(".sub-card[data-card-id]");
    if (card) setHighlight(card.dataset.cardId, true);
  });
  $("controllers-grid").addEventListener("mouseout", (e) => {
    const card = e.target.closest(".sub-card[data-card-id]");
    if (card) setHighlight(card.dataset.cardId, false);
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      $(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });

  $("math-secret").addEventListener("input", renderMathPlayground);
  $("btn-math-gen").addEventListener("click", () => {
    state.math.a1 = 1 + Math.floor(Math.random() * 95);
    state.math.a2 = 1 + Math.floor(Math.random() * 95);
    renderMathPlayground();
  });
  $("math-shares").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-math-x]");
    if (!btn) return;
    const x = Number(btn.dataset.mathX);
    if (state.math.selected.has(x)) state.math.selected.delete(x);
    else state.math.selected.add(x);
    renderMathPlayground();
  });
}

function startTopologyCanvas() {
  const canvas = $("topology-canvas");
  const svg = $("topology-svg");
  const wrap = $("topology-wrap");
  if (!canvas || !svg || !wrap) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const ctx = canvas.getContext("2d");
  const particles = [];
  const hexChars = ["0", "1", "A", "F", "7", "C", "9", "E"];

  for (let i = 0; i < 24; i++) {
    particles.push({
      kind: "key",
      angle: Math.random() * Math.PI * 2,
      radius: 28 + Math.random() * 34,
      speed: 0.008 + Math.random() * 0.014,
      yDrift: (Math.random() - 0.5) * 18,
      char: hexChars[i % hexChars.length],
      alpha: 0.25 + Math.random() * 0.5,
    });
  }

  for (let i = 0; i < 45; i++) {
    particles.push({
      kind: "stream",
      slot: i % 5,
      t: Math.random(),
      speed: 0.005 + Math.random() * 0.007,
      jitter: (Math.random() - 0.5) * 14,
      size: 1.4 + Math.random() * 1.8,
      alpha: 0.4 + Math.random() * 0.55,
    });
  }

  function cubicPt(g, t) {
    const u = 1 - t;
    const x = u * u * u * g.sx + 3 * u * u * t * g.c1x + 3 * u * t * t * g.c2x + t * t * t * g.ex;
    const y = u * u * u * g.sy + 3 * u * u * t * g.c1y + 3 * u * t * t * g.c2y + t * t * t * g.ey;
    return [x, y];
  }

  function frame() {
    const rect = wrap.getBoundingClientRect();
    const svgRect = svg.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    const w = Math.max(1, Math.floor(rect.width));
    const h = Math.max(1, Math.floor(rect.height));

    if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
    }

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const scaleX = svgRect.width / 900;
    const scaleY = svgRect.height / 350;
    const offX = svgRect.left - rect.left;
    const offY = svgRect.top - rect.top;

    // 1. Holographic key hex particles
    const keyCx = offX + 450 * scaleX;
    const keyCy = offY + 58 * scaleY;
    const isMet = wrap.classList.contains("threshold-met");
    ctx.font = "9px Consolas, monospace";
    for (const p of particles) {
      if (p.kind !== "key") continue;
      p.angle += p.speed;
      const px = keyCx + Math.cos(p.angle) * p.radius * scaleX;
      const py = keyCy + Math.sin(p.angle) * (p.radius * 0.48) * scaleY + p.yDrift * 0.2;
      ctx.fillStyle = isMet
        ? `rgba(103, 232, 249, ${p.alpha})`
        : `rgba(248, 113, 113, ${p.alpha * 0.55})`;
      ctx.fillText(p.char, px, py);
    }

    // 2. Stream sparks (active cyan-emerald, tampered amber deflection, offline crimson sparks)
    const streams = state.streamGeometry;
    const isRecon = wrap.classList.contains("reconstructing");
    if (streams.length) {
      for (const p of particles) {
        if (p.kind !== "stream") continue;
        const g = streams[p.slot % streams.length];
        if (!g) continue;

        if (g.status === "online") {
          p.t = (p.t + p.speed * (isRecon ? 2.4 : 1)) % 1;
          const [sx, sy] = cubicPt(g, p.t);
          const px = offX + sx * scaleX + p.jitter * 0.25;
          const py = offY + sy * scaleY;
          ctx.beginPath();
          ctx.arc(px, py, p.size, 0, Math.PI * 2);
          ctx.fillStyle = p.t > 0.55
            ? `rgba(34, 211, 238, ${p.alpha})`
            : `rgba(16, 185, 129, ${p.alpha})`;
          ctx.fill();
        } else if (g.status === "tampered") {
          p.t = (p.t + p.speed * 1.1) % 0.55;
          const [sx, sy] = cubicPt(g, p.t);
          const deflect = p.t > 0.35 ? (p.t - 0.35) * 90 * (p.jitter >= 0 ? 1 : -1) : 0;
          const px = offX + (sx + deflect) * scaleX;
          const py = offY + sy * scaleY;
          ctx.beginPath();
          ctx.arc(px, py, p.size, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(251, 191, 36, ${p.alpha * (1 - p.t)})`;
          ctx.fill();
        } else {
          p.t = (p.t + p.speed * 0.45) % 0.72;
          const [sx, sy] = cubicPt(g, p.t);
          const px = offX + (sx + p.jitter * 1.4) * scaleX;
          const py = offY + (sy + Math.sin(p.t * 18) * 6) * scaleY;
          ctx.fillStyle = `rgba(239, 68, 68, ${Math.max(0.08, p.alpha * (0.75 - p.t))})`;
          ctx.fillRect(px, py, p.size * 1.2, p.size * 1.2);
        }
      }
    }

    requestAnimationFrame(frame);
  }

  requestAnimationFrame(frame);
}

wireEvents();
renderMathPlayground();
startTopologyCanvas();
loadAll();
