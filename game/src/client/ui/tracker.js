// Rastreador de missões: objetivos, progresso, distância e seta para o destino.
import { h, setText, setVar, esc, pulse } from './dom.js';
import { ico } from './icons.js';
import { objectiveProgress, NPCS } from '../../shared/questlogic.js';
import { angDiff } from '../../shared/util.js';
import { activeQuests, availableQuests, questGoal, npcPlace, viaPortal } from './data.js';

export function createTracker(U) {
  const { ctx, state, bus, layers } = U;
  const list = h('div.tk-list');
  let shut = false;
  const head = h('button.tk-head', { html: ico('quest') + '<span>Missões</span>' + ico('down'), 'aria-label': 'Recolher missões', onclick: () => { shut = !shut; el.classList.toggle('shut', shut); U.sound('click'); } });
  const el = h('div.tk', null, head, list); layers.hud.append(el);
  let rows = [], key = '', dirty = true;

  function rebuild() {
    dirty = false; const s = state.self; if (!s) return;
    const max = state.isTouch ? (innerHeight < 700 ? 2 : 3) : 4, act = activeQuests(s).slice(0, max), items = [];
    for (const { q, ready } of act) items.push({ id: q.id, name: q.name, ready, q, lines: ready ? [['Entregar para', NPCS[q.turnin].name, true]] : q.objectives.map((o, i) => { const [a, b] = objectiveProgress(s, q, i); return [o.text, `${a}/${b}`, a >= b, a / b]; }) });
    if (!act.length) { const q = availableQuests(s)[0]; if (q) items.push({ id: 'new_' + q.id, name: q.name, fresh: q, lines: [['Fale com', NPCS[q.giver].name]] }); }
    const k = JSON.stringify(items.map((i) => [i.id, i.ready, i.lines])); if (k === key) return;
    const prev = new Map(rows.map((r) => [r.id, r.sig])); key = k; list.textContent = ''; rows = [];
    for (const it of items) {
      const arrow = h('i.tk-arrow', { html: '<svg viewBox="0 0 16 16"><path d="M8 1l5 13-5-3-5 3z" fill="currentColor"/></svg>' }), dist = h('span.tk-dist');
      const r = h('button.tk-q' + (it.ready ? '.ready' : it.fresh ? '.fresh' : ''), { onclick: () => U.open('quests') },
        h('span.tk-title', null, h('em', { text: it.name }), dist, arrow),
        it.lines.map(([t, v, ok, f]) => h('span.tk-line' + (ok ? '.ok' : ''), { html: `<span>${esc(t)}</span><b>${esc(v ?? '')}</b>` + (f != null && !ok ? `<i class="tk-prog" style="transform:scaleX(${f})"></i>` : '') })));
      const sig = JSON.stringify(it.lines); if (prev.has(it.id) && prev.get(it.id) !== sig) pulse(r, 'bump'); else if (!prev.has(it.id)) r.classList.add('enter');
      list.append(r); rows.push({ id: it.id, sig, it, arrow, dist });
    }
    el.classList.toggle('none', !items.length); t = 0;
  }
  const mark = () => { dirty = true; };
  bus.on('s:self', (m) => { const p = m.patch; if (p.quests || p.inv || p.level) dirty = true; });
  for (const e of ['s:welcome', 's:quest', 'zone:ready', 's:levelup']) bus.on(e, mark);

  // direção em que a câmera olha, lida da própria matriz (não depende da convenção do core)
  const camYaw = () => { const e = ctx.camera?.matrixWorld?.elements; return e ? Math.atan2(-e[8], -e[10]) : ctx.cam?.yaw ?? 0; };
  let t = 0;
  return {
    update(dt) {
      if (dirty) rebuild();
      t -= dt; if (t > 0) return; t = .15;
      const me = state.me(), s = state.self; if (!me || !s || shut) return;
      for (const r of rows) {
        r.n = (r.n || 0) - 1; if (r.n < 0) { r.n = 8; r.goal = r.it.fresh ? viaPortal(npcPlace(r.it.fresh.giver), state.zone) : questGoal(s, r.it.q, state.zone, me.x, me.z); }
        const g = r.goal; if (!g) { setText(r.dist, ''); setVar(r.arrow, 'opacity', '0'); continue; }
        const dx = g.x - me.x, dz = g.z - me.z, d = Math.hypot(dx, dz), here = d < (g.r || 4);
        setText(r.dist, here ? 'aqui' : Math.round(d) + ' m'); setVar(r.arrow, 'opacity', here ? '0' : '1');
        // relativo à câmera: girar a câmera gira a seta (yaw crescente gira para a esquerda da tela)
        const a = angDiff(camYaw(), Math.atan2(dx, dz)); setVar(r.arrow, 'transform', `rotate(${(-a).toFixed(2)}rad)`);
      }
    }, mark,
  };
}
