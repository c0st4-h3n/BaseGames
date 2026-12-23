// Minimapa redondo (10 Hz) e mapa grande da zona.
import { h, setText, esc } from './dom.js';
import { ico } from './icons.js';
import { ZONES } from '../../shared/data/zones.js';
import { NPCS, npcQuestStatus } from '../../shared/questlogic.js';
import { activeQuests, availableQuests, questGoal, npcPlace, viaPortal } from './data.js';

const TAU = Math.PI * 2;

export function createMaps(U) {
  const { ctx, state, bus, layers } = U;
  // ------------------------------------------------ projeção mundo -> mapa (afim)
  let zone = null, mapCanvas = null, A = null, mapTry = 0;
  function loadZone(id) {
    zone = ZONES[id] || null; if (!zone) return;
    mapCanvas = null; try { mapCanvas = ctx.world?.minimap?.(id) || null; } catch { /* fundo neutro */ }
    const S = zone.size; let f = null;
    if (ctx.world?.worldToMap) { try { const o = ctx.world.worldToMap(0, 0), a = ctx.world.worldToMap(1, 0), b = ctx.world.worldToMap(0, 1); if (o && a && b && isFinite(o[0] + a[0] + b[1])) f = [a[0] - o[0], b[0] - o[0], o[0], a[1] - o[1], b[1] - o[1], o[1]]; } catch { /* usa padrão */ } }
    // padrão: visto de cima com +Z para cima => +X fica à ESQUERDA (coordenadas destras)
    A = f || [-1 / S, 0, .5, 0, -1 / S, .5];
    if (!mapCanvas) mapCanvas = fallbackMap(zone, A);
    fillBig();
  }
  const U_ = (x, z) => A[0] * x + A[1] * z + A[2], V_ = (x, z) => A[3] * x + A[4] * z + A[5];
  const angle = (rot) => { const dx = Math.sin(rot), dz = Math.cos(rot); return Math.atan2(A[0] * dx + A[1] * dz, -(A[3] * dx + A[4] * dz)); };

  // ------------------------------------------------------------ minimapa
  const cv = h('canvas.mm-cv'), name = h('div.mm-name'), g = cv.getContext('2d');
  const mm = h('button.mm', { 'aria-label': 'Abrir mapa', onclick: () => U.toggle('map') }, cv, h('span.mm-ring'), h('span.mm-n', { text: 'N' }));
  layers.hud.append(h('div.mmwrap', null, mm, name));
  let R = 0, dpr = 1;
  function size() { const w = mm.clientWidth; dpr = Math.min(2, devicePixelRatio || 1); if (w && Math.round(w * dpr) !== cv.width) { cv.width = cv.height = Math.round(w * dpr); } R = cv.width / 2; }
  addEventListener('resize', size);

  /** Marcadores de missão da zona atual: [{x,z,kind:'goal'|'ready'|'new', label}] (recalculado a cada ~0,6 s) */
  let marks = [], markT = 0;
  function computeMarks(px, pz) {
    const s = state.self, out = []; if (!s || !zone) return out;
    for (const { q, ready } of activeQuests(s)) { const go = questGoal(s, q, zone.id, px, pz); if (go) out.push({ x: go.x, z: go.z, r: go.portal ? 0 : go.r, kind: ready ? 'ready' : 'goal', label: q.name }); }
    for (const q of availableQuests(s)) { const go = viaPortal(npcPlace(q.giver), zone.id); if (go && !go.portal) out.push({ x: go.x, z: go.z, kind: 'new', label: q.name }); }
    return out;
  }
  function arrow(c, x, y, a, r, col) { c.save(); c.translate(x, y); c.rotate(a); c.beginPath(); c.moveTo(0, -r); c.lineTo(r * .72, r * .8); c.lineTo(0, r * .38); c.lineTo(-r * .72, r * .8); c.closePath(); c.fillStyle = col; c.strokeStyle = '#0a0505'; c.lineWidth = r * .3; c.stroke(); c.fill(); c.restore(); }
  function dot(c, x, y, r, col) { c.beginPath(); c.arc(x, y, r, 0, TAU); c.fillStyle = '#0a0505'; c.fill(); c.beginPath(); c.arc(x, y, r * .68, 0, TAU); c.fillStyle = col; c.fill(); }
  function glyph(c, x, y, ch, col, px) { c.font = `700 ${px}px "VC Cinzel",serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineWidth = px * .28; c.strokeStyle = '#0a0505'; c.strokeText(ch, x, y); c.fillStyle = col; c.fillText(ch, x, y); }
  function portalMark(c, x, y, r) { c.beginPath(); c.ellipse(x, y, r * .7, r, 0, 0, TAU); c.fillStyle = '#0a0505'; c.fill(); c.lineWidth = r * .32; c.strokeStyle = '#ee3c44'; c.stroke(); }

  function draw() {
    const me = state.me(); if (!me || !zone || !A) return;
    if (!R) size(); if (!R) return;
    const range = zone.size < 220 ? 38 : 48; // metros até a borda
    const mw = mapCanvas.width, k = R / (range * Math.abs(A[0] || A[1]) * mw); // px de tela por px do mapa
    const u = U_(me.x, me.z) * mw, v = V_(me.x, me.z) * mw;
    g.save(); g.clearRect(0, 0, 2 * R, 2 * R); g.beginPath(); g.arc(R, R, R - 1, 0, TAU); g.clip();
    g.fillStyle = '#0a0606'; g.fillRect(0, 0, 2 * R, 2 * R);
    g.drawImage(mapCanvas, R - u * k, R - v * k, mw * k, mw * k);
    const sx = (x, z) => R + (U_(x, z) * mw - u) * k, sy = (x, z) => R + (V_(x, z) * mw - v) * k, d = dpr;
    for (const m of marks) if (m.kind === 'goal' && m.r) { g.beginPath(); g.arc(sx(m.x, m.z), sy(m.x, m.z), m.r / range * R, 0, TAU); g.fillStyle = 'rgba(255,178,62,.16)'; g.fill(); g.strokeStyle = 'rgba(255,190,90,.55)'; g.lineWidth = d; g.stroke(); }
    for (const po of zone.portals) portalMark(g, sx(po.x, po.z), sy(po.x, po.z), 5 * d);
    for (const e of state.ents.values()) {
      if (e.id === state.selfId || e.dead) continue;
      const x = sx(e.x, e.z), y = sy(e.x, e.z); if ((x - R) ** 2 + (y - R) ** 2 > R * R) continue;
      if (e.kind === 'mob') dot(g, x, y, (e.id === state.targetId ? 4.6 : 3.2) * d, '#e0263a');
      else if (e.kind === 'player') dot(g, x, y, 3.4 * d, '#efe2c8');
      else { const st = state.self && npcQuestStatus(state.self, e.def); if (st) glyph(g, x, y, st === 'available' ? '!' : '?', st === 'active' ? '#a3937a' : '#ffcb5c', 14 * d); else dot(g, x, y, 3.4 * d, '#e0b25a'); }
    }
    // missões fora do alcance: seta presa à borda
    for (const m of marks) {
      if (m.kind === 'new') continue;
      const dx = sx(m.x, m.z) - R, dy = sy(m.x, m.z) - R, L = Math.hypot(dx, dy), lim = R - 9 * d;
      if (L > lim) arrow(g, R + dx / L * lim, R + dy / L * lim, Math.atan2(dx, -dy), 6 * d, m.kind === 'ready' ? '#fff0c4' : '#e8a83e');
    }
    arrow(g, R, R, angle(me.rot), 7.5 * d, '#ffffff'); g.restore();
  }

  let area = null;
  bus.on('area:enter', (a) => { area = a; setText(name, a?.name || zone?.name || ''); });
  bus.on('zone:ready', ({ zone: z }) => { area = null; loadZone(z); setText(name, ZONES[z]?.name || ''); mapTry = 0; });

  // --------------------------------------------------------- mapa grande
  const big = h('canvas.bm-cv'), bg = big.getContext('2d'), labels = h('div.bm-labels'), bsub = h('div.bm-sub');
  const win = U.wm.create({ id: 'map', title: 'Mapa', icon: 'map', cls: 'w-map', onOpen: () => { fillBig(); bigT = 0; } });
  win.body.append(h('div.bm', null, big, labels), h('div.bm-legend', { html:
    [['me', 'Você'], ['pl', 'Aventureiros'], ['new', 'Missão nova'], ['goal', 'Objetivo'], ['po', 'Portal']].map(([c, t]) => `<span><i class="lg ${c}"></i>${t}</span>`).join('') }));
  let bigT = 0;
  function fillBig() {
    if (!zone || !win.isOpen()) return;
    win.setTitle(zone.name); labels.textContent = '';
    for (const a of zone.areas) labels.append(h('span.bm-area' + (a.mood === 'boss' ? '.boss' : ''), { text: a.name, style: { left: U_(a.x, a.z) * 100 + '%', top: V_(a.x, a.z) * 100 + '%' } }));
    for (const po of zone.portals) labels.append(h('span.bm-portal' + (V_(po.x, po.z) > .9 ? '.low' : ''), { html: ico('portal') + '<em>' + esc(po.name) + '</em>', style: { left: U_(po.x, po.z) * 100 + '%', top: V_(po.x, po.z) * 100 + '%' } }));
    // afasta rótulos que se encostam
    const placed = [];
    for (const l of [...labels.children].reverse()) { const r = l.getBoundingClientRect(); let dy = 0, n = 0; const hit = (a) => a.left < r.right && a.right > r.left && a.top < r.bottom + dy && a.bottom > r.top + dy; while (n++ < 8 && placed.some(hit)) dy += 8; if (dy) l.style.marginTop = (parseFloat(getComputedStyle(l).marginTop) || 0) + dy + 'px'; placed.push({ left: r.left, right: r.right, top: r.top + dy, bottom: r.bottom + dy }); }
  }
  function drawBig() {
    const w = Math.round(big.clientWidth * dpr); if (!w || !zone || !A) return; if (big.width !== w) big.width = big.height = w;
    bg.drawImage(mapCanvas, 0, 0, w, w); const d = dpr;
    for (const m of marks) if (m.kind === 'goal' && m.r) { bg.beginPath(); bg.arc(U_(m.x, m.z) * w, V_(m.x, m.z) * w, Math.max(9 * d, m.r / zone.size * w), 0, TAU); bg.fillStyle = 'rgba(255,170,60,.2)'; bg.fill(); bg.lineWidth = 1.5 * d; bg.strokeStyle = 'rgba(255,196,96,.9)'; bg.stroke(); }
    for (const e of state.ents.values()) {
      if (e.id === state.selfId) continue; const x = U_(e.x, e.z) * w, y = V_(e.x, e.z) * w;
      if (e.kind === 'player') dot(bg, x, y, 4 * d, '#efe2c8');
      else if (e.kind === 'npc') { const st = state.self && npcQuestStatus(state.self, e.def); if (st) glyph(bg, x, y, st === 'available' ? '!' : '?', st === 'active' ? '#a3937a' : '#ffcb5c', 18 * d); else dot(bg, x, y, 3.6 * d, '#e0b25a'); }
    }
    const me = state.me(); if (me) arrow(bg, U_(me.x, me.z) * w, V_(me.x, me.z) * w, angle(me.rot), 10 * d, '#fff');
  }

  let t = 0;
  function update(dt) {
    t -= dt; if (t > 0) return; t = .1;
    const me = state.me(); if (!me || !zone) return;
    if ((markT -= .1) <= 0) { markT = .6; marks = computeMarks(me.x, me.z); if (mapTry < 5 && ctx.world?.minimap && mapCanvas?._fb) { mapTry++; loadZone(zone.id); } }
    draw();
    if (win.isOpen() && (bigT -= .1) <= 0) { bigT = .2; drawBig(); }
  }
  return { update, angle: (r) => (A ? angle(r) : r), zoneName: () => area?.name || zone?.name || '', refresh() { markT = 0; } };
}

/** Mapa neutro desenhado a partir dos dados da zona (até o módulo world entregar o dele). */
function fallbackMap(zone, A) {
  const N = 512, c = document.createElement('canvas'); c._fb = true; c.width = c.height = N; const g = c.getContext('2d');
  const X = (x, z) => (A[0] * x + A[1] * z + A[2]) * N, Y = (x, z) => (A[3] * x + A[4] * z + A[5]) * N, k = N / zone.size;
  const forest = zone.mood !== 'bastion';
  g.fillStyle = forest ? '#140c0b' : '#1a1412'; g.fillRect(0, 0, N, N);
  let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 700; i++) { g.fillStyle = forest ? (rnd() < .5 ? '#1e100f' : '#0d0808') : (rnd() < .5 ? '#241b17' : '#140e0c'); g.beginPath(); g.arc(rnd() * N, rnd() * N, 3 + rnd() * 9, 0, TAU); g.fill(); }
  for (const a of zone.areas) { const gr = g.createRadialGradient(X(a.x, a.z), Y(a.x, a.z), 2, X(a.x, a.z), Y(a.x, a.z), a.r * k); gr.addColorStop(0, a.mood === 'boss' ? 'rgba(150,20,34,.6)' : forest ? 'rgba(110,60,44,.42)' : 'rgba(140,104,52,.4)'); gr.addColorStop(1, 'transparent'); g.fillStyle = gr; g.beginPath(); g.arc(X(a.x, a.z), Y(a.x, a.z), a.r * k, 0, TAU); g.fill(); }
  g.lineJoin = g.lineCap = 'round'; for (const [w, col] of [[8, '#0008'], [5, '#8a6a38']]) for (const r of zone.roads) { g.beginPath(); r.forEach(([x, z], i) => (i ? g.lineTo(X(x, z), Y(x, z)) : g.moveTo(X(x, z), Y(x, z)))); g.lineWidth = w * k; g.strokeStyle = col; g.stroke(); }
  if (zone.wall) { g.beginPath(); g.arc(X(0, 0), Y(0, 0), zone.wall.r * k, 0, TAU); g.lineWidth = 3 * k; g.strokeStyle = '#a89678'; g.stroke(); }
  if (zone.shrine) { g.beginPath(); g.arc(X(0, 0), Y(0, 0), 4 * k, 0, TAU); g.fillStyle = '#ffcf6e'; g.fill(); }
  return c;
}
