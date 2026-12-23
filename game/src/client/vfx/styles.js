// Estilos de partícula (dados) e paleta. Direção "pesadelo lúcido": ouro = sagrado/jogador, sangue = inimigo/dano,
// preto = vazio/sombra (sempre com contraluz, senão some no fundo), branco-osso = impacto.
import { SH } from './atlas.js';
export const COL = {
  goldHot: 0xffecba, gold: 0xf0bc52, goldMid: 0xd09430, goldDeep: 0x7a4c10,
  bone: 0xf4ead6, boneMid: 0xc8b898, boneDark: 0x6e6250,
  bloodHot: 0xff5040, blood: 0xe01820, bloodMid: 0xa80c14, bloodDeep: 0x4a040a,
  void: 0x0c090b, coal: 0x1c1718, ash: 0x5a5250, ashDark: 0x241f20, stone: 0x2a2526,
};
const D = { shape: 0, life: [0.5, 0.8], size: [0.1, 0.05], vary: 0.35, grav: 0, drag: 0, stretch: 0, turb: 0, orbit: 0, home: 0, bias: 0, spin: 0, c0: COL.gold, c1: COL.goldDeep, inten: 1.6, add: 1 };
const S = (o) => ({ ...D, ...o });
/** add entre 0,05 e 0,45 = "sombra": corpo c0 opaco com contraluz c1. */
const SHADE = 0.2;
export const ST = {
  spark: S({ shape: SH.SPARK, life: [0.22, 0.5], size: [0.055, 0.02], grav: 11, drag: 2.2, stretch: 0.35, c0: COL.goldHot, c1: COL.goldMid, inten: 2.4, bias: 0.3 }),
  sparkLong: S({ shape: SH.SPARK, life: [0.14, 0.26], size: [0.07, 0.02], drag: 5, stretch: 0.5, c0: COL.bone, c1: COL.gold, inten: 2.4, bias: 0.5 }),
  ember: S({ shape: SH.GLOW, life: [0.7, 1.6], size: [0.1, 0.02], grav: -1.3, drag: 1.4, turb: 0.5, c0: COL.goldHot, c1: COL.goldMid, inten: 2.2 }),
  ash: S({ shape: SH.FLAKE, life: [0.8, 1.8], size: [0.075, 0.04], grav: 0.5, drag: 1.8, turb: 0.55, spin: 5, c0: 0x857b74, c1: 0x3a3230, inten: 0.9, add: 0 }),
  ashUp: S({ shape: SH.FLAKE, life: [1.1, 2.3], size: [0.1, 0.03], grav: -1.5, drag: 1.1, turb: 0.8, spin: 4, c0: 0x6e6460, c1: 0x2a2424, inten: 0.95, add: 0 }),
  smoke: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.7, 1.4], size: [0.35, 1.05], grav: -0.4, drag: 2.4, spin: 0.8, c0: 0x4a4342, c1: 0x1e191a, inten: 0.5, add: 0 }),
  dust: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.6, 1.2], size: [0.4, 1.3], grav: -0.25, drag: 3.4, spin: 0.7, c0: 0x5c5350, c1: 0x262021, inten: 0.5, add: 0 }),
  /** fumaça de vazio: preta, com borda de sangue (ou de ouro, passando c1) */
  shadow: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.6, 1.15], size: [0.45, 1.25], grav: -0.7, drag: 2.6, spin: 1.1, c0: 0x0a0708, c1: COL.bloodMid, inten: 0.85, add: SHADE }),
  shadowOrbit: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.45, 0.85], size: [0.5, 1.05], orbit: -5, spin: 1.5, c0: 0x0a0708, c1: 0x7a4a18, inten: 0.6, add: SHADE }),
  fire: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.25, 0.55], size: [0.4, 0.75], grav: -3, drag: 2.5, spin: 2, c0: COL.gold, c1: 0x9a1a08, inten: 1.35, add: 0.8 }),
  glow: S({ shape: SH.GLOW, life: [0.18, 0.28], size: [0.7, 1.3], vary: 0.1, c0: COL.gold, c1: COL.goldMid, inten: 1.2, bias: 0.8 }),
  mote: S({ shape: SH.GLOW, life: [0.7, 1.4], size: [0.09, 0.03], grav: -0.9, drag: 0.8, turb: 0.35, c0: COL.goldHot, c1: COL.gold, inten: 2.1 }),
  burst: S({ shape: SH.BURST, life: [0.12, 0.17], size: [0.4, 0.8], vary: 0.12, c0: COL.bone, c1: COL.gold, inten: 1.9, bias: 1.0 }),
  flash: S({ shape: SH.GLOW, life: [0.09, 0.12], size: [0.9, 1.0], vary: 0, c0: COL.bone, c1: COL.bone, inten: 0.55, bias: 1.2 }),
  flare: S({ shape: SH.FLARE, life: [0.16, 0.26], size: [0.9, 0.35], vary: 0.15, spin: 1.5, c0: COL.bone, c1: COL.gold, inten: 2.3, bias: 1.0 }),
  twinkle: S({ shape: SH.FLARE, life: [0.35, 0.8], size: [0.32, 0.05], spin: 2, grav: -0.4, drag: 1, c0: COL.goldHot, c1: COL.gold, inten: 2.3, bias: 0.3 }),
  ring: S({ shape: SH.RING, life: [0.22, 0.28], size: [0.2, 1.1], vary: 0.05, c0: COL.bone, c1: COL.gold, inten: 1.5, bias: 0.8 }),
  shard: S({ shape: SH.SHARD, life: [0.6, 1.1], size: [0.13, 0.09], vary: 0.6, grav: 15, drag: 0.5, spin: 11, c0: 0x544a48, c1: 0x2c2627, inten: 1, add: 0 }),
  /** lasca de ouro: metálica, opaca */
  gilt: S({ shape: SH.SHARD, life: [0.5, 1.0], size: [0.11, 0.05], vary: 0.6, grav: 11, drag: 1.0, spin: 13, c0: 0xffd070, c1: 0xb07a20, inten: 1, add: 0, bias: 0.2 }),
  splinter: S({ shape: SH.THORN, life: [0.4, 0.85], size: [0.12, 0.09], vary: 0.5, grav: 13, drag: 0.8, spin: 12, c0: 0x6a5c54, c1: 0x302828, inten: 1, add: 0 }),
  thorn: S({ shape: SH.THORN, life: [0.5, 1.0], size: [0.17, 0.1], vary: 0.5, grav: 10, drag: 0.9, spin: 9, c0: 0xf0c060, c1: 0x9a6a1c, inten: 1, add: 0 }),
  gather: S({ shape: SH.SPARK, life: [0.26, 0.36], size: [0.05, 0.05], stretch: 0.22, c0: COL.goldMid, c1: COL.goldHot, inten: 2.1 }),
  gatherShadow: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.26, 0.36], size: [0.5, 0.12], spin: 2, c0: 0x0a0708, c1: COL.bloodMid, inten: 0.85, add: SHADE }),
  /** sangue: gota opaca e brilhante que estica na direção do movimento */
  drip: S({ shape: SH.DROP, life: [0.35, 0.75], size: [0.075, 0.05], vary: 0.5, grav: 13, drag: 0.5, stretch: 0.16, c0: 0xe0141c, c1: 0x7a060c, inten: 1, add: 0, bias: 0.2 }),
  bloodMist: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.25, 0.55], size: [0.25, 0.9], grav: 0.5, drag: 4, spin: 1.5, c0: 0xa80a12, c1: 0x380408, inten: 0.6, add: 0 }),
  blackBlood: S({ shape: SH.DROP, life: [0.5, 1.0], size: [0.09, 0.05], vary: 0.4, grav: 7, drag: 0.7, stretch: 0.14, c0: 0x3a0408, c1: 0x120204, inten: 1, add: 0, bias: 0.2 }),
  miasma: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.8, 1.5], size: [0.3, 0.8], grav: -0.5, drag: 1.5, spin: 0.8, c0: 0x0c0506, c1: 0x9a0a12, inten: 0.6, add: SHADE }),
  petal: S({ shape: SH.PETAL, life: [1.0, 2.0], size: [0.14, 0.11], vary: 0.4, grav: 1.3, drag: 1.9, turb: 0.9, spin: 5, c0: 0xd8121c, c1: 0x5a060c, inten: 1, add: 0 }),
  petalBlack: S({ shape: SH.PETAL, life: [0.9, 1.7], size: [0.15, 0.1], vary: 0.4, grav: -0.5, drag: 1.7, turb: 0.9, spin: 5, c0: 0x120c0d, c1: 0xb8862c, inten: 1, add: SHADE }),
  lily: S({ shape: SH.LILY, life: [0.3, 0.45], size: [0.25, 0.75], vary: 0.2, drag: 2, spin: 0.8, c0: 0xd8202a, c1: 0x5a0408, inten: 0.9, add: 0.6, bias: 0.4 }),
  cross: S({ shape: SH.HALO, life: [0.7, 1.2], size: [0.2, 0.13], grav: -1.3, drag: 1, rot: 0, c0: COL.goldHot, c1: COL.gold, inten: 1.7 }),
  rune: S({ shapes: [SH.RUNE, SH.RUNE2, SH.EYE], life: [0.9, 1.5], size: [0.2, 0.14], grav: -0.9, drag: 0.7, rot: 0, c0: COL.goldHot, c1: COL.gold, inten: 1.6 }),
  eye: S({ shape: SH.EYE, life: [0.9, 1.4], size: [0.32, 0.26], vary: 0.25, grav: -0.5, drag: 1.2, rot: 0, c0: COL.goldHot, c1: COL.gold, inten: 1.6, bias: 0.3 }),
  halo: S({ shape: SH.HALO, life: [0.5, 0.9], size: [0.4, 0.75], vary: 0.1, spin: 1.2, c0: COL.goldHot, c1: COL.gold, inten: 1.6, bias: 0.5 }),
  /** alma: máscara de porcelana sem rosto que sobe */
  soul: S({ shape: SH.MASK, life: [1.6, 2.1], size: [0.34, 0.24], vary: 0.1, grav: -1.1, drag: 0.7, turb: 0.35, rot: 0, c0: COL.bone, c1: COL.boneMid, inten: 0.95, add: 0 }),
  coin: S({ shape: SH.COIN, life: [0.85, 1.25], size: [0.11, 0.085], grav: 12, drag: 0.6, home: 0.45, rot: 0, c0: 0xf4c050, c1: 0xd89c30, inten: 1.1, add: 0 }),
  item: S({ shape: SH.FLARE, life: [1.25, 1.45], size: [0.42, 0.3], vary: 0.1, grav: 8, drag: 1.0, home: 0.5, spin: 3, c0: COL.bone, c1: COL.bone, inten: 2.4, bias: 0.3 }),
  itemGlow: S({ shape: SH.GLOW, life: [1.25, 1.45], size: [0.4, 0.3], vary: 0.1, grav: 8, drag: 1.0, home: 0.5, c0: COL.bone, c1: COL.bone, inten: 1.0, bias: 0.3 }),
  xp: S({ shape: SH.GLOW, life: [0.8, 1.35], size: [0.13, 0.08], grav: -0.5, drag: 2.4, home: 0.3, turb: 0.3, c0: COL.bone, c1: COL.gold, inten: 2.2, bias: 0.2 }),
  swirl: S({ shape: SH.FLAKE, life: [0.5, 0.95], size: [0.14, 0.06], orbit: -8, spin: 5, c0: 0x7a706a, c1: 0x342c2c, inten: 1, add: 0 }),
  swirlPetal: S({ shape: SH.PETAL, life: [0.5, 0.95], size: [0.16, 0.09], orbit: -8, spin: 5, c0: 0xd8121c, c1: 0x5a060c, inten: 1, add: 0 }),
  swirlEmber: S({ shape: SH.SPARK, life: [0.35, 0.75], size: [0.06, 0.025], orbit: -9, stretch: 0.13, c0: COL.goldHot, c1: COL.gold, inten: 2.3 }),
  orbitMote: S({ shape: SH.GLOW, life: [0.8, 1.3], size: [0.11, 0.04], orbit: 3.4, c0: COL.goldHot, c1: COL.gold, inten: 2.2 }),
};
