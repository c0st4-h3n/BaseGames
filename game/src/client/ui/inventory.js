// Inventário + personagem.
import { h, setText, num, esc, pulse } from './dom.js';
import { art, bust } from './icons.js';
import { ITEMS } from '../../shared/data/items.js';
import { CLASSES } from '../../shared/data/classes.js';
import { BAG_SIZE } from '../../shared/protocol.js';
import { rarityOf, sellPrice, itemOf, compareStats } from './data.js';

const SLOT_NAMES = { weapon: 'Arma', helm: 'Elmo', chest: 'Peitoral' }, SLOT_ICO = { weapon: 'it_sword', helm: 'it_helm', chest: 'it_armor' };

/** Célula de item reaproveitável: atualiza só quando muda. */
export function itemCell(onTap, onHover) {
  const q = h('b.cell-q'), pic = h('span.cell-pic'), up = h('i.cell-up');
  const el = h('button.cell', null, pic, q, up); el._s = null; el._k = '';
  el.addEventListener('click', (e) => { if (el._s) onTap(el._s, el, e); });
  el.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse' && el._s) onHover?.(el._s, el); });
  el.set = (s, better, locked) => {
    const k = s ? `${s.uid}|${s.item}|${s.qty}|${better ? 1 : 0}${locked ? 1 : 0}` : '';
    if (k === el._k) { el._s = s; return false; }
    const fresh = s && (!el._s || el._s.item !== s.item || s.qty > el._s.qty); el._k = k; el._s = s;
    const it = itemOf(s); pic.innerHTML = it ? art(it.icon) : ''; setText(q, s && s.qty > 1 ? String(s.qty) : '');
    el.className = 'cell' + (it ? ' has r-' + it.rarity : '') + (better ? ' better' : '') + (locked ? ' nolvl' : '');
    el.setAttribute('aria-label', it ? it.name + (s.qty > 1 ? ', ' + s.qty : '') : 'Espaço vazio');
    el.style.setProperty('--rc', it ? rarityOf(it).color : 'transparent'); el.style.setProperty('--tint', it ? rarityOf(it).color : '');
    return fresh;
  };
  return el;
}

export function createInventory(U) {
  const { state, bus } = U;
  const win = U.wm.create({ id: 'inventory', title: 'Inventário', icon: 'bag', cls: 'w-inv', onOpen: () => render(true), onClose: () => U.tip.hide(), pos: () => ({ x: Math.max(20, innerWidth - 700), y: Math.max(20, innerHeight * .16) }) });
  const pic = h('div.doll-pic'), who = h('div.doll-who'), stats = h('dl.doll-stats'), gold = h('span.gold'), count = h('span.bag-n');
  const eq = {}; for (const k in SLOT_NAMES) { eq[k] = itemCell((s) => tapEquipped(k, s), (s, el) => U.tip.itemTip(el, itemOf(s), { hint: 'Clique para desequipar' })); }
  const slot = (k) => h('div.eq', null, h('span.eq-bg', { html: art(SLOT_ICO[k]) }), eq[k], h('small', { text: SLOT_NAMES[k] }));
  const cells = Array.from({ length: BAG_SIZE }, () => itemCell(tapBag, hoverBag)); const grid = h('div.grid', { onpointerleave: () => U.tip.hide() }, cells);
  for (const k in eq) eq[k].addEventListener('pointerleave', () => U.tip.hide());
  win.body.append(h('div.inv', null,
    h('div.doll', null, h('div.doll-top', null, pic, who), h('div.doll-eq', null, slot('weapon'), slot('helm'), slot('chest')), stats),
    h('div.bag', null, h('div.bag-top', null, count, gold), grid)));

  const shopOpen = () => U.wm.get('shop')?.isOpen();
  function tapEquipped(k, s) {
    const un = () => { U.send('UNEQUIP', { slot: k }); U.sound('equip'); U.tip.hide(); };
    state.isTouch ? U.tip.card(itemOf(s), {}, [{ label: 'Desequipar', fn: un, primary: true }]) : un();
  }
  function hoverBag(s, el) {
    const it = itemOf(s);
    U.tip.itemTip(el, it, { sell: s.qty, hint: shopOpen() ? (s.qty > 1 ? 'Clique: vender 1 · Shift + clique: vender tudo' : 'Clique para vender') : it.slot ? (state.self.level < it.level ? '' : 'Clique para equipar') : it.type === 'potion' ? 'Clique para usar' : '' });
  }
  function equip(s) {
    const it = itemOf(s);
    if (state.self.level < it.level) { U.sound('error'); return U.notify.error(`${it.name} requer nível ${it.level}`); }
    U.send('EQUIP', { uid: s.uid }); U.sound('equip'); U.tip.hide(); pulse(pic, 'glow');
  }
  const useIt = (s) => { U.send('USE', { uid: s.uid }); U.sound('potion'); };
  function tapBag(s, el, e) {
    const it = itemOf(s);
    if (!state.isTouch) { if (shopOpen()) return sellItem(U, s, e.shiftKey ? s.qty : 1); return it.slot ? equip(s) : it.type === 'potion' ? useIt(s) : undefined; }
    const a = [];
    if (it.slot) a.push({ label: 'Equipar', fn: () => equip(s), primary: true, disabled: state.self.level < it.level });
    if (it.type === 'potion') a.push({ label: 'Usar', fn: () => useIt(s), primary: true });
    U.tip.card(it, { sell: s.qty }, a);
  }

  let dirty = true;
  function render(first) {
    const s = state.self; if (!s || !win.isOpen()) return; dirty = false;
    const look = state.me()?.look || s.look, lk = JSON.stringify(look);
    if (lk !== pic._k) { pic._k = lk; pic.innerHTML = bust(look); }
    who.innerHTML = `<b>${esc(s.name)}</b><span>${CLASSES[s.cls]?.name || ''}</span><span>Nível ${s.level}</span>`;
    for (const k in eq) eq[k].set(s.equip?.[k] || null);
    stats.innerHTML = [['Vida', num(s.maxHp)], ['Vigor', num(s.maxMp)], ['Ataque', num(s.atk)], ['Defesa', num(s.def)], ['Crítico', Math.round(s.crit * 100) + '%'], ['Velocidade', (s.speed || 0).toLocaleString('pt-BR')]].map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
    setText(count, `${s.inv.length} de ${BAG_SIZE} espaços`); gold.innerHTML = art('coin') + `<b>${num(s.gold)}</b>`;
    for (let i = 0; i < BAG_SIZE; i++) {
      const v = s.inv[i] || null, it = itemOf(v); let better = false, no = false;
      if (it?.slot) { no = s.level < it.level; const d = compareStats(s, it).diffs; better = !no && d.length > 0 && d.every(([, x]) => x > 0); }
      if (cells[i].set(v, better, no) && !first) pulse(cells[i], 'gain');
    }
  }
  bus.on('s:self', (m) => { const p = m.patch; if (p.inv || p.equip || p.gold != null || p.level || p.atk != null || p.maxHp || p.def != null) dirty = true; });
  bus.on('s:look', (m) => { if (m.id === state.selfId) dirty = true; });
  return { win, update() { if (dirty && win.isOpen()) render(false); } };
}

/** Vende com confirmação para equipamentos raros ou melhores. */
export function sellItem(U, s, qty) {
  const it = ITEMS[s.item];
  const go = () => { U.send('SELL', { uid: s.uid, qty }); U.sound('sell'); U.tip.hide(); };
  if (['rare', 'epic', 'legendary'].includes(it.rarity)) return U.wm.confirm(`Vender ${it.name} por ${num(sellPrice(it) * qty)} de ouro?`, 'Vender', go);
  go();
}
