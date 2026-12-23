// Utilidades puras compartilhadas (sem DOM, sem Node).
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const dist2 = (ax, az, bx, bz) => { const dx = ax - bx, dz = az - bz; return dx * dx + dz * dz; };
export const dist = (ax, az, bx, bz) => Math.sqrt(dist2(ax, az, bx, bz));
/** menor diferença angular b-a em (-PI, PI] */
export function angDiff(a, b) { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d <= -Math.PI) d += Math.PI * 2; return d; }
export const lerpAngle = (a, b, t) => a + angDiff(a, b) * t;
/** yaw que olha de (ax,az) para (bx,bz); 0 = +Z */
export const yawTo = (ax, az, bx, bz) => Math.atan2(bx - ax, bz - az);

/** PRNG determinístico (mulberry32). rng() -> [0,1) */
export function makeRng(seed) {
  let s = seed >>> 0;
  return function rng() {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function hashStr(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

/** ruído de valor 2D suave em [0,1], determinístico */
export function valueNoise(x, z, seed = 0) {
  const xi = Math.floor(x), zi = Math.floor(z);
  const xf = x - xi, zf = z - zi;
  const h = (a, b) => { let n = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(seed, 1442695041); n = Math.imul(n ^ (n >>> 13), 1274126177); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
  const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  return lerp(lerp(h(xi, zi), h(xi + 1, zi), u), lerp(h(xi, zi + 1), h(xi + 1, zi + 1), u), v);
}
export function fbm(x, z, seed = 0, oct = 4) { let a = 0.5, f = 1, s = 0, n = 0; for (let i = 0; i < oct; i++) { s += a * valueNoise(x * f, z * f, seed + i * 17); n += a; a *= 0.5; f *= 2; } return s / n; }
/** distância de ponto a segmento */
export function distToSeg(px, pz, ax, az, bx, bz) { const vx = bx - ax, vz = bz - az; const l2 = vx * vx + vz * vz || 1; const t = clamp(((px - ax) * vx + (pz - az) * vz) / l2, 0, 1); return Math.hypot(px - (ax + vx * t), pz - (az + vz * t)); }
