// Chat: abas Tudo / Mundo / Local / Sistema.
import { h, setText, pulse } from './dom.js';
import { ico } from './icons.js';
import { S as SM } from '../../shared/protocol.js';

const TABS = [['all', 'Tudo'], ['world', 'Mundo'], ['say', 'Local'], ['system', 'Sistema']], TAG = { world: 'Mundo', say: 'Local', system: '' }, MAX = 80;
const EMOTES = { acenar: 'wave', aceno: 'wave', comemorar: 'cheer', sentar: 'sit' };

export function createChat(U) {
  const { ctx, state, bus, layers } = U; let tab = 'all', unread = 0, stick = true, open = !state.isTouch, idle = 0;
  const log = h('div.ch-log', { onscroll: () => { stick = log.scrollHeight - log.scrollTop - log.clientHeight < 24; } });
  const tabs = TABS.map(([id, t]) => h('button.tab', { text: t, onclick: () => { tab = id; U.sound('click'); paint(); } }));
  const input = h('input', { type: 'text', maxlength: 120, placeholder: state.isTouch ? 'Escreva para todos…' : 'Enter para conversar', 'aria-label': 'Mensagem', autocomplete: 'off', autocapitalize: 'sentences', enterkeyhint: 'send', spellcheck: false });
  const form = h('form.ch-form', { onsubmit: (e) => { e.preventDefault(); send(); } }, input, h('button.ch-send', { type: 'submit', 'aria-label': 'Enviar', html: ico('send') }));
  const el = h('div.chat', null, h('div.ch-head', null, h('div.tabs', null, tabs), state.isTouch ? h('button.w-x', { 'aria-label': 'Fechar chat', html: ico('close'), onclick: () => setOpen(false) }) : null), log, form);
  (state.isTouch ? layers.win : layers.hud).append(el);
  const badge = h('b.badge'), peek = h('div.ch-peek');

  function paint() { tabs.forEach((b, i) => b.classList.toggle('on', TABS[i][0] === tab)); log.className = 'ch-log f-' + tab; input.placeholder = state.isTouch || document.activeElement === input ? (tab === 'say' ? 'Falar por perto…' : 'Falar com o mundo…') : 'Enter para conversar'; log.scrollTop = log.scrollHeight; }
  function send() {
    const t = input.value.trim(); input.value = ''; if (!state.isTouch) input.blur(); if (!t) return;
    if (t[0] === '/') { const e = EMOTES[t.slice(1).toLowerCase().split(' ')[0]]; if (e) { if (ctx.actions?.emote) ctx.actions.emote(e); else U.send('EMOTE', { name: e }); return; } }
    U.send('CHAT', { text: t[0] === '/' || tab === 'say' ? t : '/m ' + t }); // a sim lê o canal do prefixo stick = true;
  }
  let peekAt = 0;
  function add(m) {
    const ch = m.ch || 'say';
    const row = h('p.ch-' + ch + (m.id && m.id === state.selfId ? '.me' : ''), null, TAG[ch] ? h('i', { text: TAG[ch] }) : null, m.name ? h('b', { text: m.name + ':' }) : null, ' ' + (m.text || ''));
    log.append(row); while (log.childElementCount > MAX) log.firstChild.remove();
    if (stick) log.scrollTop = log.scrollHeight; idle = 0; el.classList.remove('idle');
    if (state.isTouch && !open && ch !== 'system' && m.id !== state.selfId) {
      unread++; setText(badge, unread > 9 ? '9+' : String(unread)); badge.classList.add('on');
      const now = performance.now(); if (now - peekAt > 7000 && !U.wm.any() && !layers.root.classList.contains('hush')) { peekAt = now; peek.textContent = ''; peek.append(h('b', { text: m.name + ': ' }), m.text); pulse(peek, 'show'); }
    }
  }
  bus.on('s:' + SM.CHAT, add);
  function setOpen(v) { if (!state.isTouch) return; if (v) U.wm.closeAll(); open = v; el.classList.toggle('open', v); U.sound(v ? 'open' : 'close'); if (v) { unread = 0; badge.classList.remove('on'); peek.classList.remove('show'); stick = true; paint(); } else input.blur(); }
  input.addEventListener('focus', () => { el.classList.add('focus'); idle = 0; el.classList.remove('idle'); paint(); });
  input.addEventListener('blur', () => { el.classList.remove('focus'); paint(); });
  input.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Escape') { input.value = ''; input.blur(); } });
  el.addEventListener('pointerenter', () => { idle = 0; el.classList.remove('idle'); });
  paint();
  return { el, badge, peek, focus() { if (state.isTouch) setOpen(true); setTimeout(() => input.focus(), 0); }, isOpen: () => state.isTouch && open, close: () => setOpen(false), toggle: () => setOpen(!open), system: (text) => add({ ch: 'system', text }),
    update(dt) { if (!state.isTouch && document.activeElement !== input && (idle += dt) > 14) el.classList.add('idle'); } };
}
