// Traduz eventos do jogo (barramento) em sons. Nenhum handler lança exceção: dados faltando = silêncio.
import { MONSTERS } from '../../shared/data/monsters.js';
import { SKILLS } from '../../shared/data/classes.js';
import { ITEMS } from '../../shared/data/items.js';

const RANK = { common: 0, uncommon: 1, rare: 2, epic: 3, legendary: 4 };
const FAMILIES = new Set(['beast', 'insect', 'bone', 'spirit', 'wood', 'giant']);
const UI = { click: 'ui_click', open: 'ui_open', close: 'ui_close', equip: 'ui_equip', buy: 'ui_buy', sell: 'ui_sell', error: 'ui_error', quest_accept: 'ui_quest_accept', quest_done: '*quest', potion: 'ui_potion' };
// habilidade → [som, antecedência em s em relação ao instante do golpe]
const SWING = { basic: ['sw_basic', 0.11], cleave: ['sw_cleave', 0.16], execute: ['sw_execute', 0.1], m_basic: ['spark_cast', 0.18], blood_lance: ['lance_cast', 0.45], veil_step: ['veil_step', 0.12], a_basic: ['stab_a', 0.04], twin_fang: ['twin_fang', 0.05], shadowstep: ['shadow_in', 0.09], knife_fan: ['knife_fan', 0.02], thousand_cuts: ['thousand_cuts', 0.03] };
const GOLD = new Set(['m_basic', 'thorn_crown', 'eclipse']), CUTS = new Set(['a_basic', 'twin_fang', 'thousand_cuts', 'knife_fan']);

/** @param {{ctx:object, sfx:()=>import('./sfx.js').SfxPlayer|null, music:()=>import('./music.js').Music|null, bossDown:()=>void, combat:()=>void, mixer:()=>import('./mixer.js').Mixer|null}} A */
export function wireEvents(A) {
  const { bus, state } = A.ctx; const ent = (id) => state.ents.get(id) || null; const isMe = (id) => id === state.selfId && id > 0;
  const play = (name, o) => { const s = A.sfx(); return s ? s.play(name, o) : null; };
  const family = (e) => { const f = MONSTERS[e?.def]?.sfx; return FAMILIES.has(f) ? f : null; };
  const at = (e, o = {}) => (e ? { x: e.x, z: e.z, ...o } : o);
  /** som de outra pessoa/monstro longe da ação do jogador é mais baixo e pode ser roubado. */
  const other = (o, v = 0.5) => { o.vol = (o.vol ?? 1) * v; o.prio = 0; return o; };
  const cool = new Map(); const ready = (key, ms) => { const n = performance.now(); if (n - (cool.get(key) ?? -1e9) < ms) return false; cool.set(key, n); if (cool.size > 200) for (const [k, t] of cool) if (n - t > 5000) cool.delete(k); return true; };
  const lastCast = new Map(); const pending = []; // avisos de área em curso (canceláveis se o monstro morrer)
  let zoned = false, wasDead = false, stealthEnd = 0, beatAt = 0, flip = false;
  const on = (type, fn) => bus.on(type, (m) => { try { fn(m || {}); } catch (e) { if (ready('err' + type, 10000)) console.warn('[audio]', type, e); } });

  function swing(skill, e, mine, delay) {
    const s = SWING[skill]; if (!s) return; const great = skill === 'basic' && e?.look?.gear?.weapon?.startsWith?.('great'); let name = s[0]; if (skill === 'a_basic' && (flip = !flip)) name = 'stab_b'; // mãos alternadas
    const o = at(e, { delay: Math.max(0, delay - s[1]), pitch: great ? 0.84 : 1, exact: skill === 'thousand_cuts' || skill === 'twin_fang', gap: skill === 'a_basic' ? 25 : 45 }); play(name, mine ? o : other(o, 0.45));
  }
  on('s:cast', (m) => {
    const e = ent(m.src), mine = isMe(m.src), p = at(e, e ? {} : { x: m.x, z: m.z }), w = (m.ms || 0) / 1000; const O = (o = {}) => (mine ? { ...p, ...o } : other({ ...p, ...o }, 0.5));
    if (e?.kind === 'mob') {
      const f = family(e); if (m.skill === 'morvak_enrage') play('boss_enrage', { ...p, gap: 1500 }); else if (m.skill === 'morvak_summon') play('boss_summon', { ...p, exact: 1, pitch: 1.36 / Math.max(0.6, w || 1.2), gap: 1500 });
      else if (f && e.def !== 'dummy') { const near = isMe(m.dst) || e.id === state.targetId, o = { ...p, delay: Math.max(0, w * 0.45 - 0.08) }; play(f + '_attack', near ? o : other(o, 0.55)); } return;
    }
    lastCast.set(m.src, performance.now());
    switch (m.skill) {
      case 'charge': play('sw_charge', O()); break; case 'whirl': play('sw_whirl', O({ delay: Math.max(0, w - 0.1), exact: 1 })); break; case 'warcry': play('sw_warcry', O({ delay: w * 0.35 })); break;
      case 'execute': play('sw_execute_rise', O({ pitch: 0.55 / Math.max(0.3, w || 0.55), exact: 1 })); swing('execute', e, mine, w || 0.55); break;
      case 'shadowstep': play('shadow_out', O()); swing('shadowstep', e, mine, w || 0.2); break; case 'gilded_veil': play('veil_gold', O({ delay: w * 0.4 })); break; case 'vanish': play('vanish', O(mine ? { bus: 'front' } : {})); break;
      case 'thorn_crown': case 'eclipse': break; // soam no ponto do aviso de área (s:tele)
      default: swing(SWING[m.skill] ? m.skill : SKILLS[m.skill]?.type === 'melee' || !SKILLS[m.skill] ? 'basic' : '', e, mine, w || 0.28);
    }
  });
  // o golpe já foi agendado pelo s:cast; isto cobre balanços que só existem na animação
  on('fx:swing', (m) => { if (performance.now() - (lastCast.get(m.id) ?? -1e9) < 1300) return; const e = ent(m.id); if (e && e.kind !== 'mob') swing(SWING[m.skill] ? m.skill : 'basic', e, isMe(m.id), 0.1); });

  on('s:hit', (m) => {
    const d = ent(m.dst), s = ent(m.src), mine = isMe(m.src), me = isMe(m.dst), inv = mine || me; const O = (o = {}) => (inv ? at(d, o) : other(at(d, o), 0.42)); if (!d) return;
    if ((mine && d.kind === 'mob') || (me && s?.kind === 'mob')) A.combat(d.def === 'dummy');
    if (m.kind === 'heal') { if (ready('heal' + m.dst, 700)) play('heal', O()); return; } if (m.kind === 'miss') { play('miss', O()); return; }
    if (m.kind === 'poison') { play('hit_poison', O({ gap: 120 })); return; } if (m.kind === 'bleed') { play('bleed', O({ gap: 90 })); return; }
    if (m.abs > 0) { play('hit_ward', O({ gap: 70 })); if (!(m.dmg > 0)) return; }
    const heavy = d.def === 'morvak' || d.def === 'treant';
    if (m.skill === 'blood_lance') play('hit_blood', O()); else if (GOLD.has(m.skill)) play('hit_gold', O({ vol: m.skill === 'm_basic' ? 1 : 0.6 })); else if (m.kind === 'magic') play('hit_magic', O()); else if (d.def === 'dummy') play('hit_dummy', O()); else if (d.kind === 'mob') play('hit_phys', O({ vol: m.crit ? 0.7 : CUTS.has(m.skill) ? 0.65 : 1, pitch: heavy ? 0.82 : CUTS.has(m.skill) ? 1.25 : 1 })); else play('hit_armor', O());
    if (m.crit) play('hit_crit', O({ gap: 80, vol: CUTS.has(m.skill) ? 0.75 : 1, pitch: CUTS.has(m.skill) ? 1.15 : 1 }));
    if (d.kind === 'mob') { const f = family(d); if (f && d.def !== 'dummy' && !(m.hp <= 0) && ready('hu' + m.dst, f === 'giant' || f === 'wood' ? 1200 : 560)) play(f + '_hurt', O({ vol: 0.72, delay: 0.03 })); } else if (me && !(m.hp <= 0) && ready('hurtme', 1000)) play('player_hurt', { delay: 0.04, pitch: state.self?.cls === 'mage' ? 1.08 : state.self?.cls === 'assassin' ? 1.16 : 0.96 });
  });
  on('s:proj', (m) => { const e = ent(m.src); if (SWING[m.skill] && performance.now() - (lastCast.get(m.src) ?? -1e9) < 1500) return; /* o disparo já está no som do preparo */ play('proj_cast', isMe(m.dst) || isMe(m.src) ? at(e) : other(at(e), 0.5)); });
  on('s:tele', (m) => {
    const sec = Math.max(0.3, (m.ms || 1500) / 1000), k = m.skill || '', e = ent(m.src), P = { x: m.x ?? e?.x, z: m.z ?? e?.z }; const hs = [], mine = isMe(m.src), F = (o) => (mine ? o : other(o, 0.5));
    if (k === 'thorn_crown') hs.push(play('thorn_rise', F({ ...P, exact: 1, pitch: 0.6 / sec })), play('thorn_burst', F({ ...P, delay: sec })));
    else if (k === 'eclipse') { hs.push(play('eclipse_rise', F({ ...P, exact: 1, pitch: 1.1 / sec }))); for (let i = 0; i < 3; i++) hs.push(play('eclipse_pulse', F({ ...P, exact: 1, delay: sec + i * (SKILLS.eclipse?.tickMs || 500) / 1000, pitch: [1, 0.92, 0.8][i], vol: [0.8, 0.9, 1.05][i] }))); }
    if (k === 'thorn_crown' || k === 'eclipse') { pending.push({ src: m.src, until: performance.now() + sec * 1000 + 1000, hs }); if (pending.length > 12) pending.shift(); return; } if (m.friendly) return;
    if (ready('tele' + m.src + k, 300)) hs.push(play('tele_rise', { ...P, exact: 1, pitch: 1.5 / sec, vol: k.startsWith('morvak') ? 1 : 0.8, gap: 200 }));
    if (k === 'morvak_sweep') hs.push(play('boss_sweep', { ...P, delay: sec - 0.28, gap: 200 })); else if (k === 'morvak_roots') hs.push(play('boss_roots', { ...P, delay: sec + Math.random() * 0.06, gap: 15 })); else hs.push(play('boom', { ...P, delay: sec - 0.01, vol: k === 'treant_slam' ? 0.8 : 1, pitch: k === 'treant_slam' ? 1.12 : 0.95, gap: 60 }));
    pending.push({ src: m.src, until: performance.now() + sec * 1000, hs }); if (pending.length > 12) pending.shift();
  });
  on('s:die', (m) => {
    if (isMe(m.id)) endStealth(false);
    const e = ent(m.id), now = performance.now(); for (let i = pending.length - 1; i >= 0; i--) { const p = pending[i]; if (p.src === m.id && p.until > now) for (const h of p.hs) h?.stop(0.15); if (p.until < now || p.src === m.id) pending.splice(i, 1); }
    if (isMe(m.id)) { play('player_death'); A.music()?.stinger('death', 0.35); wasDead = true; return; } if (!e) return;
    if (e.kind === 'mob') { const f = family(e); const o = at(e, { pitch: 1 }); if (f && e.def !== 'dummy') play(f + '_death', isMe(m.killer) || MONSTERS[e.def]?.boss ? o : other(o, 0.55)); if (MONSTERS[e.def]?.boss) { const L = state.me(); if (L && Math.hypot(L.x - e.x, L.z - e.z) < 60) { A.music()?.stinger('victory', 1.9); A.bossDown(); } } } else play('player_death', other(at(e), 0.3));
  });
  on('s:levelup', (m) => { if (isMe(m.id)) { A.music()?.stinger('levelup'); play('loot_rare', { vol: 0.5, delay: 1.2 }); } else play('loot_rare', other(at(ent(m.id)), 0.6)); });
  on('s:loot', (m) => {
    if (m.gold > 0) play('coins', { delay: 0.05, vol: Math.min(1.15, 0.75 + m.gold / 120) }); let best = -1; for (const it of m.items || []) best = Math.max(best, RANK[ITEMS[it.item]?.rarity] ?? 0);
    if (best >= 0) play(['loot_common', 'loot_uncommon', 'loot_rare', 'loot_epic', 'loot_legendary'][best], { delay: best > 1 ? 0.3 : 0.16, gap: 150 });
  });
  on('s:xp', () => play('xp', { delay: 0.1, gap: 250 }));
  on('s:quest', (m) => { switch (m.kind) { case 'accepted': ui('quest_accept'); break; case 'progress': play('ui_quest_progress', { gap: 200 }); break; case 'ready': play('ui_quest_ready', { delay: 0.15, gap: 500 }); break; case 'done': ui('quest_done'); break; case 'abandoned': ui('close'); break; default: } });
  /** Furtividade: o mundo fica do outro lado do vidro; só o próprio coração continua perto. */
  function endStealth(sound) { if (!stealthEnd) return; stealthEnd = 0; A.mixer()?.muffle(20000, 0, 0, 0.35); if (sound) play('stealth_out', { bus: 'front' }); }
  on('s:buff', (m) => {
    const e = ent(m.id), me = isMe(m.id), near = me || e?.id === state.targetId; const O = (o) => (near ? at(e, o) : other(at(e, o), 0.5));
    if (!(m.ms > 0)) { if (m.buff === 'stealth' && me) endStealth(true); else if (m.buff === 'gilded_veil') play('veil_break', O({ gap: 300 })); return; }
    switch (m.buff) {
      case 'stealth': if (me) { stealthEnd = performance.now() + m.ms + 400; beatAt = performance.now() + 700; A.mixer()?.muffle(260, 0.95, 1500, 0.9); } break;
      case 'stun': play('stun', O({ gap: 200 })); break; case 'slow': play('slow', O({ gap: 350 })); break; case 'bleed': play('bleed', O({ gap: 200 })); break;
      case 'poison': if (me && ready('pois', 2500)) play('buff_bad'); break; case 'warcry': case 'regen': if (me && ready('good', 1200)) play('buff_good', { delay: 0.25 }); break; default: // gilded_veil e enrage já soam no próprio preparo
    }
  });
  on('s:move', (m) => { const e = ent(m.id); if (m.kind === 'knock') play('miss', isMe(m.id) ? { pitch: 0.7, vol: 1.3 } : other(at(e, { pitch: 0.7 }))); else if (m.kind === 'teleport' && !m.skill) play('proj_cast', at(e, { pitch: 0.7, gap: 300 })); });
  on('s:err', (m) => { if (ready('ui_err', m.code === 'cd' ? 700 : 300)) play('ui_error', { vol: m.code === 'cd' ? 0.5 : 0.85, gap: 220 }); });

  function ui(name) { const id = UI[name]; if (!id) return; if (id === '*quest') { if (ready('questdone', 1500)) { const mu = A.music(); if (mu) mu.stinger('quest'); } return; } play(id, { gap: name === 'quest_accept' ? 900 : name === 'error' ? 220 : 40, exact: name.startsWith('quest'), bus: 'front' }); }
  on('ui:sound', (m) => ui(m.name));
  on('target:changed', (m) => { if (m.id) play('ui_click', { vol: 0.5, pitch: 1.35, gap: 120, bus: 'front' }); });

  on('fx:step', (m) => {
    const e = ent(m.id), me = isMe(m.id); let name = state.zone === 'bosque' ? 'step_earth' : 'step_stone', vol = me ? 0.8 : 0.42, pitch = 1; const f = e?.kind === 'mob' ? family(e) : null;
    if (f === 'spirit') return; if (f === 'giant') { name = 'step_giant'; vol = 1; } else if (f === 'wood') { name = 'step_giant'; vol = 0.55; pitch = 1.25; } else if (f === 'beast') { name = 'step_paw'; vol = 0.75; } else if (f === 'insect') { name = 'step_finger'; vol = 0.75; } else if (f === 'bone') { name = 'step_armor'; vol = 0.75; } else if (e?.cls === 'assassin') { vol *= 0.5; pitch = 1.12; } else if (e?.cls === 'mage') { vol *= 0.75; pitch = 1.05; }
    play(name, { x: m.x ?? e?.x, z: m.z ?? e?.z, vol, pitch, gap: me ? 90 : 55, prio: me ? 1 : 0 });
  });
  on('zone:loading', () => { if (zoned) play('portal', { exact: 1, gap: 1500 }); zoned = true; pending.length = 0; lastCast.clear(); });

  /** por quadro: renascimento, coração da furtividade e da vida baixa */
  function poll() {
    const me = state.self, d = !!me?.dead, now = performance.now(); if (wasDead && !d) play('respawn', { delay: 0.15, gap: 2000 }); wasDead = d; if (stealthEnd && now > stealthEnd) endStealth(true);
    const weak = me && !d && me.maxHp > 0 && me.hp / me.maxHp < 0.25; if ((stealthEnd || weak) && now > beatAt) { beatAt = now + (stealthEnd ? 820 : 980); play('heartbeat', { bus: 'front', vol: stealthEnd ? 1 : 0.75, exact: 1, gap: 300 }); }
  }
  return { ui, poll };
}
export const UI_SOUNDS = UI;
