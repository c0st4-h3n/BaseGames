// Climas do mundo. Cada campo é interpolado suavemente ao mudar de área.
// Cores em sRGB. `mood` do contrato = bastion | forest | boss; as sub-regiões do bosque têm variações próprias (só visuais).
import * as THREE from 'three';
import { U } from './uniforms.js';

const base = {
  bastion: {
    top: 0x070b1c, mid: 0x16224a, hor: 0x34436b, fog: 0x1d2741, dens: 0.0082, cloud: 0x4a5a8c, cloudAmt: 0.75, stars: 1, moon: 0xdfe8ff, moonGlow: 0x5f7fd0, moonAmt: 1,
    sky: 0x6c88bc, gnd: 0x343a48, hemi: 2.6, sunC: 0x9fc0ff, sun: 2.1, mist: 0x4a5e94, mistAmt: 0.25,
    ash: [1.0, 0.55, 0.22], ash2: [0.62, 0.66, 0.78], pAmt: 0.75, rise: 0.75, pSize: 0.055, firefly: 0, ray: 0, wind: 0.8, sil: 0x151c33,
  },
  forest: {
    top: 0x061018, mid: 0x10303c, hor: 0x3d7a7c, fog: 0x2a5558, dens: 0.0172, cloud: 0x2f5c66, cloudAmt: 0.55, stars: 0.5, moon: 0xd9fff4, moonGlow: 0x4fb3a8, moonAmt: 1,
    sky: 0x6fb4bd, gnd: 0x35503f, hemi: 2.7, sunC: 0xa6e4ec, sun: 3.5, mist: 0x4f9a99, mistAmt: 0.7,
    ash: [0.55, 1.0, 0.45], ash2: [0.45, 0.85, 0.8], pAmt: 0.9, rise: 0.06, pSize: 0.05, firefly: 1, ray: 1, wind: 1, sil: 0x102a30,
  },
  boss: {
    top: 0x140509, mid: 0x3d0f16, hor: 0xa83a24, fog: 0x4a1d1c, dens: 0.0135, cloud: 0x7c2420, cloudAmt: 1, stars: 0, moon: 0xffb49a, moonGlow: 0xc23a22, moonAmt: 1,
    sky: 0xb06a68, gnd: 0x5a2420, hemi: 3.5, sunC: 0xffb096, sun: 4, mist: 0x83322a, mistAmt: 0.7,
    ash: [1.0, 0.36, 0.1], ash2: [1.0, 0.6, 0.25], pAmt: 1, rise: 1.3, pSize: 0.06, firefly: 0, ray: 0, wind: 1.7, sil: 0x240c0f,
  },
};
const v = (m, o) => ({ ...base[m], ...o });
/** variações visuais por área (id de ZONES[].areas) */
export const LOOKS = {
  ...base,
  clareira: v('forest', { fog: 0x2d5468, hor: 0x467a92, mid: 0x15303f, dens: 0.0135, sunC: 0xb4dcff, sun: 4.3, mist: 0x5c93ad, mistAmt: 0.55 }),
  teias: v('forest', { fog: 0x344f47, hor: 0x55796c, mid: 0x18312f, dens: 0.0205, sky: 0x86b8a0, sunC: 0xc4ecc8, mist: 0x6f9c84, mistAmt: 0.9, ash: [0.7, 1, 0.5], ash2: [0.8, 0.9, 0.8] }),
  cemiterio: v('forest', { fog: 0x36456a, hor: 0x566a98, mid: 0x1b2544, top: 0x080a1a, dens: 0.0165, sky: 0x8a9ad6, gnd: 0x3d4058, sunC: 0xb9c6ff, sun: 4.2, mist: 0x7f92cc, mistAmt: 1, moonGlow: 0x6a7ed8, cloud: 0x46547f, ash: [0.3, 0.9, 1], ash2: [0.6, 0.7, 1], ray: 0.8 }),
  charco: v('forest', { fog: 0x1b5a5e, hor: 0x2a8c88, mid: 0x0b3640, dens: 0.0165, sky: 0x5cc4c4, sunC: 0x9cfff0, mist: 0x3fb4ac, mistAmt: 1.1, ash: [0.25, 1, 0.9], ash2: [0.4, 1, 0.6], pAmt: 1 }),
};

const COL = ['top', 'mid', 'hor', 'fog', 'cloud', 'moon', 'moonGlow', 'sky', 'gnd', 'sunC', 'mist', 'sil'], VEC = ['ash', 'ash2'];
const NUM = ['dens', 'cloudAmt', 'stars', 'moonAmt', 'hemi', 'sun', 'mistAmt', 'pAmt', 'rise', 'pSize', 'firefly', 'ray', 'wind'];
function compile(l) {
  const o = {}; for (const k of COL) o[k] = new THREE.Color(l[k]); for (const k of VEC) o[k] = new THREE.Color(...l[k]); for (const k of NUM) o[k] = l[k]; return o;
}
const compiled = Object.fromEntries(Object.entries(LOOKS).map(([k, l]) => [k, compile(l)]));

/** Mistura corrente: objeto vivo com THREE.Color / números. */
export const cur = compile(LOOKS.bastion);
let target = compiled.bastion, name = 'bastion';
export const lookFor = (area, mood) => (area && LOOKS[area.id] ? area.id : mood);
export function setLook(n, instant) { name = compiled[n] ? n : 'forest'; target = compiled[name]; if (instant) step(1); }
export const lookName = () => name;
function step(k) { for (const c of COL) cur[c].lerp(target[c], k); for (const c of VEC) cur[c].lerp(target[c], k); for (const c of NUM) cur[c] += (target[c] - cur[c]) * k; }

/** aplica nas luzes/névoa da cena e nos uniforms */
export function updateMood(dt, scene, hemi, sun) {
  step(1 - Math.exp(-dt * 1.3));
  scene.fog.color.copy(cur.fog); scene.fog.density = cur.dens;
  hemi.color.copy(cur.sky); hemi.groundColor.copy(cur.gnd); hemi.intensity = cur.hemi;
  sun.color.copy(cur.sunC); sun.intensity = cur.sun;
  U.uMoonCol.value.copy(cur.sunC).multiplyScalar(cur.sun / Math.PI);
  U.uSkyCol.value.copy(cur.sky).multiplyScalar(cur.hemi / Math.PI);
  U.uGndCol.value.copy(cur.gnd).multiplyScalar(cur.hemi / Math.PI);
  U.uMist.value.copy(cur.mist); U.uMistAmt.value = cur.mistAmt; U.uWind.value = cur.wind;
}
