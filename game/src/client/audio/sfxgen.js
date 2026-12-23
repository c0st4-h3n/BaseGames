// Catálogo de efeitos (DSP puro). SFX[nome] = {n, vol, prio, wet, dark?, loop?, mono?, gen(sr, rng)}
//  n: variações; vol: ganho no jogo; prio: 0..3 (3 = nunca roubado); wet: envio ao reverb; dark: grave, sintetizado em taxa menor; loop: laço contínuo.
import { S } from './sfxblocks.js';
import './sfx-common.js';
import './sfx-classes.js';
import './sfx-creatures.js';
import './sfx-ambience.js';

export const SFX = S;
