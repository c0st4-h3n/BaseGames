// Controles de toque: joystick dinâmico à esquerda, cluster de combate em arco à direita, botões de menu.
import { h, setText, setClass } from './dom.js';
import { ico } from './icons.js';

export function createTouch(U) {
  const { ctx, state, layers, hud } = U;
  // ------------------------------------------------------------ joystick
  const knob = h('i.js-knob'), base = h('div.js-base', null, h('i.js-dir'), knob), zone = h('div.js-zone', null, base);
  let pid = null, ox = 0, oy = 0; const RAD = 52;
  const rest = () => { pid = null; zone.classList.remove('on'); base.style.transform = ''; knob.style.transform = ''; ctx.input?.setJoystick?.(0, 0); };
  zone.addEventListener('pointerdown', (e) => {
    if (pid !== null) return; e.preventDefault(); pid = e.pointerId; try { zone.setPointerCapture(pid); } catch { /* ok */ }
    const r = zone.getBoundingClientRect(); ox = Math.max(r.left + RAD * .7, Math.min(r.right - RAD * .5, e.clientX)); oy = Math.min(r.bottom - RAD * .7, e.clientY);
    base.style.transform = `translate3d(${ox - r.left}px,${oy - r.bottom}px,0)`; zone.classList.add('on'); U.hint?.('move'); move(e);
  });
  function move(e) {
    if (e.pointerId !== pid) return; let dx = e.clientX - ox, dy = e.clientY - oy; const L = Math.hypot(dx, dy);
    if (L > RAD) { dx *= RAD / L; dy *= RAD / L; }
    knob.style.transform = `translate3d(${dx}px,${dy}px,0)`; base.firstChild.style.transform = `rotate(${Math.atan2(dx, -dy)}rad)`; base.firstChild.style.opacity = L > 14 ? 1 : 0;
    const dead = L < 9; ctx.input?.setJoystick?.(dead ? 0 : dx / RAD, dead ? 0 : -dy / RAD);
  }
  zone.addEventListener('pointermove', move);
  for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) zone.addEventListener(t, (e) => { if (e.pointerId === pid) rest(); });
  addEventListener('blur', () => { if (pid !== null) rest(); });
  document.addEventListener('visibilitychange', () => { if (document.hidden && pid !== null) rest(); });

  // ------------------------------------------------------------ cluster em arco
  const at = (el, r, deg) => { const a = deg * Math.PI / 180; el.style.setProperty('--dx', (Math.cos(a) * r).toFixed(1)); el.style.setProperty('--dy', (-Math.sin(a) * r).toFixed(1)); return el; };
  const tgt = h('button.sk.round.tgt', { 'aria-label': 'Trocar alvo', html: ico('target') }); tgt.addEventListener('pointerdown', (e) => { e.preventDefault(); U.sound('click'); ctx.actions?.targetNearest?.(); });
  const cluster = h('div.cluster', null,
    at(hud.skillButton('attack', 0), 0, 0),
    at(hud.skillButton('skill', 1), 88, 183), at(hud.skillButton('skill', 2), 88, 136), at(hud.skillButton('skill', 3), 88, 89),
    at(hud.skillButton('potion', 'potion'), 148, 186), at(hud.skillButton('skill', 4), 150, 159), at(hud.skillButton('skill', 5), 150, 113), at(tgt, 148, 88));
  for (const b of cluster.children) b.classList.add('round');

  // ------------------------------------------------------------ interagir (aparece perto de NPC/portal)
  const iT = h('span'), inter = h('button.inter', { 'aria-label': 'Interagir' }, h('i', { html: '' }), iT);
  inter.addEventListener('click', () => { U.interact(); });

  // ------------------------------------------------------------ menu
  const mb = (icon, label, fn, extra) => h('button.mb', { 'aria-label': label, html: ico(icon), onclick: fn }, extra);
  const chatBtn = mb('chat', 'Chat', () => U.chat.toggle()); chatBtn.append(U.chat.badge);
  const menu = h('div.menu', null, mb('bag', 'Inventário', () => U.toggle('inventory')), mb('book', 'Missões', () => U.toggle('quests')), chatBtn, mb('gear', 'Configurações', () => U.toggle('settings')));
  layers.touch.append(zone, cluster, inter, U.chat.peek); layers.hud.append(menu);

  let last = '';
  return {
    release: () => { if (pid !== null) rest(); },
    updateNear(n) {
      setClass(inter, 'on', !!n); const k = n ? n.kind + n.label : ''; if (k === last || !n) return; last = k;
      inter.firstChild.innerHTML = ico(n.kind === 'portal' ? 'portal' : 'talk'); setText(iT, n.label);
    },
  };
}

/** Botões de menu do PC (canto inferior direito) */
export function createDeskMenu(U) {
  const mb = (icon, label, key, fn) => h('button.mb', { 'aria-label': `${label} (${key})`, title: `${label} (${key})`, html: ico(icon), onclick: fn }, h('kbd', { text: key }));
  const iT = h('span'), inter = h('button.inter', { onclick: () => U.interact() }, h('kbd', { text: 'F' }), iT);
  U.layers.hud.append(h('div.menu', null, mb('bag', 'Inventário', 'I', () => U.toggle('inventory')), mb('book', 'Missões', 'J', () => U.toggle('quests')), mb('map', 'Mapa', 'M', () => U.toggle('map')), mb('gear', 'Configurações', 'Esc', () => U.toggle('settings'))), inter);
  let last = '';
  return { release() {}, updateNear(n) { setClass(inter, 'on', !!n); const k = n ? n.label : ''; if (n && k !== last) { last = k; setText(iT, n.label); } } };
}
