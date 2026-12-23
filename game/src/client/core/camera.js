// Câmera orbital em terceira pessoa: gira com arrasto, zoom com roda/pinça, segue o jogador com suavidade,
// encurta quando o terreno ou uma construção fica no caminho, e se adapta a retrato/paisagem.
import * as THREE from 'three';
import { ZONES } from '../../shared/data/zones.js';
import { clamp, angDiff, lerp } from '../../shared/util.js';

const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const MIN_D = 2.6, MAX_D = 17, MIN_P = -0.18, MAX_P = 1.32;

export function createCamera(ctx, pipe) {
  const cam = pipe.camera, { state } = ctx;
  const pivot = new THREE.Vector3(), look = new THREE.Vector3();
  let yawT = 0, pitchT = 0.23, yaw = 0, pitch = 0.23;
  let distT = state.isTouch ? 8 : 7.4, dist = distT, blocked = 1; // blocked: fração 0..1 da distância livre
  let trauma = 0, traumaDecay = 2, time = 0, intro = 0, fovKick = 0, glide = 0, lastManual = -9, baseFov = 55, offY = 0;

  function fit(w, h) {
    const aspect = w / h;
    // campo de visão vertical confortável em paisagem; em retrato garante largura mínima para enxergar os lados
    let v = 55;
    const minH = 47 * Math.PI / 180;
    v = Math.max(v, 2 * Math.atan(Math.tan(minH / 2) / aspect) * 180 / Math.PI);
    baseFov = Math.min(v, 78);
    if (aspect > 1.9) baseFov = 50; // celular deitado: tela baixa e larga
    // em retrato os controles ocupam a parte de baixo: sobe o personagem na tela
    offY = aspect < 0.8 ? 0.075 : aspect > 1.9 ? 0.02 : 0;
    if (offY) cam.setViewOffset(w, h, 0, Math.round(h * offY), w, h); else cam.clearViewOffset();
    cam.fov = baseFov; cam.updateProjectionMatrix();
  }
  pipe.onResize = fit;

  /** Fração livre do segmento pivô->câmera (1 = nada no caminho). */
  function clearance(px, py, pz, dx, dy, dz, d) {
    const w = ctx.world; let free = 1;
    if (w?.heightAt) {
      for (let i = 1; i <= 7; i++) {
        const t = i / 7, y = py + dy * d * t;
        const g = w.heightAt(px + dx * d * t, pz + dz * d * t) + 0.45;
        if (y < g) { free = Math.max(0, (i - 1) / 7); break; }
      }
    }
    free = Math.min(free, blockers(px, py, pz, dx * d, dy * d, dz * d, 0.35));
    return free;
  }
  /** Interseção do segmento com colisores altos (construções, muralha). Devolve a fração de entrada, ou 1. */
  function blockers(px, py, pz, vx, vy, vz, pad) {
    const cs = ctx.world?.colliders; if (!cs) return 1;
    let best = 1; const a = vx * vx + vz * vz; if (a < 1e-4) return 1;
    for (let i = 0; i < cs.length; i++) {
      const c = cs[i]; const ch = c.h ?? (c.r >= 1.6 ? c.r * 2.2 : 0); if (ch < 2.5 || c.r < 1) continue;
      const r = c.r * 0.92 + pad, ox = px - c.x, oz = pz - c.z;
      const cc = ox * ox + oz * oz - r * r; if (cc <= 0) continue; // pivô já dentro (encostado): ignora
      const b = ox * vx + oz * vz; if (b >= 0) continue;
      const disc = b * b - a * cc; if (disc <= 0) continue;
      const t = (-b - Math.sqrt(disc)) / a;
      if (t < best) { const base = ctx.world.heightAt?.(c.x, c.z) ?? 0; if (py + vy * t < base + ch) best = t; }
    }
    return Math.max(0, best);
  }

  const api = {
    get yaw() { return yaw; },
    get pitch() { return pitch; },
    get dist() { return dist * blocked; },
    pivot, blockers,
    lookBy(dx, dy) {
      const s = (state.isTouch ? 0.0062 : 0.0045);
      yawT -= dx * s; pitchT = clamp(pitchT + dy * s * 0.8, MIN_P, MAX_P); lastManual = time; glide = 0;
    },
    zoomBy(d) { distT = clamp(distT * Math.exp(d), MIN_D, MAX_D); lastManual = time; },
    shake(i, ms = 250) { if (state.settings.shake === false) return; trauma = Math.min(1, Math.max(trauma, i) + i * 0.15); traumaDecay = 1000 / Math.max(80, ms); },
    kick(v) { fovKick = Math.max(fovKick, v); },
    /** Corta para trás do jogador (troca de zona/renascimento), com um pequeno voo de chegada. */
    snap(x, y, z, rot, fly = true) {
      glide = 0; yawT = yaw = rot; pitchT = 0.23; pitch = fly ? 0.5 : 0.23; pivot.set(x, y + 1.55, z);
      intro = fly ? 1 : 0; blocked = 1; dist = distT; lastManual = -9;
    },
    /** Conversa: desliza para um ângulo de três quartos quando o NPC estaria escondido atrás do jogador. */
    sideView(dirYaw) { const d = angDiff(dirYaw, yawT); if (Math.abs(d) < 0.5) glide = (d < 0 ? -0.55 : 0.55) - d; },
    /** heading: direção do movimento (ou null); inFight: não gira sozinha em combate. */
    update(dt, x, y, z, moving, heading, inFight, dead) {
      time += dt;
      if (moving && !dead && time - lastManual > (state.isTouch ? 0.7 : 1.4)) {
        // acompanha curvas aos poucos; andar direto para a câmera não a faz girar
        const k = (state.isTouch ? 1.15 : 0.5) * (inFight ? 0.35 : 1);
        yawT += Math.sin(angDiff(yawT, heading)) * k * dt;
      }
      if (glide) { const g = glide * (1 - Math.exp(-3.2 * dt)); yawT += g; glide -= g; if (Math.abs(glide) < 0.002) glide = 0; }
      if (dead) yawT += dt * 0.09;
      yaw = damp(yaw, yawT, 26, dt); pitch = damp(pitch, pitchT, intro > 0 ? 3.2 : 26, dt);
      dist = damp(dist, distT * (dead ? 1.25 : 1), 9, dt);
      if (intro > 0) intro = Math.max(0, intro - dt / 1.7);
      const jump = (x - pivot.x) ** 2 + (z - pivot.z) ** 2;
      if (jump > 900) pivot.set(x, y + 1.55, z);
      pivot.x = damp(pivot.x, x, 22, dt); pivot.z = damp(pivot.z, z, 22, dt); pivot.y = damp(pivot.y, y + (dead ? 0.7 : 1.55), 9, dt);

      const e = intro * intro * (3 - 2 * intro), d = dist + e * 9;
      const cp = Math.cos(pitch), dx = -Math.sin(yaw) * cp, dy = Math.sin(pitch), dz = -Math.cos(yaw) * cp;
      const free = clearance(pivot.x, pivot.y, pivot.z, dx, dy, dz, d);
      const want = Math.max(free < 1 ? free * 0.96 : 1, Math.min(1, 1.3 / d));
      blocked = want < blocked ? damp(blocked, want, 24, dt) : damp(blocked, want, 3.2, dt);
      const dd = d * blocked;
      cam.position.set(pivot.x + dx * dd, pivot.y + dy * dd, pivot.z + dz * dd);
      if (ctx.world?.heightAt) { const g = ctx.world.heightAt(cam.position.x, cam.position.z) + 0.35; if (cam.position.y < g) cam.position.y = g; }
      look.copy(pivot); look.y += 0.6; // um pouco acima do personagem: o céu entra no quadro
      cam.lookAt(look);

      if (trauma > 0) {
        const s = trauma * trauma, t = time * 34;
        cam.position.x += (Math.sin(t * 1.1) + Math.sin(t * 2.3 + 1)) * 0.11 * s; cam.position.y += (Math.sin(t * 1.7 + 2) + Math.sin(t * 2.9)) * 0.1 * s;
        cam.rotateZ((Math.sin(t * 0.9 + 4) + Math.sin(t * 2.1)) * 0.014 * s);
        trauma = Math.max(0, trauma - dt * traumaDecay * Math.max(0.25, trauma));
        if (trauma < 0.01) trauma = 0;
      }
      const prev = cam.fov; fovKick = damp(fovKick, 0, 5, dt);
      cam.fov = baseFov + fovKick;
      if (Math.abs(prev - cam.fov) > 0.01) cam.updateProjectionMatrix();
      cam.updateMatrixWorld();
    },
  };
  return api;
}
export { damp };
