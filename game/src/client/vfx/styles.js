// Estilos de partícula (dados) e paleta de acentos.
import { SH } from './atlas.js';
export const COL = {
  ember: 0xff8a2a, emberHot: 0xffd28a, emberDark: 0x8a1c06, amber: 0xffb347, gold: 0xffc95a, goldHot: 0xfff0b8,
  ash: 0x8d8780, ashDark: 0x35322f, cyan: 0x4fe6ff, cyanDeep: 0x0f6f9c, rot: 0x8be04a, rotDark: 0x2f5a18,
  poison: 0x9be83a, poisonDark: 0x5a2a86, crimson: 0xff3a30, crimsonDark: 0x6a0a10, bone: 0xe8dcc0, white: 0xffffff,
  heart: 0x4dffc3, heartDark: 0x0d6b58, soul: 0xbfeaff, violet: 0xb98cff,
};
const D = { shape: 0, life: [0.5, 0.8], size: [0.1, 0.05], vary: 0.35, grav: 0, drag: 0, stretch: 0, turb: 0, orbit: 0, home: 0, bias: 0, spin: 0, c0: COL.ember, c1: COL.emberDark, inten: 1.6, add: 1 };
const S = (o) => ({ ...D, ...o });
export const ST = {
  spark: S({ shape: SH.SPARK, life: [0.22, 0.5], size: [0.055, 0.02], grav: 11, drag: 2.2, stretch: 0.35, c0: COL.emberHot, c1: COL.ember, inten: 2.6, bias: 0.3 }),
  sparkLong: S({ shape: SH.SPARK, life: [0.14, 0.26], size: [0.07, 0.02], drag: 5, stretch: 0.5, c0: COL.white, c1: COL.amber, inten: 2.8, bias: 0.5 }),
  ember: S({ shape: SH.GLOW, life: [0.7, 1.6], size: [0.1, 0.02], grav: -1.3, drag: 1.4, turb: 0.5, c0: COL.emberHot, c1: COL.ember, inten: 2.4 }),
  ash: S({ shape: SH.FLAKE, life: [0.8, 1.8], size: [0.075, 0.04], grav: 0.5, drag: 1.8, turb: 0.55, spin: 5, c0: 0x8e8983, c1: 0x3c3936, inten: 0.9, add: 0 }),
  ashUp: S({ shape: SH.FLAKE, life: [1.1, 2.3], size: [0.1, 0.03], grav: -1.5, drag: 1.1, turb: 0.8, spin: 4, c0: 0x7e7974, c1: 0x2e2b29, inten: 0.95, add: 0 }),
  smoke: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.7, 1.4], size: [0.35, 1.05], grav: -0.4, drag: 2.4, spin: 0.8, c0: 0x6f6a66, c1: 0x2a2826, inten: 0.5, add: 0 }),
  dust: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.6, 1.2], size: [0.4, 1.3], grav: -0.25, drag: 3.4, spin: 0.7, c0: 0x7f7a75, c1: 0x34312f, inten: 0.55, add: 0 }),
  fire: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.25, 0.55], size: [0.4, 0.75], grav: -3, drag: 2.5, spin: 2, c0: 0xffa838, c1: 0xd04a06, inten: 1.6, add: 0.85 }),
  glow: S({ shape: SH.GLOW, life: [0.18, 0.28], size: [0.7, 1.3], vary: 0.1, c0: COL.amber, c1: COL.ember, inten: 1.5, bias: 0.8 }),
  mote: S({ shape: SH.GLOW, life: [0.7, 1.4], size: [0.09, 0.03], grav: -0.9, drag: 0.8, turb: 0.35, c0: COL.goldHot, c1: COL.gold, inten: 2.2 }),
  burst: S({ shape: SH.BURST, life: [0.12, 0.17], size: [0.4, 0.8], vary: 0.12, c0: 0xfff2d8, c1: COL.amber, inten: 2.2, bias: 1.0 }),
  flash: S({ shape: SH.GLOW, life: [0.09, 0.12], size: [0.9, 1.0], vary: 0, c0: COL.white, c1: COL.white, inten: 0.62, bias: 1.2 }),
  flare: S({ shape: SH.FLARE, life: [0.16, 0.26], size: [0.9, 0.35], vary: 0.15, spin: 1.5, c0: COL.white, c1: COL.amber, inten: 2.6, bias: 1.0 }),
  twinkle: S({ shape: SH.FLARE, life: [0.35, 0.8], size: [0.32, 0.05], spin: 2, grav: -0.4, drag: 1, c0: COL.goldHot, c1: COL.gold, inten: 2.4, bias: 0.3 }),
  ring: S({ shape: SH.RING, life: [0.22, 0.28], size: [0.2, 1.1], vary: 0.05, c0: COL.white, c1: COL.amber, inten: 1.6, bias: 0.8 }),
  shard: S({ shape: SH.SHARD, life: [0.6, 1.1], size: [0.13, 0.09], vary: 0.6, grav: 15, drag: 0.5, spin: 11, c0: 0x6e6860, c1: 0x4a453f, inten: 1, add: 0 }),
  splinter: S({ shape: SH.SPARK, life: [0.4, 0.8], size: [0.07, 0.05], grav: 13, drag: 0.8, stretch: 0.12, c0: 0x8a6a48, c1: 0x4a3524, inten: 1, add: 0 }),
  gather: S({ shape: SH.SPARK, life: [0.26, 0.36], size: [0.05, 0.05], stretch: 0.22, c0: COL.ember, c1: COL.goldHot, inten: 2.2 }),
  bubble: S({ shape: SH.BUBBLE, life: [0.6, 1.2], size: [0.06, 0.15], vary: 0.5, grav: -1.6, drag: 1.6, turb: 0.25, c0: COL.poison, c1: COL.poison, inten: 1.3, add: 0.75, rot: 0 }),
  drip: S({ shape: SH.GLOW, life: [0.35, 0.7], size: [0.1, 0.05], grav: 10, drag: 0.6, c0: COL.poison, c1: COL.rotDark, inten: 1.4, add: 0.6 }),
  miasma: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.8, 1.5], size: [0.3, 0.8], grav: -0.5, drag: 1.5, spin: 0.8, c0: 0x6fae35, c1: 0x43206a, inten: 0.34, add: 0.3 }),
  cross: S({ shape: SH.CROSS, life: [0.7, 1.2], size: [0.13, 0.08], grav: -1.3, drag: 1, rot: 0, c0: 0x9dffb0, c1: 0x3fd36a, inten: 1.8 }),
  rune: S({ shapes: [SH.RUNE, SH.RUNE2], life: [0.9, 1.5], size: [0.2, 0.14], grav: -0.9, drag: 0.7, rot: 0, c0: COL.goldHot, c1: COL.amber, inten: 1.8 }),
  soul: S({ shape: SH.SOUL, life: [1.5, 1.9], size: [0.42, 0.22], vary: 0.1, grav: -1.1, drag: 0.7, turb: 0.35, rot: 0, c0: 0xcdf3ff, c1: 0x5fb8d8, inten: 0.95, add: 0.9 }),
  coin: S({ shape: SH.COIN, life: [0.85, 1.25], size: [0.11, 0.085], grav: 12, drag: 0.6, home: 0.45, rot: 0, c0: 0xffd35c, c1: 0xffc040, inten: 1.15, add: 0 }),
  item: S({ shape: SH.FLARE, life: [1.25, 1.45], size: [0.42, 0.3], vary: 0.1, grav: 8, drag: 1.0, home: 0.5, spin: 3, c0: COL.white, c1: COL.white, inten: 2.6, bias: 0.3 }),
  itemGlow: S({ shape: SH.GLOW, life: [1.25, 1.45], size: [0.4, 0.3], vary: 0.1, grav: 8, drag: 1.0, home: 0.5, c0: COL.white, c1: COL.white, inten: 1.0, bias: 0.3 }),
  xp: S({ shape: SH.GLOW, life: [0.8, 1.35], size: [0.13, 0.08], grav: -0.5, drag: 2.4, home: 0.3, turb: 0.3, c0: 0xc9b0ff, c1: 0x8a62ff, inten: 2.6, bias: 0.2 }),
  swirl: S({ shape: SH.FLAKE, life: [0.5, 0.95], size: [0.14, 0.06], orbit: -8, spin: 5, c0: 0x958f88, c1: 0x45403c, inten: 1, add: 0 }),
  swirlSmoke: S({ shapes: [SH.SMOKE, SH.SMOKE2], life: [0.45, 0.8], size: [0.55, 1.2], orbit: -5, spin: 1.5, c0: 0x79726b, c1: 0x34302d, inten: 0.42, add: 0 }),
  swirlEmber: S({ shape: SH.SPARK, life: [0.35, 0.75], size: [0.06, 0.025], orbit: -9, stretch: 0.13, c0: COL.emberHot, c1: COL.ember, inten: 2.6 }),
  orbitMote: S({ shape: SH.GLOW, life: [0.8, 1.3], size: [0.11, 0.04], orbit: 3.4, c0: COL.goldHot, c1: COL.gold, inten: 2.4 }),
};
