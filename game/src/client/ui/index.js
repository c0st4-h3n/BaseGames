// Interface do Véu de Cinzas. API: init(ctx), update(dt). Preenche ctx.ui (ver docs/CONTRACTS.md).
import { h } from './dom.js';
import { C, INTERACT_RANGE } from '../../shared/protocol.js';
import { NPCS } from '../../shared/data/npcs.js';
import { ZONES } from '../../shared/data/zones.js';
import { createWM } from './wm.js';
import { createTip } from './tip.js';
import { createHud } from './hud.js';
import { createMaps } from './minimap.js';
import { createTracker } from './tracker.js';
import { createChat } from './chat.js';
import { createNotify } from './notify.js';
import { createInventory } from './inventory.js';
import { createNpc } from './npc.js';
import { createJournal } from './quests.js';
import { createSettings } from './settings.js';
import { createTouch, createDeskMenu } from './touch.js';
import { createStart } from './start.js';
import { updatePortraits } from './preview.js';

let U = null, playing = false;

export async function init(ctx) {
  const { state, bus } = ctx, touch = !!state.isTouch, root = ctx.uiRoot;
  root.className = 'vui ' + (touch ? 'touch' : 'desk');
  const layers = { root }; for (const k of ['fx', 'hud', 'touch', 'note', 'win', 'over', 'tip', 'start']) root.append((layers[k] = h('div.layer.l-' + k)));
  U = {
    ctx, state, bus, layers,
    sound: (name) => bus.emit('ui:sound', { name }),
    send: (type, data) => ctx.net?.send?.({ t: C[type], ...data }),
    open: (id) => { if (!playing) return; if (touch) U.chat.isOpen() && U.chat.close(); U.wm.get(id)?.open(); },
    toggle: (id) => { if (!playing) return; if (touch) U.chat.isOpen() && U.chat.close(); U.wm.get(id)?.toggle(); },
    clearTarget() { if (ctx.actions?.setTarget) ctx.actions.setTarget(0); else { state.targetId = 0; U.send('TARGET', { id: 0 }); bus.emit('target:changed', { id: 0 }); } },
    interact() { if (ctx.actions?.interact) ctx.actions.interact(); else if (near?.kind === 'npc') bus.emit('npc:interact', { id: near.id, npc: near.def }); },
  };
  U.wm = createWM(U); U.tip = createTip(U); U.notify = createNotify(U); U.hud = createHud(U); U.maps = createMaps(U); U.tracker = createTracker(U); U.chat = createChat(U);
  U.inv = createInventory(U); U.npc = createNpc(U); U.journal = createJournal(U); U.settings = createSettings(U);
  U.ctl = touch ? createTouch(U) : createDeskMenu(U); U.start = createStart(U);
  if (touch) coach();

  ctx.ui = {
    startScreen: U.start.startScreen,
    toast: U.notify.toast,
    isOpen: () => U.start.visible() || U.wm.blocking() || U.chat.isOpen() || !!state.self?.dead,
    open: U.open, closeAll: () => U.wm.closeAll(),
  };
  bus.on('zone:ready', () => { playing = true; root.classList.add('playing'); });
  bus.on('zone:loading', () => U.ctl.release());
  bus.on('s:die', (m) => { if (m.id === state.selfId) U.ctl.release(); });

  // nada de menu de contexto, pinça ou zoom por toque duplo sobre o jogo
  const no = (e) => { if (!e.target.closest?.('input,textarea')) e.preventDefault(); };
  root.addEventListener('contextmenu', no); if (touch) document.addEventListener('contextmenu', no);
  for (const t of ['gesturestart', 'gesturechange', 'dblclick']) document.addEventListener(t, no, { passive: false });
  root.addEventListener('selectstart', no); root.addEventListener('dragstart', no);
  addEventListener('keydown', onKey);
}

function onKey(e) {
  const t = e.target; if (t && (t.tagName === 'INPUT' && t.type !== 'range' || t.tagName === 'TEXTAREA')) return;
  if (!playing || e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.code, { hud, wm } = U;
  if (k === 'Space') { e.preventDefault(); if (!e.repeat) hud.pressAttack(); return; }
  if (e.repeat) return;
  if (/^(Digit|Numpad)[1-5]$/.test(k)) return hud.press(+k.slice(-1));
  switch (k) {
    case 'KeyF': case 'KeyE': U.interact(); break;
    case 'KeyQ': hud.pressPotion(); break;
    case 'KeyI': case 'KeyB': U.toggle('inventory'); break;
    case 'KeyJ': case 'KeyL': U.toggle('quests'); break;
    case 'KeyM': U.toggle('map'); break;
    case 'KeyH': U.toggle('help'); break;
    case 'Enter': case 'NumpadEnter': if (t?.tagName === 'BUTTON' && t.closest('.win,.confirm,.death')) return; e.preventDefault(); U.chat.focus(); break;
    case 'Escape':
      if (U.tip.hasSheet()) U.tip.closeSheet(); else if (U.chat.isOpen()) U.chat.close(); else if (wm.closeTop()) { /* fechou */ } else if (U.state.targetId) U.clearTarget(); else U.open('settings');
      break;
    default: return;
  }
}

/** Dica única no primeiro uso do celular: onde ficam andar e câmera. */
function coach() {
  let seen = false; try { seen = localStorage.getItem('vdc.coach') === '1'; } catch { /* ok */ }
  if (seen) return;
  const el = h('div.coach', null, h('span.co-l', null, h('i'), 'Arraste para andar'), h('span.co-r', null, h('i'), 'Arraste para olhar em volta')); U.layers.touch.append(el);
  U.hint = () => { U.hint = null; try { localStorage.setItem('vdc.coach', '1'); } catch { /* ok */ } setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 500); }, 1800); };
}

let near = null, nearT = 0;
function findNear() {
  const { state } = U, me = state.me(); if (!me || state.self?.dead) return null;
  let best = null, bd = INTERACT_RANGE;
  for (const e of state.ents.values()) { if (e.kind !== 'npc') continue; const d = Math.hypot(e.x - me.x, e.z - me.z); if (d < bd) { bd = d; best = { kind: 'npc', id: e.id, def: e.def, label: 'Falar com ' + (NPCS[e.def]?.name || e.name) }; } }
  if (!best) for (const po of ZONES[state.zone]?.portals || []) if (Math.hypot(po.x - me.x, po.z - me.z) < po.r + 6) best = { kind: 'portal', id: po.id, label: 'Ir para ' + po.name };
  return best;
}

export function update(dt) {
  if (!U || !playing) return;
  const now = performance.now();
  U.hud.update(dt, now); U.maps.update(dt); U.tracker.update(dt); U.chat.update(dt); U.notify.update(dt); U.inv.update(); U.npc.update(dt); U.journal.update(); updatePortraits(dt);
  if ((nearT -= dt) <= 0) { nearT = .2; near = findNear(); U.ctl.updateNear(U.wm.blocking() ? null : near); }
}
