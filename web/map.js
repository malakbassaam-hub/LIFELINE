"use strict";
/* Living digital-twin map: layers, roads/bridges, zones, shelters, depots, routes, units, FX, zoom/pan. */
let CITY = null, citySig = "";
const VB0 = { x: 0, y: 0, w: 1044, h: 800 }; let vb = { ...VB0 };
const gz = (id) => node(id);
const lp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
function initMap() {
  const svg = $("#map"), sig = (ui.lite ? "L" : "H") + S.geo.nodes.length;
  if (citySig === sig) return; citySig = sig;
  CITY = buildCity(S.geo, ui.lite);
  const items = CITY.bldgs.map(b => ({ k: b.x + b.y, s: boxSvg(b, ui.lite) })).concat(CITY.trees.map(t => ({ k: t.x + t.y, s: treeSvg(t) }))).sort((a, b) => a.k - b.k);
  svg.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  svg.innerHTML = `<defs><linearGradient id="gplate" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14304b"/><stop offset="1" stop-color="#0d1f33"/></linearGradient>
    <linearGradient id="water" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1b4f86"/><stop offset="1" stop-color="#2573b5"/></linearGradient>
    <radialGradient id="flood"><stop offset="0" stop-color="#60A5FA" stop-opacity=".5"/><stop offset="1" stop-color="#60A5FA" stop-opacity=".12"/></radialGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
    <g id="g0">${groundSvg(CITY)}</g><g id="g1"></g><g id="g2">${items.map(i => i.s).join("")}</g><g id="g3"></g><g id="g4"></g><g id="g5"></g>`;
}
const ring = (x, y, r, n = 28) => Array.from({ length: n }, (_, i) => P(x + Math.cos(i / n * 6.2832) * r, y + Math.sin(i / n * 6.2832) * r, 0));
const entPos = (subject) => { const [k, id] = subject.split(":"); if (k === "road") { const r = S.geo.roads.find(x => x.id === id), a = gz(r.a), b = gz(r.b); return [(a.x + b.x) / 2, (a.y + b.y) / 2]; }
  if (k === "team") { const n = gz(S.teams.find(t => t.id === id).base); return [n.x, n.y]; } const n = gz(id); return [n.x, n.y]; };
function stateOf(r) { return r.state === "verified" || r.state === "unverified" ? (r.value === "closed" ? "closed" : "open") : r.state; }
function renderMap() {
  initMap(); const M = view(), N = gz, ht = ui.hist;
  const imp = !ht && S.impact && S.impact.needs_replan ? S.impact : null, sig = imp ? imp.changes.map(c => c.subject + c.after).join("|") : "";
  if (sig && ui.animSig !== sig) { ui.animSig = sig; ui.animUntil = Date.now() + 4500; } if (!sig) ui.animSig = "";
  const anim = !!sig && Date.now() < ui.animUntil;
  const order = {}; if (imp) imp.changes.forEach((c, i) => c.affected.forEach(id => { if (!(id in order)) order[id] = i; }));
  /* ---- g1: roads, bridges, flood ---- */
  const bridge = {}; CITY.bridges.forEach(b => bridge[b.id] = b);
  let g1 = "", pins = "";
  M.zones.filter(z => z.hazard === "rising").forEach(z => { const rr = 62 + Math.min(40, (z.people || 10) * .9);
    g1 += `<g data-ent="zone:${z.id}" class="flood"><polygon points="${pts(ring(z.x, z.y, rr))}" fill="url(#flood)" stroke="#60A5FA" stroke-opacity=".55" stroke-dasharray="5 5"/></g>`; });
  M.roads.forEach(r => {
    const a = N(r.a), b = N(r.b), A = P(a.x, a.y), B = P(b.x, b.y), st = stateOf(r), br = bridge[r.id], line = (st2, w, col, op, dash = "") => `<polyline points="${pts([A, B])}" fill="none" stroke="${col}" stroke-width="${w}" stroke-opacity="${op}" stroke-linecap="round" ${dash ? `stroke-dasharray="${dash}"` : ""}/>`;
    let s = line(0, 15, "#0c1826", 1) + line(0, 11, st === "stale" ? "#2b3b4e" : "#34495f", 1) + line(0, 1.2, "#9fb4c9", .35, "6 8");
    if (st === "closed") s += line(0, 11, "#FF5263", .6, "5 5"); else if (st === "disputed") s += line(0, 11, "#FFB547", .6, "12 7");
    if (br) { const p0 = P(a.x + (b.x - a.x) * br.t0, a.y + (b.y - a.y) * br.t0, 7), p1 = P(a.x + (b.x - a.x) * br.t1, a.y + (b.y - a.y) * br.t1, 7), q0 = P(a.x + (b.x - a.x) * br.t0, a.y + (b.y - a.y) * br.t0, 0), q1 = P(a.x + (b.x - a.x) * br.t1, a.y + (b.y - a.y) * br.t1, 0);
      s += `<polyline points="${pts([q0, q1])}" stroke="#000" stroke-opacity=".3" stroke-width="14" stroke-linecap="round"/><polyline points="${pts([p0, p1])}" stroke="#8ea7bf" stroke-width="14" stroke-linecap="round"/><polyline points="${pts([p0, p1])}" stroke="${st === "closed" ? "#FF5263" : st === "disputed" ? "#FFB547" : "#4b6580"}" stroke-width="9" stroke-linecap="round" ${st === "open" ? "" : 'stroke-dasharray="5 5"'}/>`; }
    g1 += `<g class="road" data-ent="road:${r.id}" data-state="${st}" tabindex="0" role="button" aria-label="Road ${r.id} ${esc(r.name)}: ${st}"><title>${r.id} ${esc(r.name)}${br ? " (bridge)" : ""}: ${st}${r.note ? " - " + esc(r.note) : ""}</title>${s}</g>`;
    if (st !== "open") { const m = lp(A, B, .5), col = st === "closed" ? "#FF5263" : st === "disputed" ? "#FFB547" : "#8aa0b6", ic = st === "closed" ? "✕" : st === "disputed" ? "?" : "◷";
      pins += `<g class="rpin" data-ent="road:${r.id}"><circle cx="${m[0]}" cy="${m[1] - 14}" r="10" fill="#091522" stroke="${col}" stroke-width="2"/><text x="${m[0]}" y="${m[1] - 10}" text-anchor="middle" font-size="12" font-weight="700" fill="${col}">${ic}</text><text x="${m[0]}" y="${m[1] + 5}" text-anchor="middle" font-size="9.5" fill="#cfe0f3">${r.id}</text></g>`; }
  });
  $("#g1").innerHTML = g1;
  /* ---- g3: routes, depots, shelters, zones ---- */
  let routes = "";
  M.decisions.forEach(d => {
    const s = dst(d), col = { invalid: "#FF5263", blocked_unverified: "#FFB547", retime: "#60A5FA", stale_risk: "#FFB547" }[s] || "#43E5CA", bad = s === "invalid" || s === "blocked_unverified";
    const pp = d.route.map(id => P(N(id).x, N(id).y, 4)), delay = 650 + (order[d.id] ?? 0) * 170;
    routes += `<g class="rt" data-ent="dec:${d.id}" data-route="${d.route.join(",")}" data-status="${s}"><polyline points="${pts(pp)}" fill="none" stroke="${col}" stroke-opacity=".16" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline class="route ${bad ? (anim ? "hit" : "") : "flow"}" ${bad && anim ? `style="animation-delay:${delay}ms"` : ""} points="${pts(pp)}" stroke="${col}" stroke-width="4.5" ${bad ? 'stroke-dasharray="2 9"' : ""} opacity="${bad ? .85 : .8}"/></g>`;
  });
  if (!ht && S.draft) S.draft.decisions.filter(d => !d.kept).forEach((d, i) => { const pp = d.route.map(id => P(N(id).x, N(id).y, 5));
    routes += `<g class="rt ghost" data-ent="dec:${d.id}" data-route="${d.route.join(",")}"><polyline pathLength="100" class="draw" style="animation-delay:${900 + i * 140}ms" points="${pts(pp)}" fill="none" stroke="#B69BFF" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"><title>Draft ${d.id}: ${esc(tn(d.team))}, ${d.people} people (not applied)</title></polyline></g>`; });
  let depots = "";
  S.geo.nodes.filter(n => n.type === "depot").forEach(n => { const b = { x: n.x, y: n.y, w: 40, d: 30, h: 20, com: false, v: 0, roof: 2 };
    depots += `<g class="bld" data-ent="depot:${n.id}"><title>${esc(n.name)} (team base)</title>${boxSvg({ ...b, hospital: false }, true).replace(/#9b8b79|#c9b9a6/g, "#8e4a4a")}<text x="${P(n.x, n.y, 34)[0]}" y="${P(n.x, n.y, 34)[1]}" text-anchor="middle" font-size="11" fill="#cfe0f3">${esc(n.name)}</text></g>`; });
  let shel = "";
  M.shelters.forEach(s => { const over = s.committed > s.free, pct = s.free ? Math.min(1, s.committed / s.free) : (s.committed ? 1 : 0), [px, py] = P(s.x, s.y, 58), w = 74;
    shel += `<g class="node" data-ent="shelter:${s.id}" tabindex="0" role="button" aria-label="${esc(s.name)} ${s.committed} of ${s.free}"><title>${esc(s.name)}: ${s.free} free places (${s.state}), ${s.committed} planned${s.note ? " - " + esc(s.note) : ""}</title>
      ${boxSvg({ x: s.x, y: s.y, w: 46, d: 34, h: 28, com: true, v: 0, roof: 0 }, true)}<line x1="${px}" y1="${py + 10}" x2="${px}" y2="${P(s.x, s.y, 28)[1]}" stroke="#60A5FA" stroke-opacity=".6"/>
      <rect x="${px - w / 2}" y="${py - 14}" width="${w}" height="26" rx="7" fill="#091522" stroke="${over ? "#FF5263" : "#60A5FA"}" stroke-width="2"/>
      <text x="${px}" y="${py - 2}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#F3F7FF">⌂ ${s.id} ${s.committed}/${s.free}</text>
      <rect x="${px - w / 2 + 6}" y="${py + 4}" width="${w - 12}" height="4" rx="2" fill="#1b3350"/><rect x="${px - w / 2 + 6}" y="${py + 4}" width="${(w - 12) * pct}" height="4" rx="2" fill="${over ? "#FF5263" : "#43E5CA"}"/>
      <text x="${px}" y="${py + 24}" text-anchor="middle" font-size="10.5" fill="#cfe0f3">${esc(s.name)}</text></g>`; });
  let zon = "";
  M.zones.forEach(z => { const r = z.seen ? 20 + Math.sqrt(z.people || 8) * 1.6 : 16, un = z.unserved, ok = z.people && z.covered >= z.people, col = !z.seen ? "#4a6580" : un ? "#FF5263" : ok ? "#43E5CA" : "#FFB547", [px, py] = P(z.x, z.y, 56);
    zon += `<g class="node zone" data-ent="zone:${z.id}" data-x="${z.x}" data-y="${z.y}" tabindex="0" role="button" aria-label="${esc(z.name)}: ${z.people ?? "unknown"} people"><title>${esc(z.name)}: ${z.people ?? "head-count unknown"} people (${z.state}), ${z.vulnerable} vulnerable, water ${z.hazard}. Planned ${z.covered}.${un ? " Unserved: " + esc(un.reason) : ""}</title>
      <polygon points="${pts(ring(z.x, z.y, r))}" fill="${col}" fill-opacity=".14" stroke="${col}" stroke-width="2.5" ${un ? 'stroke-dasharray="5 4"' : ""}/><line x1="${px}" y1="${py + 12}" x2="${P(z.x, z.y)[0]}" y2="${P(z.x, z.y)[1]}" stroke="${col}" stroke-opacity=".7"/>
      <rect x="${px - 22}" y="${py - 13}" width="44" height="26" rx="8" fill="#091522" stroke="${col}" stroke-width="2.2" ${un ? 'stroke-dasharray="4 3"' : ""}/>
      <text x="${px}" y="${py + 6}" text-anchor="middle" font-size="15" font-weight="700" fill="#F3F7FF">${z.people ?? "?"}</text>
      ${z.tier ? `<rect x="${px + 12}" y="${py - 22}" width="26" height="15" rx="4" fill="${z.tier === 1 ? "#FF5263" : z.tier === 2 ? "#FFB547" : "#60A5FA"}"/><text x="${px + 25}" y="${py - 11}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#091522" style="stroke:none">P${z.tier}</text>` : ""}
      <text x="${px}" y="${py + 27}" text-anchor="middle" font-size="12" fill="#e2edf9">${esc(z.name)}</text>${z.seen && z.people ? `<text x="${px}" y="${py + 40}" text-anchor="middle" font-size="10.5" fill="${col}">${z.covered}/${z.people} planned</text>` : ""}</g>`; });
  /* FX: impact pulses + pings for new reports */
  let fx = "";
  if (anim) imp.changes.forEach((c, i) => { const [x, y] = entPos(c.subject), [px, py] = P(x, y, 6); fx += `<circle class="pulse" cx="${px}" cy="${py}" r="16" style="animation-delay:${i * 170}ms"/>`; });
  (ui.fresh || []).slice(0, 4).forEach((rep, i) => { const c = (S.reports.find(r => r.id === rep) || { claims: [] }).claims[0]; if (!c) return; const [x, y] = entPos(c.subject), [px, py] = P(x, y, 6); fx += `<circle class="ping" cx="${px}" cy="${py}" r="14" style="animation-delay:${i * 200}ms"/>`; }); ui.fresh = [];
  $("#g3").innerHTML = routes + depots + shel + zon + pins;
  $("#g5").innerHTML = fx;
  drawUnits(); applyFocus(); renderCtx();
  $("#legend").innerHTML = `<span><i class="sw" style="background:#34495f"></i>Open road</span><span><i class="sw" style="background:repeating-linear-gradient(90deg,#FF5263 0 4px,#34495f 4px 8px)"></i>✕ Closed</span><span><i class="sw" style="background:repeating-linear-gradient(90deg,#FFB547 0 8px,#34495f 8px 12px)"></i>? Disputed (unusable until verified)</span><span><i class="sw" style="background:#43E5CA"></i>Planned route</span><span><i class="sw" style="background:#FF5263"></i>Route no longer valid</span><span><i class="sw" style="background:#B69BFF"></i>Draft re-plan</span><span class="mute">Roads, zones, shelters, teams and routes are engine data. Buildings, trees and hospitals are illustrative scenery. Synthetic city; unit motion is the plan in simulation, not field tracking.</span>`;
}
/* ---- units: positions derived from mission times (engine plan), heading from route direction ---- */
function groundPos(d, m, mm) { const cum = [0]; d.edges.forEach((e, i) => cum.push(cum[i] + mm[e]));
  let i = 0; while (i < cum.length - 2 && m > cum[i + 1]) i++;
  const f = cum[i + 1] > cum[i] ? Math.min(1, Math.max(0, (m - cum[i]) / (cum[i + 1] - cum[i]))) : 0, a = gz(d.route[i]), b = gz(d.route[i + 1]);
  return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, hx: b.x - a.x, hy: b.y - a.y }; }
function teamState(t, time) {
  const mm = mins(), base = gz(t.base);
  const hold = S.impact && S.impact.needs_replan, ds = S.plan.decisions.filter(d => d.team === t.id && (hold || !(d.impact && (d.impact.status === "invalid" || d.impact.status === "blocked_unverified")))).sort((a, b) => a.start - b.start);
  let st = { x: base.x, y: base.y, hx: 1, hy: 0, carry: 0, did: null };
  for (const d of ds) {
    const zi = d.route.indexOf(d.zone), cum = d.edges.reduce((a, e, i) => (a.push(a[i] + mm[e]), a), [0]), pick = d.start + cum[zi];
    if (time < d.start) break;
    if (time <= pick) { st = { ...groundPos(d, time - d.start, mm), carry: 0, did: d.id }; break; }
    if (time <= pick + 5) { const z = gz(d.zone); st = { x: z.x, y: z.y, hx: st.hx, hy: st.hy, carry: 0, did: d.id }; break; }
    if (time <= d.eta_dropoff) { st = { ...groundPos(d, cum[zi] + (time - pick - 5), mm), carry: d.people, did: d.id }; break; }
    const sh = gz(d.shelter); st = { x: sh.x, y: sh.y, hx: st.hx, hy: st.hy, carry: 0, did: null };
  }
  return st;
}
function unitsNow() { if (!S || ui.hist) return []; return S.teams.filter(t => t.available).map(t => ({ team: t.id, ...teamState(t, ui.mode === "play" ? ui.pt : 0) })); }
function drawUnits() {
  const g = $("#g4"); if (!g) return;
  const us = unitsNow(), grp = {}; us.forEach(u => { const k = Math.round(u.x) + "," + Math.round(u.y); (grp[k] = grp[k] || []).push(u); });
  us.forEach(u => { const a = grp[Math.round(u.x) + "," + Math.round(u.y)]; u.off = (a.indexOf(u) - (a.length - 1) / 2) * 34; });
  g.innerHTML = us.map(u => { const [px0, py] = P(u.x, u.y, 6), px = px0 + u.off, [qx, qy] = P(u.x + u.hx * .02, u.y + u.hy * .02, 6), ang = Math.atan2(qy - py, qx - px) * 57.3, t = S.teams.find(x => x.id === u.team);
    return `<g class="unit" data-ent="team:${u.team}" data-gx="${u.x.toFixed(2)}" data-gy="${u.y.toFixed(2)}" data-team="${u.team}" tabindex="0" role="button" aria-label="Team ${esc(t.name)}" transform="translate(${px.toFixed(1)},${py.toFixed(1)})"><title>Team ${esc(t.name)} at T+${Math.round(ui.mode === "play" ? ui.pt : 0)}${u.carry ? `, carrying ${u.carry}` : ""}</title>
      <circle cy="-8" r="22" fill="#000" fill-opacity="0"/><ellipse cy="5" rx="12" ry="4" fill="#000" opacity=".3"/><g transform="rotate(${ang.toFixed(0)})"><rect x="-10" y="-5" width="20" height="10" rx="3.5" fill="#43E5CA" stroke="#091522" stroke-width="1.5"/><rect x="2" y="-3.5" width="6" height="7" rx="1.5" fill="#091522" opacity=".65"/></g>
      <rect x="-14" y="-24" width="28" height="14" rx="5" fill="#091522" stroke="#43E5CA"/><text y="-14" text-anchor="middle" font-size="10.5" font-weight="700" fill="#F3F7FF">${u.team}${u.carry ? " · " + u.carry : ""}</text></g>`; }).join("");
  applyFocusUnits();
}
function applyFocusUnits() { if (!ui.sel) return; const R = relatedSet(); $("#g4").querySelectorAll("[data-ent]").forEach(el => { const on = R.has(el.dataset.ent); el.classList.toggle("dim", !on); el.classList.toggle("rel", on); }); }
/* ---- zoom / pan ---- */
function setVB() { $("#map").setAttribute("viewBox", `${vb.x.toFixed(1)} ${vb.y.toFixed(1)} ${vb.w.toFixed(1)} ${vb.h.toFixed(1)}`); }
function zoomBy(f, cx, cy) { const nw = Math.max(300, Math.min(1044, vb.w * f)), k = nw / vb.w; cx = cx ?? vb.x + vb.w / 2; cy = cy ?? vb.y + vb.h / 2;
  vb = { x: cx - (cx - vb.x) * k, y: cy - (cy - vb.y) * k, w: nw, h: vb.h * k }; clampVB(); setVB(); }
function clampVB() { vb.x = Math.max(-150, Math.min(1194 - vb.w, vb.x)); vb.y = Math.max(-100, Math.min(900 - vb.h, vb.y)); }
function resetView() { vb = { ...VB0 }; setVB(); }
function setupMapInput() {
  const svg = $("#map"); let drag = null, moved = false;
  svg.addEventListener("wheel", e => { e.preventDefault(); const r = svg.getBoundingClientRect(), cx = vb.x + (e.clientX - r.left) / r.width * vb.w, cy = vb.y + (e.clientY - r.top) / r.height * vb.h; zoomBy(e.deltaY < 0 ? .85 : 1.18, cx, cy); }, { passive: false });
  svg.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY, vx: vb.x, vy: vb.y }; moved = false; });
  svg.addEventListener("pointermove", e => { if (!drag) return; const r = svg.getBoundingClientRect(), dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 5) moved = true; if (moved) { vb.x = drag.vx - dx / r.width * vb.w; vb.y = drag.vy - dy / r.height * vb.h; clampVB(); setVB(); } });
  const end = () => { drag = null; setTimeout(() => moved = false, 0); }; svg.addEventListener("pointerup", end); svg.addEventListener("pointerleave", end);
  svg.addEventListener("click", e => { if (moved) return; const el = e.target.closest("[data-ent]"); if (el) { const [t, id] = el.dataset.ent.split(/:(.+)/); if (["road", "zone", "shelter", "team", "dec"].includes(t)) { setFocus(t, id); return; } } if (ui.sel) clearFocus(); });
  svg.addEventListener("keydown", e => { if (e.key === "Enter") { const el = e.target.closest("[data-ent]"); if (el) { const [t, id] = el.dataset.ent.split(/:(.+)/); setFocus(t, id); } } });
  $("#zin").onclick = () => zoomBy(.8); $("#zout").onclick = () => zoomBy(1.25); $("#zreset").onclick = resetView;
  $("#zfull").onclick = () => { const w = $("#mapwrap"); if (document.fullscreenElement) document.exitFullscreen(); else if (w.requestFullscreen) w.requestFullscreen().catch(() => toast("Fullscreen is not available in this browser.")); };
  $("#zexit").onclick = clearFocus;
  $("#zlite").onclick = () => { ui.lite = !ui.lite; try { localStorage.setItem("lifeline-lite", ui.lite ? "1" : "0"); } catch (e) { } $("#zlite").setAttribute("aria-pressed", ui.lite); renderMap(); };
  $("#zmotion").onclick = () => setMotion(!document.documentElement.classList.contains("rm"));
  $("#zspeed").onchange = e => ui.speed = +e.target.value;
}
function setMotion(rm) { document.documentElement.classList.toggle("rm", rm); try { localStorage.setItem("lifeline-rm", rm ? "1" : "0"); } catch (e) { } $("#zmotion").setAttribute("aria-pressed", rm); }
