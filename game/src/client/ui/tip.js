// Tooltip de itens e habilidades (PC) e cartão de item com ações (celular).
import { h, esc, num } from './dom.js';
import { art } from './icons.js';
import { STAT_NAMES, TYPE_NAMES, statVal, rarityOf, sellPrice, compareStats } from './data.js';
import { activeQuests } from './data.js';
import { canEquip } from '../../shared/data/items.js';
import { CLASSES } from '../../shared/data/classes.js';

export function itemHTML(U, it, { price, sell, hint } = {}) {
  const s = U.state.self, r = rarityOf(it);
  let o = `<div class="it-head" style="--rc:${r.color}"><span class="it-ico">${art(it.icon)}</span><span><b class="it-name">${esc(it.name)}</b><small><em>${r.name}</em> · ${TYPE_NAMES[it.type]}</small></span></div>`;
  if (it.stats) o += '<ul class="it-stats">' + Object.entries(it.stats).map(([k, v]) => `<li><b>+${statVal(k, v)}</b> ${STAT_NAMES[k]}</li>`).join('') + '</ul>';
  if (it.heal) o += `<p class="it-use">Restaura <b>${it.heal}</b> de vida. Recarga de ${it.cd / 1000} s.</p>`;
  if (it.mana) o += `<p class="it-use">Restaura <b>${it.mana}</b> de vigor. Recarga de ${it.cd / 1000} s.</p>`;
  if (it.cls && s) o += canEquip(it, s.cls) ? '' : `<p class="it-req no">Só para ${esc(CLASSES[it.cls]?.name || 'outra classe')}</p>`;
  if (it.slot && it.level > 1) o += `<p class="it-req ${s && s.level < it.level ? 'no' : ''}">Requer nível ${it.level}</p>`;
  if (it.slot && s && canEquip(it, s.cls) && s.equip?.[it.slot]?.item !== it.id) {
    const { eq, diffs } = compareStats(s, it);
    if (diffs.length) o += `<div class="it-cmp"><small>${eq ? 'No lugar de ' + esc(eq.name) : 'Espaço vazio'}</small>` + diffs.map(([k, d]) => `<span class="${d > 0 ? 'up' : 'dn'}">${d > 0 ? '▲' : '▼'} ${statVal(k, Math.abs(d))} ${STAT_NAMES[k]}</span>`).join('') + '</div>';
  }
  if (it.desc && !it.heal && !it.mana) o += `<p class="it-desc">${esc(it.desc)}</p>`;
  if (s && it.type === 'material') { const q = activeQuests(s).find(({ q }) => q.objectives.some((b) => b.item === it.id)); if (q) o += `<p class="it-quest">Item de missão: ${esc(q.q.name)}</p>`; }
  if (price != null) o += `<p class="it-price">${art('coin')}<b class="${s && s.gold < price ? 'no' : ''}">${num(price)}</b></p>`;
  else o += `<p class="it-price sell">${art('coin')}Venda: <b>${num(sellPrice(it))}</b>${sell > 1 ? ` cada · ${num(sellPrice(it) * sell)} no total` : ''}</p>`;
  if (hint) o += `<p class="it-hint">${esc(hint)}</p>`;
  return o;
}

export function createTip(U) {
  const { layers } = U;
  const el = h('div.tip.frame'); el.hidden = true; layers.tip.append(el);
  let sheet = null;
  function show(anchor, html, rc) {
    el.innerHTML = html; el.hidden = false; el.style.setProperty('--rc', rc || 'var(--line)');
    const a = anchor.getBoundingClientRect(), w = el.offsetWidth, t = el.offsetHeight;
    let x = a.right + 10, y = a.top - 6;
    if (x + w > innerWidth - 8) x = a.left - w - 10;
    if (anchor.closest('.bar-dock')) { x = a.left + a.width / 2 - w / 2; y = a.top - t - 12; }
    el.style.left = Math.max(8, Math.min(innerWidth - w - 8, x)) + 'px'; el.style.top = Math.max(8, Math.min(innerHeight - t - 8, y)) + 'px';
  }
  function closeSheet() { if (!sheet) return; const s = sheet; sheet = null; s.classList.add('closing'); setTimeout(() => s.remove(), 160); }
  return {
    itemTip(anchor, it, opt) { show(anchor, itemHTML(U, it, opt), rarityOf(it).color); },
    showSkill(anchor, b) {
      const s = U.state.self; if (!b.sk) return show(anchor, `<b class="sk-tt">Poção de vida</b><p class="it-use">Bebe a poção mais adequada do seu inventário.</p>`);
      const k = b.sk, u = b.kind === 'skill' ? U.hud.unlockOf(b.slot) : 1;
      show(anchor, `<b class="sk-tt">${esc(k.name)}</b><p class="sk-meta">${k.mp ? `<span class="mp">${k.mp} de vigor</span>` : ''}<span>${(k.cd / 1000).toLocaleString('pt-BR')} s de recarga</span>${k.range ? `<span>${k.range.toLocaleString('pt-BR')} m</span>` : ''}</p><p class="it-use">${esc(k.desc)}</p>` + (s && s.level < u ? `<p class="it-req no">Disponível no nível ${u}</p>` : ''));
    },
    hide() { el.hidden = true; },
    /** Cartão de item (toque). actions: [{label, fn, primary, disabled}] */
    card(it, opt, actions) {
      closeSheet(); U.sound('click');
      const box = h('div.card.frame', { style: { '--rc': rarityOf(it).color } }, h('div.card-in', { html: itemHTML(U, it, opt) }), h('div.card-act', null,
        actions.map((a) => h('button.btn' + (a.primary ? '.primary' : ''), { text: a.label, disabled: a.disabled, onclick: () => { closeSheet(); a.fn(); } })), h('button.btn.ghost', { text: 'Voltar', onclick: () => { U.sound('click'); closeSheet(); } })));
      sheet = h('div.card-wrap', { onclick: (e) => { if (e.target === sheet) closeSheet(); } }, box); layers.tip.append(sheet);
    },
    closeSheet, hasSheet: () => !!sheet,
  };
}
