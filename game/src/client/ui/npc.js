// Diálogo de NPC (missões, histórias, loja).
import { h, num, esc } from './dom.js';
import { art, ico, bust } from './icons.js';
import { portrait } from './preview.js';
import { ITEMS, resolveItem } from '../../shared/data/items.js';
import { INTERACT_RANGE } from '../../shared/protocol.js';
import { NPCS, QUESTS, npcQuestLists, objectiveProgress } from '../../shared/questlogic.js';
import { rarityOf, sellPrice, itemOf, activeQuests, STAT_NAMES, statVal } from './data.js';
import { sellItem } from './inventory.js';

export function objectivesHTML(self, q, accepted = true) {
  return '<ul class="obj">' + q.objectives.map((o, i) => { const [a, b] = objectiveProgress(self, q, i), ok = accepted && a >= b; return `<li class="${ok ? 'ok' : ''}"><span>${ok ? ico('check') : '<i></i>'}${esc(o.text)}</span><b>${accepted ? `${a}/${b}` : b}</b></li>`; }).join('') + '</ul>';
}
export function rewardsEl(U, q) {
  const r = q.rewards;
  return h('div.rew', null, h('small', { text: 'Recompensas' }), h('div.rew-row', null,
    r.xp ? h('span.rew-c.xp', { html: `<b>${num(r.xp)}</b> XP` }) : null, r.gold ? h('span.rew-c', { html: art('coin') + `<b>${num(r.gold)}</b>` }) : null,
    r.items.map((v) => { const it = ITEMS[resolveItem(v.item, U.state.self?.cls)]; if (!it) return null; const c = rarityOf(it).color; const el = h('button.rew-i', { style: { '--rc': c, '--tint': c }, html: `<span>${art(it.icon)}</span><em>${esc(it.name)}${v.qty > 1 ? ' ×' + v.qty : ''}</em>`, onclick: () => { if (U.state.isTouch) U.tip.card(it, {}, []); } });
      el.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') U.tip.itemTip(el, it, {}); }); el.addEventListener('pointerleave', () => U.tip.hide()); return el; })));
}

export function createNpc(U) {
  const { state, bus } = U;
  let npc = null, entId = 0, view = { k: 'main' }, dirty = false;
  const leftPos = () => ({ x: Math.max(20, Math.min(innerWidth * .06, 90)), y: Math.max(20, innerHeight * .2) });
  const win = U.wm.create({ id: 'npc', title: '', cls: 'w-npc', blocking: true, pos: leftPos, onOpen: () => render(), onClose: () => U.tip.hide() });
  const shop = createShop(U, leftPos, () => npc, () => entId);

  bus.on('npc:interact', ({ id, npc: n }) => {
    const def = typeof n === 'string' ? NPCS[n] : NPCS[n?.def || n?.id] || NPCS[state.ents.get(id)?.def]; if (!def || !state.self) return;
    npc = def; entId = id; shop.win.close(true);
    const l = npcQuestLists(state.self, npc.id); view = l.ready.length === 1 ? { k: 'quest', q: l.ready[0], m: 'ready' } : { k: 'main' };
    win.open();
  });
  const go = (v) => { view = v; U.sound('click'); U.tip.hide(); render(); };

  function render() {
    dirty = false; const s = state.self; if (!npc || !s) return;
    win.setTitle(npc.name); const b = win.body; b.textContent = ''; b.scrollTop = 0;
    const face = h('div.npc-face'); b.append(h('div.npc-head', null, face, h('div', null, h('b', { text: npc.name }), h('span', { text: npc.title || 'Vigília de Cinzalva' }))));
    portrait(face, { look: npc.look }, bust(npc.look));
    const speech = (t) => h('blockquote.speech', { text: t });
    const opt = (cls, ic, t, sub, fn) => h('button.opt.' + cls, { onclick: fn }, h('span.opt-i', { html: ic }), h('span.opt-t', null, h('b', { text: t }), sub ? h('small', { text: sub }) : null), h('span.opt-go', { html: ico('next') }));
    const foot = (...k) => h('div.w-foot', null, k);
    const l = npcQuestLists(s, npc.id);
    if (view.k === 'main') {
      const o = [];
      for (const q of l.ready) o.push(opt('ready', '<i>?</i>', q.name, 'Pronta para entregar', () => go({ k: 'quest', q, m: 'ready' })));
      for (const q of l.available) o.push(opt('new', '<i>!</i>', q.name, q.repeatable ? 'Missão repetível' : 'Nova missão', () => go({ k: 'quest', q, m: 'new' })));
      for (const q of l.active) o.push(opt('active', '<i>?</i>', q.name, 'Em andamento', () => go({ k: 'quest', q, m: 'active' })));
      if (npc.shop) o.push(opt('svc', ico('shop'), 'Loja', 'Comprar e vender', () => { win.close(true); shop.open(); }));
      if (npc.lore) o.push(opt('svc', ico('lore'), 'Histórias', 'Ouvir sobre Cinzalva e o bosque', () => go({ k: 'lore', i: 0 })));
      for (const id of npc.quests || []) { const q = QUESTS[id]; if (q && q.giver === npc.id && !s.quests[id] && s.level < q.level && (!q.requires || s.quests[q.requires]?.state === 'done')) o.push(h('p.opt-soon', { html: ico('lock') + `${esc(q.name)}: disponível no nível ${q.level}` })); }
      b.append(speech(npc.greet), h('div.opts', null, o), foot(h('button.btn.wide', { text: 'Despedir-se', onclick: () => win.close() })));
    } else if (view.k === 'lore') {
      const i = view.i, n = npc.lore.length;
      b.append(speech(npc.lore[i]), h('div.lore-dots', { html: npc.lore.map((_, k) => `<i class="${k === i ? 'on' : ''}"></i>`).join('') }),
        foot(h('button.btn', { text: 'Voltar', onclick: () => go({ k: 'main' }) }), h('button.btn.primary', { text: i < n - 1 ? 'Continuar' : 'Ouvir de novo', onclick: () => go({ k: 'lore', i: (i + 1) % n }) })));
    } else {
      const { q } = view; let m = view.m;
      if (m === 'active' && l.ready.includes(q)) m = 'ready'; else if (m === 'ready' && !l.ready.includes(q)) m = 'active';
      b.append(h('h3.q-name', { text: q.name }), speech(m === 'new' ? q.intro : m === 'ready' ? q.outro : q.progress), h('div', { html: objectivesHTML(s, q, m !== 'new') }), rewardsEl(U, q));
      const back = h('button.btn', { text: 'Voltar', onclick: () => go({ k: 'main' }) });
      if (m === 'new') b.append(foot(back, h('button.btn.primary', { text: 'Aceitar missão', onclick: () => { U.send('QUEST_ACCEPT', { id: q.id }); U.sound('quest_accept'); after(); } })));
      else if (m === 'ready') b.append(foot(back, h('button.btn.primary', { text: 'Entregar', onclick: () => { U.send('QUEST_TURNIN', { id: q.id }); U.sound('quest_done'); after(); } })));
      else b.append(foot(back));
    }
  }
  // depois de aceitar/entregar: volta à conversa se ainda houver o que fazer, senão fecha
  function after() {
    const id = view.q.id, l = npcQuestLists(state.self, npc.id);
    const more = [...l.ready, ...l.available].some((q) => q.id !== id); view = { k: 'main' };
    if (more || !state.isTouch) setTimeout(() => { if (win.isOpen()) render(); }, 160); else win.close(true);
  }
  bus.on('s:self', (m) => { if (m.patch.quests || m.patch.inv || m.patch.level) dirty = true; });
  bus.on('s:quest', () => { dirty = true; });
  bus.on('zone:loading', () => { win.close(true); shop.win.close(true); });
  let t = 0;
  return {
    update(dt) {
      if (dirty && win.isOpen()) render();
      shop.update();
      t -= dt; if (t > 0) return; t = .4;
      if (!win.isOpen() && !shop.win.isOpen()) return;
      const me = state.me(), e = state.ents.get(entId); if (me && e && Math.hypot(me.x - e.x, me.z - e.z) > INTERACT_RANGE + 4) { win.close(); shop.win.close(true); }
    },
  };
}

function createShop(U, pos, getNpc) {
  const { state, bus } = U; let tab = 'buy', dirty = false;
  const win = U.wm.create({ id: 'shop', title: 'Loja', icon: 'shop', cls: 'w-shop', blocking: true, pos, onOpen: () => render(), onClose: () => U.tip.hide() });
  const gold = h('span.gold'), list = h('div.shop-list', { onpointerleave: () => U.tip.hide() });
  const mk = (id, t) => h('button.tab', { text: t, onclick: () => { tab = id; U.sound('click'); list.scrollTop = 0; render(); } }); const tb = mk('buy', 'Comprar'), ts = mk('sell', 'Vender');
  win.body.append(h('div.shop-top', null, h('div.tabs', null, tb, ts), gold), list);

  function row(it, sub, price, afford, acts, qty, tipOpt) {
    const c = rarityOf(it).color;
    const el = h('div.sr' + (afford ? '' : '.poor'), { style: { '--rc': c, '--tint': c } },
      h('button.sr-ico', { 'aria-label': 'Detalhes de ' + it.name, html: art(it.icon) + (qty > 1 ? `<b class="cell-q">${qty}</b>` : ''), onclick: () => { if (state.isTouch) U.tip.card(it, tipOpt, []); } }),
      h('div.sr-t', null, h('b', { text: it.name }), h('small', { html: sub })), h('span.sr-p', { html: art('coin') + num(price) }), h('div.sr-a', null, acts));
    el.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') U.tip.itemTip(el, it, tipOpt); });
    return el;
  }
  const sub = (it, s) => { const a = it.stats ? Object.entries(it.stats).map(([k, v]) => `+${statVal(k, v)} ${STAT_NAMES[k]}`).join(', ') : it.heal ? `Restaura ${it.heal} de vida` : it.mana ? `Restaura ${it.mana} de vigor` : it.desc; return esc(a) + (it.level > 1 ? ` · <em class="${s.level < it.level ? 'no' : ''}">Nível ${it.level}</em>` : ''); };
  function render() {
    dirty = false; const s = state.self, npc = getNpc(); if (!s || !npc || !win.isOpen()) return;
    win.setTitle('Loja de ' + npc.name.split(' ')[0]); gold.innerHTML = art('coin') + `<b>${num(s.gold)}</b>`;
    tb.classList.toggle('on', tab === 'buy'); ts.classList.toggle('on', tab === 'sell');
    const top = list.scrollTop; list.textContent = '';
    if (tab === 'buy') {
      const buy = (it, n) => { if (s.gold < it.price * n) { U.sound('error'); return U.notify.error('Ouro insuficiente'); } U.send('BUY', { npc: npc.id, item: it.id, qty: n }); U.sound('buy'); };
      for (const id of new Set(npc.shop.map((v) => resolveItem(v, s.cls)))) { const it = ITEMS[id]; if (!it) continue; const ok = s.gold >= it.price; list.append(row(it, sub(it, s), it.price, ok, [
        h('button.btn.sm' + (ok ? '.primary' : ''), { text: 'Comprar', onclick: () => buy(it, 1) }), it.stack > 1 ? h('button.btn.sm' + (s.gold >= it.price * 5 ? '' : '.dim'), { text: '×5', 'aria-label': 'Comprar 5', onclick: () => buy(it, 5) }) : null], 1, { price: it.price })); }
    } else {
      const need = new Set(activeQuests(s).flatMap(({ q }) => q.objectives.map((o) => o.item)));
      const mats = s.inv.filter((v) => itemOf(v)?.type === 'material' && !need.has(v.item) && v.item !== 'morvak_heart');
      if (mats.length) { const t = mats.reduce((n, v) => n + sellPrice(itemOf(v)) * v.qty, 0); list.append(h('button.btn.wide.mats', { html: `Vender todos os materiais ${art('coin')}<b>${num(t)}</b>`, onclick: () => { for (const v of mats) U.send('SELL', { uid: v.uid, qty: v.qty }); U.sound('sell'); } })); }
      for (const v of s.inv) { const it = itemOf(v); if (!it) continue; list.append(row(it, need.has(v.item) ? '<em class="need">Necessário para uma missão</em>' : sub(it, s), sellPrice(it), true, [
        h('button.btn.sm', { text: 'Vender', onclick: () => sellItem(U, v, 1) }), v.qty > 1 ? h('button.btn.sm', { text: 'Tudo', onclick: () => sellItem(U, v, v.qty) }) : null], v.qty, { sell: v.qty })); }
      if (!s.inv.length) list.append(h('p.empty', { text: 'Nada para vender. Volte com o que encontrar no bosque.' }));
    }
    list.scrollTop = top;
  }
  bus.on('s:self', (m) => { const p = m.patch; if (p.inv || p.gold != null || p.level) dirty = true; });
  return { win, open() { tab = 'buy'; win.open(); }, update() { if (dirty && win.isOpen()) render(); } };
}
