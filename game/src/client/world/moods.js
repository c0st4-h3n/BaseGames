// Climas do mundo — v2 "pesadelo lúcido": preto, ouro e sangue. Cada campo é interpolado ao mudar de área.
// Cores em sRGB. `mood` do contrato = bastion | forest | boss; as sub-regiões do bosque têm variações próprias (só visuais).
import * as THREE from 'three';
import { U } from './uniforms.js';

const base = {
  // santuário: vazio negro, ouro concentrado nas velas
  bastion: {
    top: 0x07050a, mid: 0x14070b, hor: 0x4a120f, fog: 0x1a0c0a, cloud: 0x3a161a, gold: 0xffc46a, blood: 0xb01212,
    sky: 0xa8a09c, gnd: 0x5a3632, sunC: 0xffdfae, mist: 0x5a211e, dens: 0.0078, hemi: 2.9, sun: 3.0, mistAmt: 0.5,
    sunEl: 14, sunR: 0.165, eye: 1, ray: 0.5, ember: 0.8, petal: 0.9, ash: 0.9, wind: 0.75, halo: 0,
  },
  // jardim morto: névoa de sangue contra silhuetas de osso
  forest: {
    top: 0x060307, mid: 0x1a0709, hor: 0x63190f, fog: 0x33140e, cloud: 0x451517, gold: 0xffb95c, blood: 0xc01414,
    sky: 0xa89c92, gnd: 0x5c3230, sunC: 0xffd6a4, mist: 0x70241a, dens: 0.0145, hemi: 2.8, sun: 3.6, mistAmt: 0.85,
    sunEl: 13, sunR: 0.17, eye: 1, ray: 1, ember: 0.8, petal: 1, ash: 0.7, wind: 1, halo: 0,
  },
  // arena: o sol negro cresce e sobe sobre o trono
  boss: {
    top: 0x120304, mid: 0x4a0c0d, hor: 0xb0341a, fog: 0x451312, cloud: 0x6a1712, gold: 0xffa844, blood: 0xe01a10,
    sky: 0xc08a80, gnd: 0x7a2c22, sunC: 0xffc080, mist: 0x9a2a1c, dens: 0.0105, hemi: 3.2, sun: 4.4, mistAmt: 0.8,
    sunEl: 27, sunR: 0.27, eye: 0, ray: 1.3, ember: 1.6, petal: 0.5, ash: 1, wind: 1.6, halo: 1,
  },
};
const v = (m, o) => ({ ...base[m], ...o });
/** variações visuais por área (id de ZONES[].areas) */
export const LOOKS = {
  ...base,
  // mar de lírios: a névoa abre e o vermelho vem do chão
  clareira: v('forest', { fog: 0x37150e, hor: 0x8a261c, dens: 0.0118, sun: 4.2, mist: 0x7c281a, mistAmt: 0.6, petal: 1.7 }),
  // vale das teias: poeira de ouro velho
  teias: v('forest', { fog: 0x33200f, hor: 0x8a5220, mid: 0x26140a, cloud: 0x4a2c14, dens: 0.0165, sky: 0xb5a48c, gnd: 0x5a4024, sunC: 0xffd08a, mist: 0x8a5a26, mistAmt: 0.8, ember: 1.3, petal: 0.3 }),
  // cemitério: osso e cinza, quase sem cor
  cemiterio: v('forest', { fog: 0x2b2422, hor: 0x7a5a48, mid: 0x1a1312, cloud: 0x3a2c2a, dens: 0.0135, sky: 0xc0b8ae, gnd: 0x4c4040, sunC: 0xffe6c4, sun: 4, mist: 0x75645c, mistAmt: 1, petal: 0.35, ash: 1.6 }),
  // charco: sangue
  charco: v('forest', { fog: 0x3c0c0f, hor: 0x9a1c16, mid: 0x2a070a, cloud: 0x560f12, dens: 0.0125, sky: 0xb0928a, gnd: 0x6a2422, mist: 0x96201c, mistAmt: 1, ember: 1.2 }),
};

const COL = ['top', 'mid', 'hor', 'fog', 'cloud', 'gold', 'blood', 'sky', 'gnd', 'sunC', 'mist'];
const NUM = ['dens', 'hemi', 'sun', 'mistAmt', 'sunEl', 'sunR', 'eye', 'ray', 'ember', 'petal', 'ash', 'wind', 'halo'];
function compile(l) { const o = {}; for (const k of COL) o[k] = new THREE.Color(l[k]); for (const k of NUM) o[k] = l[k]; return o; }
const compiled = Object.fromEntries(Object.entries(LOOKS).map(([k, l]) => [k, compile(l)]));

/** Mistura corrente: objeto vivo com THREE.Color / números. */
export const cur = compile(LOOKS.bastion);
let target = compiled.bastion, name = 'bastion';
export const lookFor = (area, mood) => (area && LOOKS[area.id] ? area.id : mood);
export function setLook(n, instant) { name = compiled[n] ? n : 'forest'; target = compiled[name]; if (instant) step(1); }
export const lookName = () => name;
function step(k) { for (const c of COL) cur[c].lerp(target[c], k); for (const c of NUM) cur[c] += (target[c] - cur[c]) * k; }

/** aplica nas luzes/névoa da cena e nos uniforms */
export function updateMood(dt, scene, hemi, sun) {
  step(1 - Math.exp(-dt * 0.9));
  scene.fog.color.copy(cur.fog); scene.fog.density = cur.dens;
  hemi.color.copy(cur.sky); hemi.groundColor.copy(cur.gnd); hemi.intensity = cur.hemi;
  sun.color.copy(cur.sunC); sun.intensity = cur.sun;
  U.uMoonCol.value.copy(cur.sunC).multiplyScalar(cur.sun / Math.PI);
  U.uSkyCol.value.copy(cur.sky).multiplyScalar(cur.hemi / Math.PI);
  U.uGndCol.value.copy(cur.gnd).multiplyScalar(cur.hemi / Math.PI);
  U.uGold.value.copy(cur.gold); U.uHor.value.copy(cur.hor);
  U.uMist.value.copy(cur.mist); U.uMistAmt.value = cur.mistAmt; U.uWind.value = cur.wind;
  const e = (cur.sunEl * Math.PI) / 180; U.uSunAt.value.set(0, Math.sin(e), Math.cos(e));
}
