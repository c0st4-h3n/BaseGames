// Pré-visualização 3D do herói na criação de personagem (renderer próprio, descartado ao entrar no mundo).
import * as THREE from 'three';
import { applyGameMaterials } from '../assets.js';
import { LOOK_SKIN, LOOK_HAIR, LOOK_DYE } from '../../shared/protocol.js';

export function createPreview(ctx, canvas) {
  const h = ctx.assets?.cloneSkinned?.('hero'); if (!h) return null;
  let r; try { r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' }); } catch { return null; }
  r.setPixelRatio(Math.min(2, devicePixelRatio || 1)); r.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, 1, .1, 50), root = new THREE.Group(); root.add(h.scene); scene.add(root);
  scene.add(new THREE.HemisphereLight(0xaebcd8, 0x2a2230, 1.7));
  const key = new THREE.DirectionalLight(0xffd6a3, 2.6); key.position.set(2.5, 3.5, 4); scene.add(key);
  const rim = new THREE.DirectionalLight(0x6fc7ff, 2.2); rim.position.set(-3, 2.5, -3.5); scene.add(rim);
  const mixer = new THREE.AnimationMixer(h.scene), clip = (n) => THREE.AnimationClip.findByName(h.animations, n);
  let act = null; const play = (n, once) => { const c = clip(n); if (!c) return; const a = mixer.clipAction(c); a.reset(); a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, once ? 1 : Infinity); a.clampWhenFinished = !!once; if (act && act !== a) a.crossFadeFrom(act, .2); a.play(); act = a; };
  mixer.addEventListener('finished', () => play('idle')); play('idle');
  let yaw = .35, vy = 0, drag = null, w = 0, hh = 0, alive = true, last = 0;
  canvas.addEventListener('pointerdown', (e) => { drag = e.clientX; try { canvas.setPointerCapture(e.pointerId); } catch { /* ok */ } });
  canvas.addEventListener('pointermove', (e) => { if (drag == null) return; vy = (e.clientX - drag) * .012; yaw += vy; drag = e.clientX; });
  const up = () => { drag = null; }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  function set(look) {
    const g = look.gear || {}, chest = g.chest || 'chest_cloth', weapon = g.weapon || 'sword_rusty', helm = g.helm || null;
    h.scene.traverse((o) => {
      if (!o.isMesh) return; let n = o.name, p = o; while (p && !/^(body|hair_|chest_|helm_|sword_|axe_|greatsword_|blade_)/.test(n)) { p = p.parent; n = p ? p.name : ''; if (p === h.scene || !p) break; }
      o.frustumCulled = false;
      if (/^hair_/.test(n)) o.visible = !helm && n.startsWith('hair_' + look.hairStyle); else if (/^chest_/.test(n)) o.visible = n.startsWith(chest); else if (/^helm_/.test(n)) o.visible = !!helm && n.startsWith(helm); else if (/^(sword|axe|greatsword|blade)_/.test(n)) o.visible = n.startsWith(weapon);
    });
    applyGameMaterials(h.scene, { mat_skin: LOOK_SKIN[look.skin], mat_hair: LOOK_HAIR[look.hair], mat_primary: LOOK_DYE[look.primary], mat_secondary: LOOK_DYE[look.secondary] });
  }
  function frame(t) {
    if (!alive) return; requestAnimationFrame(frame);
    const cw = canvas.clientWidth, ch = canvas.clientHeight; if (!cw || !ch) return;
    if (cw !== w || ch !== hh) { w = cw; hh = ch; r.setSize(w, hh, false); cam.aspect = w / hh; const half = Math.tan(cam.fov * Math.PI / 360), dist = Math.max(1.12 / half, .82 / (half * cam.aspect)); cam.position.set(0, 1.25, dist); cam.lookAt(0, .98, 0); cam.updateProjectionMatrix(); }
    const dt = Math.min(.1, (t - last) / 1000 || 0); last = t; if (drag == null) { yaw += vy; vy *= .92; }
    root.rotation.y = yaw; mixer.update(dt); r.render(scene, cam);
  }
  requestAnimationFrame(frame);
  return { set, play: (n) => play(n, true), dispose() { alive = false; mixer.stopAllAction(); r.dispose(); try { r.forceContextLoss(); } catch { /* ok */ } } };
}
