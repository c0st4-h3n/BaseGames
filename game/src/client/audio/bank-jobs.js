// Lista ordenada de trabalhos de síntese do banco sonoro. Usada pelo worker e pelo plano B na thread principal.
import { INSTRUMENTS, DRUMS, instrumentJob, drumJob } from './instruments.js';
import { SFX } from './sfxgen.js';
import { makeRng, hash } from './dsp.js';

// ordem: interface → música do bastião → passos/combate → bosque → chefe
const FIRST_SFX = ['ui_click', 'ui_open', 'ui_close', 'ui_equip', 'ui_error', 'step_stone', 'loop_fire', 'loop_wind'];
const INST_ORDER = [['harp', 'warm', 'bell', 'toll', 'cello', 'bass'], ['strings', 'flute', 'oo'], ['stac', 'timp', 'choir', 'horn'], ['box', 'glass']];
const DRUM_ORDER = ['frame', 'tap', 'shaker', 'odaiko', 'taiko', 'tom', 'rim', 'crash', 'swell', 'anvil'];

export const LOOP_N = 1 << 16;

/** @returns {{kind:'inst'|'drum'|'sfx', name:string, k:number}[]} */
export function planJobs(low) {
  const jobs = [];
  const sfx = (n) => { const d = SFX[n]; const c = low && !d.loop ? Math.min(d.n, 2) : d.n; for (let k = 0; k < c; k++) jobs.push({ kind: 'sfx', name: n, k }); };
  const inst = (n) => INSTRUMENTS[n].roots.forEach((m, i, a) => { if (!low || a.length < 5 || i % 2 === 0 || i === a.length - 1) jobs.push({ kind: 'inst', name: n, k: m }); });
  FIRST_SFX.forEach(sfx);
  INST_ORDER[0].forEach(inst); ['frame', 'tap'].forEach((n) => { for (let k = 0; k < DRUMS[n].n; k++) jobs.push({ kind: 'drum', name: n, k }); });
  INST_ORDER[1].forEach(inst);
  Object.keys(SFX).filter((n) => !FIRST_SFX.includes(n) && !/^(boss|giant|amb|loop)/.test(n)).forEach(sfx);
  DRUM_ORDER.slice(2).forEach((n) => { for (let k = 0; k < DRUMS[n].n; k++) jobs.push({ kind: 'drum', name: n, k }); });
  INST_ORDER[2].forEach(inst); INST_ORDER[3].forEach(inst);
  Object.keys(SFX).filter((n) => !FIRST_SFX.includes(n) && /^(boss|giant|amb|loop)/.test(n)).forEach(sfx);
  return jobs;
}

/** Executa um trabalho. @returns {{x:Float32Array, root:number, sr:number}} */
export function runJob(j, low) {
  if (j.kind === 'inst') { const sr = low ? 24000 : 32000; const o = instrumentJob(j.name, j.k, sr, LOOP_N); return { x: o.x, root: o.root, sr }; }
  if (j.kind === 'drum') { const sr = low ? 32000 : 44100; return { x: drumJob(j.name, j.k, sr), root: 60, sr }; }
  const sr = low ? 32000 : 44100; return { x: SFX[j.name].gen(sr, makeRng(hash(j.name) + j.k * 104729)), root: 60, sr };
}
