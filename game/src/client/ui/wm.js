// Gerenciador de janelas: arrastáveis no PC; folha inferior / tela cheia no celular.
import { h } from './dom.js';
import { ico } from './icons.js';

export function createWM(U) {
  const { layers, state } = U;
  const all = new Map(); const stack = [];
  const scrim = h('div.scrim', { onclick: () => closeTop() }); layers.win.append(scrim);
  let z = 1;
  const sync = () => { scrim.classList.toggle('on', state.isTouch ? stack.length > 0 : stack.some((w) => w.modal)); layers.root.classList.toggle('win-open', stack.length > 0); };

  function create({ id, title, icon, cls = '', onOpen, onClose, modal = false, blocking = false, pos }) {
    const tEl = h('h2', { text: title });
    const bar = h('header.w-bar', null, icon ? h('span.w-ico', { html: ico(icon) }) : null, tEl, h('button.w-x', { 'aria-label': 'Fechar', html: ico('close'), onclick: () => w.close() }));
    const body = h('div.w-body');
    const el = h('section.win.frame.' + cls, { role: 'dialog', 'aria-label': title }, bar, body);
    el.hidden = true; layers.win.append(el);
    let px = null, py = null, tm = 0;
    const w = {
      id, el, body, bar, modal, blocking,
      isOpen: () => stack.includes(w),
      setTitle(t) { tEl.textContent = t; el.setAttribute('aria-label', t); },
      open(arg) {
        if (state.isTouch) for (const o of stack.slice()) if (o !== w) o.close(true);
        const was = w.isOpen(); if (was) stack.splice(stack.indexOf(w), 1); stack.push(w);
        clearTimeout(tm); el.hidden = false; el.classList.remove('closing'); el.style.zIndex = ++z;
        onOpen?.(arg); sync();
        if (!was) { el.classList.remove('opening'); void el.offsetWidth; el.classList.add('opening'); U.sound('open'); }
        if (!state.isTouch) { if (px == null) { const p = pos?.() || {}; px = p.x ?? Math.round((innerWidth - el.offsetWidth) / 2); py = p.y ?? Math.round((innerHeight - el.offsetHeight) * .38); } place(); }
      },
      close(silent) {
        const i = stack.indexOf(w); if (i < 0) return; stack.splice(i, 1); U.tip?.hide();
        el.classList.remove('opening'); el.classList.add('closing'); tm = setTimeout(() => { el.hidden = true; }, 150);
        if (el.contains(document.activeElement)) document.activeElement.blur();
        onClose?.(); sync(); if (!silent) U.sound('close');
      },
      toggle(a) { w.isOpen() ? w.close() : w.open(a); },
    };
    function place() {
      px = Math.max(8 - el.offsetWidth * .5, Math.min(innerWidth - el.offsetWidth * .5, px)); py = Math.max(6, Math.min(innerHeight - 60, py));
      el.style.left = px + 'px'; el.style.top = py + 'px';
    }
    el.addEventListener('pointerdown', () => { if (!state.isTouch && stack[stack.length - 1] !== w && w.isOpen()) { stack.splice(stack.indexOf(w), 1); stack.push(w); el.style.zIndex = ++z; } });
    bar.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button')) return;
      const sx = e.clientX, sy = e.clientY, ox = px, oy = py; bar.setPointerCapture(e.pointerId);
      const mv = (ev) => { if (ev.pointerId !== e.pointerId) return; if (state.isTouch) { el.style.translate = `0 ${Math.max(0, ev.clientY - sy)}px`; } else { px = ox + ev.clientX - sx; py = oy + ev.clientY - sy; place(); } };
      const up = (ev) => { if (ev.pointerId !== e.pointerId) return; bar.removeEventListener('pointermove', mv); bar.removeEventListener('pointerup', up); bar.removeEventListener('pointercancel', up); if (state.isTouch) { el.style.translate = ''; if (ev.type === 'pointerup' && ev.clientY - sy > 70) w.close(); } };
      bar.addEventListener('pointermove', mv); bar.addEventListener('pointerup', up); bar.addEventListener('pointercancel', up);
    });
    all.set(id, w); return w;
  }
  function closeTop() { const w = stack[stack.length - 1]; if (!w) return false; w.close(); return true; }
  addEventListener('resize', () => { if (!state.isTouch) for (const w of stack) w.open(); });

  // Confirmação própria (window.confirm não funciona no artifact)
  function confirm(text, yes, fn) {
    const close = () => { box.classList.add('closing'); setTimeout(() => box.remove(), 140); };
    const box = h('div.confirm', { onclick: (e) => { if (e.target === box) close(); } }, h('div.confirm-box.frame', { role: 'alertdialog' }, h('p', { text }), h('div.row', null,
      h('button.btn', { text: 'Cancelar', onclick: () => { U.sound('click'); close(); } }), h('button.btn.primary', { text: yes, onclick: () => { close(); fn(); } }))));
    layers.tip.append(box); return close;
  }
  return { create, get: (id) => all.get(id), closeTop, confirm, any: () => stack.length > 0,
    /** Bloqueia cliques no mundo? No celular, qualquer janela; no PC só as de conversa (as demais flutuam sobre o jogo). */
    blocking: () => stack.length > 0 && (state.isTouch || stack.some((w) => w.blocking)),
    closeAll() { for (const w of stack.slice()) w.close(true); } };
}
