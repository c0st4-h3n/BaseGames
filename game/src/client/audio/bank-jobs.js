// Unidades de síntese ("chaves") e o que cada momento do jogo precisa ter na memória.
//   chave: 'i:<instrumento>' | 'd:<percussão>' | 's:<efeito>'   trabalho: {kind, name, k} (k = nota ou variação)
import { INSTRUMENTS, DRUMS, instrumentJob, drumJob } from './instruments.js';
import { SFX } from './sfxgen.js';
import { impulse } from './space.js';
import { pieceNeeds, STINGERS } from './scores.js';
import { makeRng, hash } from './dsp.js';

/** Trabalhos de uma chave. */
export function jobsOf(key, low) {
  const name = key.slice(2);
  if (key[0] === 'i') { const d = INSTRUMENTS[name]; return d ? (low ? d.low : d.roots).map((k) => ({ kind: 'i', name, k })) : []; }
  const d = key[0] === 'd' ? DRUMS[name] : SFX[name]; if (!d) return []; const n = low ? Math.min(d.n, key[0] === 'd' ? 1 : 2) : d.n; return Array.from({ length: n }, (_, k) => ({ kind: key[0], name, k }));
}
/** Executa um trabalho. @returns {{x:Float32Array, root:number, sr:number}|{ir:Float32Array[]}} */
export function runJob(j, low) {
  if (j.kind === 'ir') return { ir: impulse(j.name, j.k, low) };
  if (j.kind === 'i') return instrumentJob(j.name, j.k, low);
  if (j.kind === 'd') return drumJob(j.name, j.k, low);
  const d = SFX[j.name], sr = low ? (d.dark ? 11025 : 22050) : d.dark ? 22050 : 32000; return { x: d.gen(sr, makeRng(hash(j.name) + j.k * 104729)), root: 60, sr };
}

const S = (s) => s.trim().split(/\s+/).map((n) => 's:' + n), P = (a) => a.map((n) => (n[1] === ':' ? n : 'i:' + n));
const UI = S('ui_click ui_open ui_close ui_equip ui_error');
const COMMON = S('step_stone hit_phys hit_crit player_hurt hit_armor miss coins loot_common xp ui_quest_accept ui_quest_progress ui_quest_ready ui_potion ui_buy ui_sell loot_uncommon');
// raros: sintetizados na hora (chegam em décimos de segundo) no perfil leve
const RARE = S('loot_rare loot_epic loot_legendary respawn player_death buff_good buff_bad stun slow bleed heal hit_ward hit_poison heartbeat');
const CLASS = {
  knight: S('sw_basic sw_cleave sw_charge sw_whirl sw_warcry sw_execute_rise sw_execute'),
  mage: S('spark_cast hit_gold lance_cast hit_blood veil_step thorn_rise thorn_burst veil_gold veil_break eclipse_rise eclipse_pulse'),
  assassin: S('stab_a stab_b twin_fang shadow_out shadow_in knife_fan vanish stealth_out thousand_cuts bleed heartbeat'),
};
const AMB = { title: S('loop_void loop_wind amb_bell amb_breath'), bastion: S('loop_fire loop_wind loop_whistle loop_prayer amb_anvil amb_bell amb_chain amb_whisper amb_gust amb_door amb_drip hit_dummy'), forest: S('loop_wind loop_void loop_whistle loop_fire amb_breath amb_whisper amb_hum amb_chain amb_bell amb_steps amb_gust amb_drip amb_groan') };
const MOBS = S('step_earth beast_attack beast_hurt beast_death step_paw insect_attack insect_hurt insect_death step_finger bone_attack bone_hurt bone_death step_armor spirit_attack spirit_hurt spirit_death proj_cast hit_magic hit_poison bleed step_giant wood_attack wood_hurt wood_death tele_rise boom');
const BOSS = S('giant_attack giant_hurt boss_sweep boss_roots boss_summon boss_enrage giant_death');
const NEED = {}; const needs = (p) => (NEED[p] ||= pieceNeeds(p)); const sting = (n) => P(STINGERS[n].need);

/**
 * Lista ordenada (prioridade) do que deve estar na memória.
 * @param {{place:'title'|'bastion'|'forest', cls?:string, boss?:boolean}} at
 */
export function needsFor(at, low) {
  const out = [], piece = (p) => { const n = needs(p); out.push(...P(n.base)); return P(n.combat); };
  if (at.place === 'title') { out.push('s:ui_click', ...P(['drone', 'box', 'toll', 'revpiano', 'whisper']), ...UI); piece('title'); out.push(...AMB.title); if (low) return [...new Set(out)]; }
  const place = at.place === 'forest' ? 'forest' : 'bastion', own = CLASS[at.cls] || CLASS.knight;
  if (at.boss && low) { const c = piece('boss'); out.push(...COMMON, ...UI, ...own, ...BOSS, ...c); }
  const cmb = piece(place); out.push(...UI, ...COMMON, ...own, ...AMB[place], ...(place === 'forest' ? MOBS : []), ...cmb, ...sting('quest'));
  if (!low) { out.push(...sting('levelup'), ...sting('death'), ...Object.values(CLASS).flat(), ...RARE, 's:portal'); if (place === 'forest') { out.push(...piece('boss'), ...BOSS, ...sting('victory')); } }
  return [...new Set(out)];
}
/** Chaves de uma vinheta (pedidas na hora no perfil leve). */
export const stingerNeeds = sting;
