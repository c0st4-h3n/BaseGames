// Palco 3D da escolha de classe e retratos feitos com os modelos reais do jogo.
// Usa contextos WebGL próprios: nada aqui toca no renderer do core.
import * as THREE from 'three';
import { makeHero, makeMob, modelReady } from '../core/models.js';
import { MONSTERS } from '../../shared/data/monsters.js';

function makeRenderer(canvas, alpha = true) {
  let r; try { r = new THREE.WebGLRenderer({ canvas, alpha, antialias: true, powerPreference: 'low-power' }); } catch { return null; }
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15; return r;
}
function lights(scene, k = 1) {
  scene.add(new THREE.HemisphereLight(0xcbb8a0, 0x2a0a0a, 1.0 * k));
  const add = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i * k); l.position.set(x, y, z); scene.add(l); return l; };
  add(0xffe2b8, 2.6, 2.2, 3.4, 4); add(0xffb347, 3.4, -2.5, 3, -4); add(0xffc266, 2.2, 3.5, 2, -3); add(0xb0101c, 1.5, -4, -1, 2.5);
}
const clip = (m, names) => { for (const n of names) if (m.clips?.get(n)) return m.clips.get(n); return null; };

/** Selo dourado no chão sob o herói escolhido. */
function sealTexture() {
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), h = N / 2, T = Math.PI * 2; g.translate(h, h);
  const ring = (r, w, a) => { g.beginPath(); g.arc(0, 0, r, 0, T); g.lineWidth = w; g.strokeStyle = `rgba(255,206,120,${a})`; g.stroke(); };
  const gr = g.createRadialGradient(0, 0, 10, 0, 0, h); gr.addColorStop(0, 'rgba(190,40,30,.55)'); gr.addColorStop(.55, 'rgba(120,60,16,.22)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(-h, -h, N, N);
  ring(236, 2.5, 1); ring(214, 1.2, .7); ring(150, 1.6, .8); ring(96, 1, .5);
  g.lineCap = 'round'; for (let i = 0; i < 72; i++) { g.save(); g.rotate(i / 72 * T); g.beginPath(); g.moveTo(0, -214); g.lineTo(0, i % 6 ? -222 : -236); g.strokeStyle = 'rgba(255,214,140,.85)'; g.lineWidth = 1.4; g.stroke(); g.restore(); }
  for (const o of [0, T / 6]) { g.beginPath(); for (let i = 0; i < 3; i++) { const a = o + i / 3 * T; g[i ? 'lineTo' : 'moveTo'](Math.sin(a) * 214, -Math.cos(a) * 214); } g.closePath(); g.strokeStyle = 'rgba(255,206,120,.6)'; g.lineWidth = 1.3; g.stroke(); }
  for (let i = 0; i < 6; i++) { g.save(); g.rotate(i / 6 * T); g.translate(0, -182); g.beginPath(); g.moveTo(0, -11); g.lineTo(7, 0); g.lineTo(0, 11); g.lineTo(-7, 0); g.closePath(); g.fillStyle = i % 2 ? 'rgba(220,40,44,.95)' : 'rgba(255,222,150,.95)'; g.fill(); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/**
 * Palco com um herói por classe. order: ids das classes, da esquerda para a direita.
 * Devolve null sem WebGL ou sem o modelo do herói.
 */
export function createStage(canvas, order) {
  if (!modelReady('hero')) return null;
  const r = makeRenderer(canvas); if (!r) return null; r.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .1, 60); scene.fog = new THREE.Fog(0x070404, 9, 26); lights(scene);
  const tex = sealTexture(), seal = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 2.5), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); seal.rotation.x = -Math.PI / 2; seal.position.y = .01; scene.add(seal);
  const GAP = 1.75, slots = order.map((cls, i) => { const g = new THREE.Group(); g.position.x = (i - (order.length - 1) / 2) * GAP; scene.add(g); return { cls, g, m: null, mix: null, act: null, k: 0, key: '' }; });
  let sel = 1, close = 0, closeT = 0, cx = null, yaw = 0, vy = 0, drag = null, moved = 0, w = 0, hh = 0, alive = true, last = 0, onPick = null;

  function idle(s, fade = .3) { const c = clip(s.m, ['idle_' + s.cls, 'idle']); if (!c) return; const a = s.mix.clipAction(c); a.reset().setLoop(THREE.LoopRepeat, Infinity); if (s.act && s.act !== a) a.crossFadeFrom(s.act, fade); a.play(); s.act = a; }
  function flourish(i) {
    const s = slots[i]; if (!s?.m || !s.mix) return; const c = clip(s.m, { knight: ['execute', 'attack2'], mage: ['cast_big', 'cast'], assassin: ['twin', 'stab1', 'attack1'] }[s.cls] || ['cheer']); if (!c) return;
    const a = s.mix.clipAction(c); a.reset().setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; if (s.act && s.act !== a) a.crossFadeFrom(s.act, .15); a.play(); s.act = a;
  }
  function setLook(i, look) {
    const s = slots[i], key = JSON.stringify(look); if (key === s.key) return; const m = makeHero(look); if (!m) return; s.key = key;
    const t = s.act?.time || 0; if (s.m) { s.mix.stopAllAction(); s.g.remove(s.m.scene); s.m.dispose(); }
    s.m = m; s.act = null; m.mesh.frustumCulled = false; m.mesh.castShadow = false; s.g.add(m.scene); s.mix = new THREE.AnimationMixer(m.scene); s.mix.addEventListener('finished', () => idle(s)); idle(s, 0); if (s.act) s.act.time = t % (s.act.getClip().duration || 1);
  }

  canvas.addEventListener('pointerdown', (e) => { drag = e.clientX; moved = 0; try { canvas.setPointerCapture(e.pointerId); } catch { /* ok */ } });
  canvas.addEventListener('pointermove', (e) => { if (drag == null) return; const d = e.clientX - drag; moved += d; drag = e.clientX; if (wide() || close) { vy = d * .012; yaw += vy; } });
  const up = (e) => {
    if (drag == null) return; drag = null;
    if (e.type !== 'pointerup' || close) return;
    if (!wide() && Math.abs(moved) > 36) onPick?.(Math.max(0, Math.min(slots.length - 1, sel - Math.sign(moved))));
    else if (Math.abs(moved) < 8 && wide()) { const b = canvas.getBoundingClientRect(), v = new THREE.Vector3(); let bi = sel, bd = 1e9; slots.forEach((s, i) => { const d = Math.abs((v.set(s.g.position.x, 1, 0).project(cam).x * .5 + .5) * b.width - (e.clientX - b.left)); if (d < bd) { bd = d; bi = i; } }); onPick?.(bi); }
  };
  canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  const wide = () => w / (hh || 1) > 1.4;

  function frame(t) {
    if (!alive) return; requestAnimationFrame(frame);
    const cw = canvas.clientWidth, ch = canvas.clientHeight; if (!cw || !ch) return;
    if (cw !== w || ch !== hh) { w = cw; hh = ch; r.setSize(w, hh, false); cam.aspect = w / hh; cam.updateProjectionMatrix(); }
    const dt = Math.min(.1, (t - last) / 1000 || 0); last = t; const e = 1 - Math.exp(-dt * 5);
    closeT += (close - closeT) * e; const tx = wide() && !close ? 0 : slots[sel].g.position.x; cx = cx == null ? tx : cx + (tx - cx) * e;
    const half = Math.tan(cam.fov * Math.PI / 360), full = 1.13 / half, fit = wide() ? Math.max(full, 2.75 / (half * cam.aspect)) : Math.max(full, .74 / (half * cam.aspect)), near = Math.max(.74 / half, .5 / (half * cam.aspect)), dist = fit + (near - fit) * closeT;
    cam.position.set(cx, 1.12 + .28 * closeT, dist); cam.lookAt(cx, .93 + .32 * closeT, 0);
    if (drag == null) { yaw += vy; vy *= .93; if (!close) yaw *= 1 - e * .4; }
    slots.forEach((s, i) => {
      const on = i === sel; s.k += ((on ? 1 : 0) - s.k) * e; s.g.position.z = -1.5 + s.k * 1.5; s.g.rotation.y = (on ? yaw : 0) + (1 - s.k) * (sel - i) * -.0 + .0; s.g.visible = on || closeT < .6;
      s.g.scale.setScalar(.94 + .06 * s.k); if (s.mix && s.g.visible) s.mix.update(dt * (.35 + .65 * s.k));
    });
    seal.position.x = slots[sel].g.position.x; seal.position.z = slots[sel].g.position.z; seal.rotation.z = t * .00012; seal.scale.setScalar(.6 + .4 * slots[sel].k);
    r.render(scene, cam);
  }
  requestAnimationFrame(frame);
  return {
    setLook, flourish, get wide() { return wide(); }, set onPick(f) { onPick = f; },
    select(i, silent) { sel = i; yaw = 0; vy = 0; if (!silent) flourish(i); }, close(v) { close = v ? 1 : 0; yaw = 0; },
    dispose() { alive = false; for (const s of slots) { s.mix?.stopAllAction(); s.m?.dispose(); } tex.dispose(); r.dispose(); try { r.forceContextLoss(); } catch { /* ok */ } },
  };
}

// ---------------------------------------------------------------- retratos
let studio; // undefined = ainda não criado; null = indisponível
const cache = new Map(), queue = [];
function getStudio() {
  if (studio !== undefined) return studio;
  const cv = document.createElement('canvas'), r = makeRenderer(cv); if (!r) return (studio = null); r.setPixelRatio(1); r.setSize(224, 224, false); r.toneMappingExposure = 1.35;
  const scene = new THREE.Scene(); lights(scene, 1.15); return (studio = { cv, r, scene, cam: new THREE.PerspectiveCamera(20, 1, .1, 80) });
}
const FRAME = { // enquadramento por monstro: altura do centro (fração), abertura (fração da altura), giro
  wolf: [.72, .95, .62], spider: [.55, 1.15, .3], skeleton: [.84, .44, .3], wisp: [.55, .85, .15], treant: [.72, .46, .25], morvak: [.82, .42, .2], dummy: [.8, .4, .3],
};
function shoot(job) {
  const S = getStudio(); if (!S) return null;
  const m = job.mob ? makeMob(MONSTERS[job.mob]?.model || job.mob) : makeHero(job.look); if (!m || m.incomplete) { m?.dispose(); return m ? 'wait' : null; }
  let y, span, rot, cx = 0; S.scene.add(m.scene); if (m.mesh) m.mesh.frustumCulled = false;
  const c = clip(m, job.mob ? ['idle'] : ['idle']); if (c) { const mix = new THREE.AnimationMixer(m.scene); mix.clipAction(c).play(); mix.update(.01); }
  const f = job.mob && (FRAME[job.mob] || [.75, .6, .3]); rot = f ? f[2] : .42; m.scene.rotation.y = rot; m.scene.updateMatrixWorld(true);
  const head = m.bones.get('head'), H = m.height || 1.8;
  if (!f) { const v = new THREE.Vector3(); head?.getWorldPosition(v); y = head ? v.y + .07 : H * .86; cx = v.x; span = .58; }
  else if (head && job.mob !== 'spider' && job.mob !== 'wisp') { const v = new THREE.Vector3(); head.getWorldPosition(v); y = v.y; cx = v.x; span = H * f[1]; } else { y = H * f[0]; span = H * f[1]; }
  const d = span / 2 / Math.tan(Math.PI / 18); S.cam.position.set(cx, y + span * .06, d + (job.mob ? H * .2 : 0)); S.cam.lookAt(cx, y - span * .05, 0); S.r.setClearColor(0, 0); S.r.render(S.scene, S.cam);
  const out = document.createElement('canvas'); out.width = out.height = 224; out.getContext('2d').drawImage(S.cv, 0, 0); S.scene.remove(m.scene); m.dispose(); return out;
}
/**
 * Preenche `el` com o retrato: desenho na hora e, assim que possível, o modelo 3D real.
 * @param {HTMLElement} el @param {{look?:object, mob?:string}} job @param {string} svg reserva desenhada
 */
export function portrait(el, job, svg) {
  const key = job.mob ? 'm:' + job.mob : 'p:' + JSON.stringify(job.look); el._face = key; el.innerHTML = svg;
  const c = cache.get(key); if (c) return put(el, c);
  if (!queue.some((q) => q.el === el && q.key === key)) queue.push({ el, key, job, tries: 0 });
}
function put(el, src) { const c = document.createElement('canvas'); c.className = 'face3d'; c.width = c.height = src.width; c.getContext('2d').drawImage(src, 0, 0); el.textContent = ''; el.append(c); }
let wait = 0;
/** Processa no máximo um retrato por vez (chamado no update da UI). */
export function updatePortraits(dt) {
  if ((wait -= dt) > 0 || !queue.length) return; wait = .12; const q = queue.shift(); if (q.el._face !== q.key || !q.el.isConnected) return;
  let c = cache.get(q.key);
  if (!c) { try { c = shoot(q.job); } catch (e) { console.warn('[ui] retrato', e); c = null; } if (c === 'wait') { if (q.tries++ < 40) { queue.push(q); wait = .5; } return; } if (c) { cache.set(q.key, c); if (cache.size > 40) cache.delete(cache.keys().next().value); } }
  if (c) put(q.el, c);
}
