// Traduz eventos do jogo (barramento) em sons. Nenhum handler lança exceção: dados faltando = silêncio.
import { MONSTERS } from '../../shared/data/monsters.js';
import { ITEMS } from '../../shared/data/items.js';

const RANK = { common: 0, uncommon: 1, rare: 2, epic: 3, legendary: 4 };
const FAMILIES = new Set(['beast', 'insect', 'bone', 'spirit', 'wood', 'giant']);
const UI = { click: 'ui_click', open: 'ui_open', close: 'ui_close', equip: 'ui_equip', buy: 'ui_buy', sell: 'ui_sell', error: 'ui_error', quest_accept: 'ui_quest_accept', quest_done: '*quest', potion: 'ui_potion' };
// habilidade → [som, antecedência em s em relação ao instante do golpe]
const SWING = { basic: ['sw_basic', 0.11], cleave: ['sw_cleave', 0.16], execute: ['sw_execute', 0.1] };

/** @param {{ctx:object, sfx:()=>import('./sfx.js').SfxPlayer|null, music:()=>import('./music.js').Music|null, bossDown:()=>void, combat:()=>void}} A */
export function wireEvents(A) {
  const { bus, state } = A.ctx; const ent = (id) => state.ents.get(id) || null; const isMe = (id) => id === state.selfId && id > 0;
  const play = (name, o) => { const s = A.sfx(); return s ? s.play(name, o) : null; };
  const family = (e) => { const f = MONSTERS[e?.def]?.sfx; return FAMILIES.has(f) ? f : null; };
  const at = (e, o = {}) => (e ? { x: e.x, z: e.z, ...o } : o);
  /** som de outra pessoa/monstro longe da ação do jogador é mais baixo e pode ser roubado. */
  const other = (o, v = 0.5) => { o.vol = (o.vol ?? 1) * v; o.prio = 0; return o; };
  const cool = new Map(); const ready = (key, ms) => { const n = performance.now(); if (n - (cool.get(key) ?? -1e9) < ms) return false; cool.set(key, n); if (cool.size > 200) for (const [k, t] of cool) if (n - t > 5000) cool.delete(k); return true; };
  const lastCast = new Map(); const pending = []; // avisos de área em curso (canceláveis se o monstro morrer)
  let zoned = false, wasDead = false;
  const on = (type, fn) => bus.on(type, (m) => { try { fn(m || {}); } catch (e) { if (ready('err' + type, 10000)) console.warn('[audio]', type, e); } });

  function swing(skill, e, mine, delay) { const s = SWING[skill]; if (!s) return; const o = at(e, { delay: Math.max(0, delay - s[1]), pitch: skill === 'basic' && e?.look?.gear?.weapon?.startsWith?.('great') ? 0.84 : 1 }); play(s[0], mine ? o : other(o, 0.45)); }

  on('s:cast', (m) => {
    const e = ent(m.src), mine = isMe(m.src), p = at(e, e ? {} : { x: m.x, z: m.z }), w = (m.ms || 0) / 1000; const O = (o = {}) => (mine ? { ...p, ...o } : other({ ...p, ...o }, 0.5));
    if (e?.kind === 'mob') {
      const f = family(e); if (m.skill === 'morvak_enrage') play('boss_enrage', { ...p, gap: 1500 }); else if (m.skill === 'morvak_summon') play('boss_summon', { ...p, exact: 1, pitch: 1.36 / Math.max(0.6, w || 1.2), gap: 1500 });
      else if (f && e.def !== 'dummy') { const near = isMe(m.dst) || e.id === state.targetId; const o = { ...p, delay: Math.max(0, w * 0.45 - 0.08) }; play(f + '_attack', near ? o : other(o, 0.55)); } return;
    }
    lastCast.set(m.src, performance.now());
    switch (m.skill) {
      case 'charge': play('sw_charge', O()); break; case 'whirl': play('sw_whirl', O({ delay: Math.max(0, w - 0.1), exact: 1 })); break; case 'warcry': play('sw_warcry', O({ delay: w * 0.35 })); break;
      case 'execute': play('sw_execute_rise', O({ pitch: 0.55 / Math.max(0.3, w || 0.55), exact: 1 })); swing('execute', e, mine, w || 0.55); break;
      default: swing(m.skill, e, mine, w || 0.28);
    }
  });
  // o golpe já foi agendado pelo s:cast; isto cobre balanços que só existem na animação
  on('fx:swing', (m) => { if (performance.now() - (lastCast.get(m.id) ?? -1e9) < 1300) return; const e = ent(m.id); if (e && e.kind !== 'mob') swing(SWING[m.skill] ? m.skill : 'basic', e, isMe(m.id), 0.1); });

  on('s:hit', (m) => {
    const d = ent(m.dst), s = ent(m.src), mine = isMe(m.src), me = isMe(m.dst), inv = mine || me; const O = (o = {}) => (inv ? at(d, o) : other(at(d, o), 0.42)); if (!d) return;
    if ((mine && d.kind === 'mob') || (me && s?.kind === 'mob')) A.combat(d.def === 'dummy');
    if (m.kind === 'heal') { if (ready('heal' + m.dst, 700)) play('heal', O()); return; } if (m.kind === 'miss') { play('miss', O()); return; }
    if (m.kind === 'poison') { play('hit_poison', O({ gap: 120 })); return; } if (m.kind === 'magic') play('hit_magic', O()); else if (d.kind === 'mob') play('hit_phys', O({ vol: m.crit ? 0.7 : 1, pitch: d.def === 'morvak' || d.def === 'treant' ? 0.82 : 1 })); else play('hit_armor', O());
    if (m.crit) play('hit_crit', O({ gap: 80 }));
    if (d.kind === 'mob') { const f = family(d); if (f && !(m.hp <= 0) && ready('hu' + m.dst, f === 'giant' ? 1100 : 520)) play(f + '_hurt', O({ vol: d.def === 'dummy' ? 0.8 : 0.72, delay: 0.03, pitch: d.def === 'treant' ? 0.8 : 1 })); } else if (me && !(m.hp <= 0) && ready('hurtme', 1000)) play('player_hurt', { delay: 0.04 });
  });
  on('s:proj', (m) => { const e = ent(m.src); play('proj_cast', isMe(m.dst) || isMe(m.src) ? at(e) : other(at(e), 0.5)); });
  on('s:tele', (m) => {
    const sec = Math.max(0.3, (m.ms || 1500) / 1000), k = m.skill || '', e = ent(m.src), P = { x: m.x ?? e?.x, z: m.z ?? e?.z }; const hs = [];
    if (ready('tele' + m.src + k, 300)) hs.push(play('tele_rise', { ...P, exact: 1, pitch: 1.5 / sec, vol: k.startsWith('morvak') ? 1 : 0.8, gap: 200 }));
    if (k === 'morvak_sweep') hs.push(play('boss_sweep', { ...P, delay: sec - 0.28, gap: 200 })); else if (k === 'morvak_roots') hs.push(play('boss_roots', { ...P, delay: sec + Math.random() * 0.06, gap: 15 })); else hs.push(play('boom', { ...P, delay: sec - 0.01, vol: k === 'treant_slam' ? 0.8 : 1, pitch: k === 'treant_slam' ? 1.12 : 0.95, gap: 60 }));
    pending.push({ src: m.src, until: performance.now() + sec * 1000, hs }); if (pending.length > 12) pending.shift();
  });
  on('s:die', (m) => {
    const e = ent(m.id); const now = performance.now(); for (let i = pending.length - 1; i >= 0; i--) { const p = pending[i]; if (p.src === m.id && p.until > now) for (const h of p.hs) h?.stop(0.15); if (p.until < now || p.src === m.id) pending.splice(i, 1); }
    if (isMe(m.id)) { play('player_death'); A.music()?.stinger('death', 0.35); wasDead = true; return; } if (!e) return;
    if (e.kind === 'mob') { const f = family(e); const o = at(e, { pitch: e.def === 'treant' ? 0.85 : 1 }); if (f) play(f + '_death', isMe(m.killer) || MONSTERS[e.def]?.boss ? o : other(o, 0.55)); if (MONSTERS[e.def]?.boss) { const L = state.me(); if (L && Math.hypot(L.x - e.x, L.z - e.z) < 60) { A.music()?.stinger('victory', 1.9); A.bossDown(); } } } else play('player_death', other(at(e), 0.3));
  });
  on('s:levelup', (m) => { if (isMe(m.id)) { A.music()?.stinger('levelup'); play('loot_rare', { vol: 0.5, delay: 1.2 }); } else play('loot_rare', other(at(ent(m.id)), 0.6)); });
  on('s:loot', (m) => {
    if (m.gold > 0) play('coins', { delay: 0.05, vol: Math.min(1.15, 0.75 + m.gold / 120) }); let best = -1; for (const it of m.items || []) best = Math.max(best, RANK[ITEMS[it.item]?.rarity] ?? 0);
    if (best >= 0) play(['loot_common', 'loot_uncommon', 'loot_rare', 'loot_epic', 'loot_legendary'][best], { delay: best > 1 ? 0.3 : 0.16, gap: 150 });
  });
  on('s:xp', () => play('xp', { delay: 0.1, gap: 250 }));
  on('s:quest', (m) => { switch (m.kind) { case 'accepted': ui('quest_accept'); break; case 'progress': play('ui_quest_progress', { gap: 200 }); break; case 'ready': play('ui_quest_ready', { delay: 0.15, gap: 500 }); break; case 'done': ui('quest_done'); break; case 'abandoned': ui('close'); break; default: } });
  on('s:buff', (m) => { if (!(m.ms > 0)) return; const e = ent(m.id), me = isMe(m.id); if (m.buff === 'stun') play('stun', me || e?.id === state.targetId ? at(e, { gap: 200 }) : other(at(e), 0.5)); else if (m.buff === 'poison') { if (me && ready('pois', 2500)) play('buff_bad'); } else if (m.buff === 'warcry' || m.buff === 'regen') { if (me && ready('good', 1200)) play('buff_good', { delay: 0.25 }); } });
  on('s:move', (m) => { const e = ent(m.id); if (m.kind === 'knock') play('miss', isMe(m.id) ? { pitch: 0.7, vol: 1.3 } : other(at(e, { pitch: 0.7 }))); else if (m.kind === 'teleport') play('proj_cast', at(e, { pitch: 0.7, gap: 300 })); });
  on('s:err', (m) => { if (ready('ui_err', m.code === 'cd' ? 700 : 300)) play('ui_error', { vol: m.code === 'cd' ? 0.5 : 0.85, gap: 220 }); });

  function ui(name) { const id = UI[name]; if (!id) return; if (id === '*quest') { if (ready('questdone', 1500)) { const mu = A.music(); if (mu) mu.stinger('quest'); } return; } play(id, { gap: name === 'quest_accept' ? 900 : name === 'error' ? 220 : 40, exact: name.startsWith('quest') }); }
  on('ui:sound', (m) => ui(m.name));
  on('target:changed', (m) => { if (m.id) play('ui_click', { vol: 0.5, pitch: 1.35, gap: 120 }); });

  on('fx:step', (m) => {
    const e = ent(m.id), me = isMe(m.id); let name = state.zone === 'bosque' ? 'step_earth' : 'step_stone', vol = me ? 0.8 : 0.42, pitch = 1; const f = e?.kind === 'mob' ? family(e) : null;
    if (f === 'spirit') return; if (f === 'giant') { name = 'step_giant'; vol = 1; } else if (f === 'wood') { name = 'step_giant'; vol = 0.55; pitch = 1.25; } else if (f === 'beast') { name = 'step_paw'; vol = 0.7; } else if (f === 'insect') { name = 'step_paw'; vol = 0.5; pitch = 1.7; } else if (f === 'bone') pitch = 1.2;
    play(name, { x: m.x ?? e?.x, z: m.z ?? e?.z, vol, pitch, gap: me ? 90 : 55, prio: me ? 1 : 0 });
  });
  on('zone:loading', () => { if (zoned) play('portal', { exact: 1, gap: 1500 }); zoned = true; pending.length = 0; lastCast.clear(); });

  return { ui, /** chamado por quadro: detecta renascimento */ poll() { const d = !!state.self?.dead; if (wasDead && !d) play('respawn', { delay: 0.15, gap: 2000 }); wasDead = d; } };
}
export const UI_SOUNDS = UI;
