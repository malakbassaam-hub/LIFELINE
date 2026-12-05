"use strict";
/* Living Decision Intelligence Network: reports -> evidence -> decisions -> resources. Only real relations. */
function netModel() {
  const decs = S.plan.decisions, ch = (S.impact && S.impact.changes) || [], chSet = new Set(ch.map(c => c.subject)), keys = new Map(), reps = new Map(), edges = [];
  const aff = new Set(ch.flatMap(c => c.affected));
  decs.forEach(d => d.deps.forEach(x => { const k = x.subject; if (!keys.has(k)) keys.set(k, { id: k, attrs: new Set(), ev: new Set() }); const o = keys.get(k); o.attrs.add(x.attr); x.evidence_ids.forEach(e => o.ev.add(e)); edges.push(["k:" + k, "dec:" + d.id, "dep"]); }));
  keys.forEach(k => k.ev.forEach(e => { const r = S.evidence[e] && S.evidence[e].report; if (r) { reps.set("rep:" + r, r); edges.push(["rep:" + r, "k:" + k.id, "src"]); } }));
  decs.forEach(d => { edges.push(["dec:" + d.id, "r:team:" + d.team, "use"]); edges.push(["dec:" + d.id, "r:zone:" + d.zone, "use"]); edges.push(["dec:" + d.id, "r:shelter:" + d.shelter, "use"]); });
  const uniq = new Map(); edges.forEach(e => uniq.set(e[0] + ">" + e[1], e));
  const res = [...new Set(decs.flatMap(d => ["team:" + d.team, "shelter:" + d.shelter, "zone:" + d.zone]))].sort();
  const kl = [...keys.keys()].sort((a, b) => (chSet.has(b) - chSet.has(a)) || a.localeCompare(b, undefined, { numeric: true }));
  return { decs, keys: kl.map(k => keys.get(k)), reps: [...reps.values()].sort(), res, edges: [...uniq.values()], chSet, aff, ch };
}
const entOf = id => id.replace(/^[kr]:/, "");

function netSvg(W, H) {
  const m = netModel(); if (!m.decs.length) return `<p class="sub">The network appears once a plan exists.</p>`;
  const cols = { rep: .075, key: .31, dec: .57, res: .87 };
  const maxRows = Math.max(m.reps.length, m.keys.length, m.decs.length, m.res.length);
  const rowH = Math.max(28, (H - 52) / Math.max(1, maxRows - 1));
  const pos = {}, put = (arr, col, idf, w) => arr.forEach((a, i) => pos[idf(a)] = { x: cols[col] * W, y: 26 + i * rowH, w });
  put(m.reps, "rep", r => "rep:" + r, 74); put(m.keys, "key", k => "k:" + k.id, 150); put(m.decs, "dec", d => "dec:" + d.id, 84); put(m.res, "res", r => "r:" + r, 96);
  if (m.reps.length === 1) pos["rep:" + m.reps[0]].y = H / 2; if (m.keys.length === 1) pos["k:" + m.keys[0].id].y = H / 2;
  const anim = !ui.hist && S.impact && S.impact.needs_replan && Date.now() < (ui.animUntil || 0), hot = new Set();
  
  const defs = `
    <defs>
      <linearGradient id="edge-hot" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFB547"/><stop offset="0.5" stop-color="#FFD180"/><stop offset="1" stop-color="#FFB547"/></linearGradient>
      <linearGradient id="edge-normal" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4b6a8a"/><stop offset="1" stop-color="#3a5a7a"/></linearGradient>
      <filter id="node-glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <filter id="node-glow-subtle" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b" in2="SourceGraphic" mode="normal"/></feMerge></filter>
    </defs>
  `;
  
  const edgeSvg = m.edges.map(([a, b, kind], i) => { const A = pos[a], B = pos[b]; if (!A || !B) return "";
    const isHot = (kind === "dep" && m.chSet.has(entOf(a)) && m.aff.has(b.slice(4))) || (kind === "use" && m.aff.has(a.slice(4))); if (isHot) hot.add(a + ">" + b);
    const x1 = A.x + A.w / 2, x2 = B.x - B.w / 2, mx = (x1 + x2) / 2, delay = (kind === "dep" ? 150 : 600) + (i % 7) * 60;
    const stroke = isHot ? "url(#edge-hot)" : "url(#edge-normal)";
    const sw = isHot ? 2.2 : 1.2;
    const op = isHot ? .95 : .35;
    return `<path data-e1="${entOf(a)}" data-e2="${entOf(b)}" class="edge ${isHot ? "hot" : ""} ${isHot && anim ? "wave" : ""}" ${isHot && anim ? `style="animation-delay:${delay}ms"` : ""} d="M${x1},${A.y} C${mx},${A.y} ${mx},${B.y} ${x2},${B.y}" fill="none" stroke="${stroke}" stroke-width="${sw}" opacity="${op}" stroke-linecap="round"/>`; }).join("");
  
  const node = (id, label, cls, st, w, sub) => { const p = pos[id]; 
    const isHotNode = m.chSet.has(entOf(id).replace(/^[^:]+:/, ""));
    const glow = (cls === "n-key" && isHotNode) || (cls === "n-dec" && m.aff.has(entOf(id).replace(/^dec:/, ""))) ? 'filter="url(#node-glow)"' : 'filter="url(#node-glow-subtle)"';
    return `<g class="nn ${cls}" data-ent="${entOf(id)}" transform="translate(${p.x - w / 2},${p.y - 11})" tabindex="0" role="button" aria-label="${esc(label)}" ${glow}><rect width="${w}" height="22" rx="6" fill="#0d1d30" stroke="${st}" stroke-width="${st === "#35506d" ? 1 : 2}"/><text x="${w / 2}" y="15" text-anchor="middle" font-size="11" fill="#e8f1fb">${esc(label)}</text>${sub ? `<title>${esc(sub)}</title>` : ""}</g>`; };
  
  let nodes = m.reps.map(r => { const rep = S.reports.find(x => x.id === r); return node("rep:" + r, r === "BASE" ? "Registry" : r, "n-rep", rep && rep.status === "quarantined" ? "#FF5263" : "#35506d", 74, rep ? rep.text.slice(0, 80) : "Synthetic registry snapshot"); }).join("");
  nodes += m.keys.map(k => { const [kd, i] = k.id.split(":"), l = kd === "road" ? `Road ${i}` : kd === "team" ? `Team ${tn(i)}` : nm(i).slice(0, 20), a = [...k.attrs][0], l2 = l + (a === "free_places" ? " capacity" : a === "people_in_need" ? " people" : ""), hotk = m.chSet.has(k.id), dis = S.conflicts.some(c => c.subject === k.id);
    return node("k:" + k.id, (hotk ? "⬤ " : dis ? "◷ " : "") + l2, "n-key", hotk ? "#FFB547" : dis ? "#FFB547" : "#35506d", 150, `${k.id}: ${[...k.attrs].join(", ")} (${k.ev.size} evidence)`); }).join("");
  nodes += m.decs.map(d => { const s = dst(d), c = { invalid: "#FF5263", blocked_unverified: "#FFB547", retime: "#60A5FA", stale_risk: "#FFB547" }[s] || "#43E5CA"; return node("dec:" + d.id, `${(ST[s] || ST.none).i} ${d.id} ${tn(d.team)}`, "n-dec " + (anim && m.aff.has(d.id) ? "pulsing" : ""), c, 84, d.rationale); }).join("");
  nodes += m.res.map(r => { const [k, i] = r.split(":"), l = k === "team" ? `Team ${tn(i)}` : nm(i).slice(0, 18); return node("r:" + r, l, "n-res", "#35506d", 96, r); }).join("");
  
  const heads = [["Reports", cols.rep], ["Evidence", cols.key], ["Decisions", cols.dec], ["Resources", cols.res]].map(([t, x]) => `<text x="${x * W}" y="10" text-anchor="middle" font-size="9" fill="#8fa6bd" font-weight="600">${t}</text>`).join("");
  
  return `${defs}<svg viewBox="0 0 ${W} ${H}" width="100%" style="min-width:${Math.min(W, 520)}px" role="group" aria-label="Decision intelligence network">${heads}${edgeSvg}${nodes}</svg>`;
}
function agentRail() {
  const last = {}; S.trace.forEach(t => { const k = /Collector/.test(t.agent) ? "Collector" : /Priority|Planner/.test(t.agent) ? "Planner" : /Validity/.test(t.agent) ? "Validity Engine" : /Critic/.test(t.agent) ? "Critic" : null; if (k && !last[k]) last[k] = t; });
  last["Evidence Verifier"] = { status: "ok", summary: `${S.stats.disputed} disputed item(s)` };
  return `<div class="rail" role="group" aria-label="Agents">${Object.keys(AGENTS).map(k => { const l = last[k]; return `<button class="chip ${l ? (l.status === "ok" ? "ok" : "warn") : ""}" data-agent="${k}" data-ent="agent:${k}" title="${esc(l ? l.summary : "no activity yet")}">${esc(k)}</button>`; }).join('<span class="mute">→</span>')}</div>`;
}
function tabNet() {
  const decs = S.plan.decisions; if (!decs.length) return `<p class="sub">Dependencies appear after a plan exists.</p>`;
  const ch = (S.impact && S.impact.changes) || [];
  const cl = ch.map(c => `<tr><td>${esc(c.label)}<br><span class="sub">${esc(c.attr.replaceAll("_", " "))}</span></td><td>${esc(String(c.before))} → <b>${esc(String(c.after))}</b><br>${chip(c.after_status === "disputed" ? "warn" : "ok", c.after_status)}</td><td>${c.affected.join(", ")} ${evChips(c.evidence_ids)}</td></tr>`).join("");
  return `<h2>What changed</h2>${cl ? `<table><tr><th>Evidence</th><th>Change</th><th>Decisions hit</th></tr>${cl}</table>` : `<p class="sub">Nothing relied on by the plan has changed.</p>`}
   ${S.conflicts.length ? `<h2 style="margin-top:10px">Disputed evidence</h2>${S.conflicts.map(c => `<div class="tr">${chip("warn", "? " + esc(label(c.subject, c.attr, "")))} <span class="mute">${esc(c.note)}</span> ${evChips(c.evidence_ids)}<div class="mute">Planning treats it as ${esc(String(c.value))} until verified.</div></div>`).join("")}` : ""}
   <div class="h2row"><h2>Decision intelligence network</h2><button class="btn" id="netexp">⤢ Expand</button></div>${agentRail()}<p class="sub">Every line is a real relation: report → evidence → decision → team, zone, shelter. Click any node to focus it everywhere. Amber lines carry the change.</p><div style="overflow:auto">${netSvg(430, Math.max(260, Math.max(decs.length, netModel().keys.length) * 24))}</div>`;
}
function openNet() { const m = $("#netmodal"); m.hidden = false; const n = netModel(); $("#netbody").innerHTML = agentRail() + netSvg(1180, Math.max(520, Math.max(n.decs.length, n.keys.length, n.res.length) * 30)); applyFocus(); $("#netclose").focus();
  $("#netbody").querySelectorAll("[data-agent]").forEach(b => b.onclick = () => setFocus("agent", b.dataset.agent)); $("#netbody").querySelectorAll(".nn").forEach(n => n.onclick = () => { const [t, id] = n.dataset.ent.split(/:(.+)/); if (["road", "zone", "shelter", "team", "dec", "rep"].includes(t)) setFocus(t, id); }); }
