// Entidades na cena: criação/remoção, interpolação de rede, animação, reações a combate, placas, sombras e contorno.
import * as THREE from 'three';
import { FLAG_COMBAT, FLAG_MOVING } from '../../shared/protocol.js';
import { SKILLS } from '../../shared/data/classes.js';
import { MONSTERS } from '../../shared/data/monsters.js';
import { NPCS } from '../../shared/data/npcs.js';
import { npcQuestStatus } from '../../shared/questlogic.js';
import { clamp, angDiff, lerpAngle, yawTo } from '../../shared/util.js';
import { LOOKS, outlineMaterial, makeHero, clsOf, gearReady, makeMob, makePlaceholder, modelReady, purgeModels, linkWorldLight } from './models.js';
import { Animator } from './animator.js';
import { Plates, Shadows, MARK } from './plates.js';
import { damp } from './camera.js';

// instante do impacto dentro de cada clipe do herói (s) — docs/ART.md
const HERO_IMPACT = { attack1: 0.28, attack2: 0.3, execute: 0.55, charge: 0.4, cast: 0.35, whirl: 0.2, cast_bolt: 0.3, cast_big: 0.45, blink: 0.14, nova: 0.6, ward: 0.3, channel: 1.1, stab1: 0.16, stab2: 0.16, twin: 0.18, shadowstep: 0.22, throw: 0.25, vanish: 0.16, flurry: 0.2 };
const FULL_BODY = { whirl: 1, execute: 1, charge: 1, nova: 1, channel: 1, shadowstep: 1, flurry: 1, blink: 1 };
/** Ataque básico: variação de golpes por classe. */
const COMBO = { basic: ['attack1', 'attack1', 'attack2'], a_basic: ['stab1', 'stab2'], m_basic: ['cast_bolt'] };
const STRIDE = { _mage: 2.9, _assassin: 4.4 }; // m/s em que a corrida da classe não patina com timeScale 1 (cavaleiro: 3,2); teto de 1,5x: acima disso o passo fica frenético
const DELAY = 120;          // ms de atraso da interpolação (1 snapshot + folga)
const SN = 8;               // snapshots guardados por entidade
const BAR = { enemy: [0.72, 0.07, 0.08], elite: [0.6, 0.03, 0.13], boss: [0.86, 0.1, 0.05], ally: [0.84, 0.65, 0.27] }; // sangue para inimigos, ouro para aliados
const RANGE = { low: { draw: 62, plate: 24, anim: 20 }, medium: { draw: 88, plate: 30, anim: 28 }, high: { draw: 125, plate: 36, anim: 40 } };

const _a = new THREE.Vector3(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _qy = new THREE.Quaternion(), _up = new THREE.Vector3(0, 1, 0);
const _fr = new THREE.Frustum(), _pm = new THREE.Matrix4(), _sph = new THREE.Sphere();

function mobAnim(id) {
  if (!id) return 'attack';
  if (/slam/.test(id)) return 'special'; if (/sweep/.test(id)) return 'special2'; if (/roots|summon/.test(id)) return 'cast'; if (/enrage/.test(id)) return 'enrage';
  return 'attack';
}

class View {
  constructor(ent) {
    this.id = ent.id; this.ent = ent; this.kind = ent.kind; this.humanoid = ent.kind !== 'mob';
    this.def = ent.kind === 'mob' ? MONSTERS[ent.def] : ent.kind === 'npc' ? NPCS[ent.def] : null;
    this.obj = new THREE.Group(); this.obj.name = 'ent_' + ent.id;
    this.tilt = new THREE.Group(); this.obj.add(this.tilt);
    this.scale = (this.def && this.def.scale) || 1;
    this.height = ent.kind === 'mob' ? (this.def?.height || 1.5) * this.scale : 1.85;
    this.radius = ent.kind === 'mob' ? this.def?.radius || 0.6 : 0.45;
    this.model = null; this.anim = null; this.placeholder = false;
    // rede
    this.buf = new Float64Array(SN * 4); this.bn = 0; this.force = null; this._force = { fx: 0, fz: 0, fr: 0, x: 0, z: 0, rot: 0, t: 0, dur: 0, kind: '' };
    // movimento medido
    this.lx = ent.x; this.lz = ent.z; this.lrot = ent.rot; this.speed = 0; this.gait = 'idle'; this.lean = 0; this.y = 0; this.gy = NaN; this.gx = NaN; this.gz = NaN; this.sx = 0; this.sz = 0;
    // reações
    this.flash = 0; this.kx = 0; this.kz = 0; this.vx = 0; this.vz = 0; this.punch = 0; this.freeze = 0; this.mat = null;
    this.pop = 1; this.leaving = 0; this.sink = 0; this.combo = 0; this.stepPhase = 0;
    this.swings = Array.from({ length: 8 }, () => ({ at: 0, skill: '', i: 0 })); this.nswing = 0;
    this.headYaw = 0; this.faceYaw = null; this.faceUntil = 0; this.greetAt = 0; this.talkUntil = 0; this.homeRot = ent.rot;
    // placas
    this.slot = -1; this.slotKey = ''; this.plateOn = false; this.plateA = 0; this.lag = 1; this.lagHold = 0; this.dist = 0; this.mark = -1; this.occl = 0; this.crowd = false; this.shown = false; this.px = 0; this.py = 0; this.pw = 0; this.occlAt = 0; this.wounded = 0;
    this.attached = false; this.inView = true; this.acc = 0; this.skip = 0; this.wasDead = !!ent.dead;
  }
  headPos(out) { return out.set(this.obj.position.x, this.obj.position.y + (this.ent.dead ? 0.7 : this.height * this.pop + 0.25), this.obj.position.z); }
  centerPos(out) { return out.set(this.obj.position.x + this.kx, this.obj.position.y + this.height * (this.ent.dead ? 0.2 : 0.55), this.obj.position.z + this.kz); }
  bone(name) { return this.model?.bones.get(name) || null; }
}

export function createEntities(ctx, pipe, cam) {
  const { state, bus } = ctx, scene = pipe.scene;
  const views = new Map(), list = []; // list = views + fantasmas saindo de cena
  const plates = new Plates(pipe.renderer, pipe.overlay), shadows = new Shadows(scene);
  const outlines = { target: mkOutline(0xd8141c), hover: mkOutline(0xe9dcc0) };
  let hoverId = 0, loading = true, marksDirty = true, marksAt = 0, offset = null, retryAt = 0, freezeSelf = 0, now = 0, drawn = 0, animated = 0;

  function mkOutline(color) { const m = outlineMaterial(color); return { mat: m, mesh: null, view: null, color: m.color }; }

  // ---------------------------------------------------------------- criação
  function build(v) {
    const e = v.ent; let m = null;
    try { m = v.humanoid ? makeHero(v.kind === 'npc' ? v.def?.look : e.look) : makeMob(v.def?.model || e.def); } catch (err) { console.warn('[core] modelo inválido:', err); }
    v.placeholder = !m;
    if (!m) {
      const mob = v.kind === 'mob', col = mob ? { beast: 0x5c6675, bone: 0xb9b49c, insect: 0x4b3560, spirit: 0x3fb6c9, wood: 0x5a4a32, giant: 0x3f5a49 }[v.def?.sfx] || 0x6a5a5a : v.kind === 'npc' ? 0x8a5a1c : 0x3a4f7a;
      m = makePlaceholder(mob ? 'mob' : 'hero', col, v.height);
    }
    if (v.model) { v.tilt.remove(v.model.scene); v.anim.dispose(); v.model.dispose(); }
    const old = v.anim;
    v.model = m; v.tilt.add(m.scene); v.mat = null; v.anim = new Animator(m, v.humanoid && !v.placeholder, v.humanoid ? e.cls || clsOf(v.kind === 'npc' ? v.def?.look : e.look) : '');
    v.runs = v.anim.has('run'); v.head = v.humanoid ? m.bones.get('head') || null : null; v.headRest = null;
    if (m.mesh?.boundingSphere) v.model.mesh.frustumCulled = false; // o recorte é feito aqui, junto com a animação
    if (e.dead) v.anim.die(true); else if (old) { v.anim.setLoco(old.loco, old.rate); }
    v.anim.update(0.001);
    for (const k in outlines) if (outlines[k].view === v) detachOutline(outlines[k]);
  }
  function add(ent, pop) {
    const prev = views.get(ent.id); if (prev) destroy(prev);
    const v = new View(ent); v.pop = pop ? 0.01 : 1; views.set(ent.id, v); list.push(v);
    build(v); pushSnap(v, null, ent.x, ent.z, ent.rot);
    v.obj.position.set(ent.x, heightAt(ent.x, ent.z), ent.z); v.obj.rotation.y = ent.rot;
    if (ent.sitting) v.anim.play('sit', { hold: true, full: true });
    marksDirty = true; return v;
  }
  function destroy(v) {
    for (const k in outlines) if (outlines[k].view === v) detachOutline(outlines[k]);
    plates.release(v); if (v.attached) scene.remove(v.obj);
    v.anim.dispose(); v.model.dispose();
    if (views.get(v.id) === v) views.delete(v.id);
    const i = list.indexOf(v); if (i > -1) { list[i] = list[list.length - 1]; list.pop(); }
  }
  function clear() { for (let i = list.length - 1; i >= 0; i--) destroy(list[i]); purgeModels(); offset = null; hoverId = 0; }
  const heightAt = (x, z) => ctx.world?.heightAt?.(x, z) ?? 0;

  // ---------------------------------------------------------------- rede -> posição
  function pushSnap(v, t, x, z, rot) {
    const b = v.buf;
    if (t === null) { b[0] = -1e12; b[1] = x; b[2] = z; b[3] = rot; v.bn = 1; return; }
    const o = (v.bn - 1) * 4;
    if (v.bn && t - b[o] > 180) { // estava parado: o movimento começou há um intervalo, não há 5 s
      if (v.bn === SN) { b.copyWithin(0, 4); v.bn--; }
      const p = (v.bn - 1) * 4, q = v.bn * 4; b[q] = t - 100; b[q + 1] = b[p + 1]; b[q + 2] = b[p + 2]; b[q + 3] = b[p + 3]; v.bn++;
    }
    if (v.bn === SN) { b.copyWithin(0, 4); v.bn--; }
    const n = v.bn * 4; b[n] = t; b[n + 1] = x; b[n + 2] = z; b[n + 3] = rot; v.bn++;
  }
  function sample(v, t) {
    const b = v.buf, e = v.ent; let i = v.bn - 1;
    while (i > 0 && b[i * 4] > t) i--;
    const o = i * 4;
    if (i === v.bn - 1 || b[o] > t) { e.x = b[o + 1]; e.z = b[o + 2]; e.rot = lerpAngle(e.rot, b[o + 3], 0.2); return; }
    const k = clamp((t - b[o]) / Math.max(1, b[o + 4] - b[o]), 0, 1);
    e.x = b[o + 1] + (b[o + 5] - b[o + 1]) * k; e.z = b[o + 2] + (b[o + 6] - b[o + 2]) * k; e.rot = lerpAngle(b[o + 3], b[o + 7], k);
  }
  /** Movimento forçado (investida, empurrão). true enquanto estiver em curso. */
  function runForce(v) {
    const f = v.force; if (!f) return false;
    const k = f.dur > 0 ? clamp((now - f.t) / f.dur, 0, 1) : 1;
    const s = f.kind === 'knock' ? 1 - (1 - k) ** 3 : k < 0.5 ? 2 * k * k * 0.9 + k * 0.1 : 1 - ((-2 * k + 2) ** 2) / 2;
    const e = v.ent; e.x = f.fx + (f.x - f.fx) * s; e.z = f.fz + (f.z - f.fz) * s; if (f.kind !== 'knock') e.rot = lerpAngle(f.fr, f.rot, Math.min(1, k * 3));
    if (k >= 1) { e.x = f.x; e.z = f.z; v.force = null; if (f.hide) { v.pop = 0.35; v.rrot = e.rot; v.yinit = false; } pushSnap(v, null, f.x, f.z, e.rot); }
    return true;
  }

  // ---------------------------------------------------------------- mensagens
  bus.on('zone:loading', () => { loading = true; clear(); });
  bus.on('s:zone', () => {
    linkWorldLight(ctx.world); clear(); loading = false; for (const e of state.ents.values()) add(e, false);
    const me = views.get(state.selfId); if (me) cam.snap(me.ent.x, heightAt(me.ent.x, me.ent.z), me.ent.z, me.ent.rot, true);
  });
  bus.on('s:enter', (m) => { if (loading) return; const e = state.ents.get(m.e.id); if (e) add(e, true); });
  bus.on('s:leave', (m) => { const v = views.get(m.id); if (!v) return; views.delete(m.id); v.leaving = 0.001; if (hoverId === m.id) hoverId = 0; });
  bus.on('s:snap', (m) => {
    if (loading) return;
    const o = performance.now() - m.time; if (offset === null || Math.abs(o - offset) > 600) offset = o; else offset += (o - offset) * 0.04;
    const a = m.a;
    for (let i = 0; i < a.length; i += 5) { if (a[i] === state.selfId) continue; const v = views.get(a[i]); if (v && !v.force) pushSnap(v, m.time, a[i + 1], a[i + 2], a[i + 3]); }
  });
  bus.on('s:move', (m) => {
    const v = views.get(m.id); if (!v) return; const e = v.ent, f = v._force;
    if (m.kind === 'teleport' || !(m.ms > 0)) {
      const far = Math.hypot(e.x - m.x, e.z - m.z); // some e reaparece: nada de deslizar
      v.force = null; e.x = m.x; e.z = m.z; e.rot = m.rot; pushSnap(v, null, m.x, m.z, m.rot); v.lx = m.x; v.lz = m.z; v.speed = 0; v.rrot = m.rot; v.faceYaw = null; v.yinit = false; if (m.skill) v.pop = 0.35; // sem skill = correção de posição, sem firula
      if (m.id === state.selfId) { ctx.core.player.stop(); if (far > 22) cam.snap(m.x, heightAt(m.x, m.z), m.z, m.rot, false); }
      return;
    }
    f.fx = e.x; f.fz = e.z; f.fr = e.rot; f.x = m.x; f.z = m.z; f.rot = m.rot; f.t = performance.now(); f.dur = m.ms; f.kind = m.kind; f.hide = m.skill === 'shadowstep'; v.force = f;
    if (m.id === state.selfId) { ctx.core.player.stop(); if (m.kind === 'dash') cam.kick(10); }
  });
  bus.on('s:look', (m) => { const v = views.get(m.id); if (v && v.kind === 'player') { build(v); v.punch = 1; } });
  bus.on('s:cast', (m) => {
    const v = views.get(m.src); if (!v || v.ent.dead) return;
    const ms = m.ms > 0 ? m.ms : 300, dst = m.dst && m.dst !== m.src ? views.get(m.dst) : null;
    if (dst && m.src !== state.selfId) { v.faceYaw = yawTo(v.ent.x, v.ent.z, dst.ent.x, dst.ent.z); v.faceUntil = now + ms + 150; }
    if (v.humanoid) {
      const sk = SKILLS[m.skill]; let name = sk?.anim || 'attack1';
      const combo = COMBO[m.skill]; if (combo) name = combo[v.combo++ % combo.length];
      const imp = HERO_IMPACT[name] || 0.3;
      v.anim.play(name, { rate: clamp(imp * 1000 / ms, 0.6, 1.7), full: !!FULL_BODY[name], prio: combo ? 2 : 3, fade: 0.06, extra: name === 'channel' ? 0.5 : 0 });
      const n = sk?.ticks || sk?.hits || 1;
      if (sk?.type !== 'buff' && sk?.type !== 'blink') { if (n > 1) for (let i = 0; i < n; i++) swing(v, ms + i * sk.tickMs - 60, m.skill, i); else swing(v, ms - 60, m.skill, 0); }
    } else {
      const name = mobAnim(m.skill), d = v.anim.duration(name) * 1000;
      const special = name !== 'attack';
      v.anim.play(name, { rate: special ? clamp(d * 0.97 / ms, 0.5, 1.6) : 1, prio: special ? 4 : 2, fade: 0.1, full: true });
      swing(v, ms - 60, m.skill, 0);
    }
  });
  function swing(v, delay, skill, i) { const s = v.swings[v.nswing++ % 8]; s.at = now + Math.max(0, delay); s.skill = skill; s.i = i; }
  bus.on('s:hit', (m) => {
    const v = views.get(m.dst), src = views.get(m.src); if (!v || m.kind === 'heal') return;
    v.wounded = now + 6000; if (m.kind === 'miss') return;
    if (m.kind === 'poison') { v.flash = 0.05; return; }
    const self = m.dst === state.selfId, mine = m.src === state.selfId, big = m.crit || m.skill === 'execute' || m.skill === 'eclipse';
    v.flash = big ? 0.13 : 0.085; v.flashSelf = self; v.punch = big ? 1 : 0.65;
    if (src) { // empurrãozinho visual na direção do golpe
      const dx = v.ent.x - src.ent.x, dz = v.ent.z - src.ent.z, l = Math.hypot(dx, dz) || 1, k = (big ? 3.4 : 2.1) / Math.max(1, v.radius * 1.2); v.vx += dx / l * k; v.vz += dz / l * k;
    }
    if (mine) { const t = big ? 85 : 38; v.freeze = now + t; freezeSelf = now + t; if (big) cam.shake(0.32, 220); }
    if (self) { pipe.hurt = Math.min(1, pipe.hurt + 0.35 + m.dmg / Math.max(1, v.ent.maxHp)); cam.shake(clamp(0.18 + m.dmg / Math.max(1, v.ent.maxHp) * 1.4, 0.18, 0.75), 240); }
    if (!v.anim.busy && !v.force && !(v.def?.boss)) v.anim.play('hit', { prio: 0, fade: 0.05 });
  });
  bus.on('s:die', (m) => { const v = views.get(m.id); if (v) { die(v); marksDirty = true; } });
  function die(v) { v.wasDead = true; v.force = null; v.anim.die(false); for (const s of v.swings) s.at = 0; }
  bus.on('s:emote', (m) => {
    const e = state.ents.get(m.id); if (e) e.sitting = m.name === 'sit';
    const v = views.get(m.id); if (v && !v.ent.dead) v.anim.play(m.name, { hold: m.name === 'sit', full: m.name === 'sit', prio: 1, fade: 0.15 });
  });
  bus.on('s:levelup', (m) => { const v = views.get(m.id); if (v && v.humanoid && !v.anim.busy && v.gait === 'idle') v.anim.play('cheer', { fade: 0.15 }); marksDirty = true; });
  bus.on('s:self', (m) => {
    const p = m.patch || {}; if (p.quests || p.level || p.inv) marksDirty = true;
    if (p.dead === false) { const me = state.me(); if (me) me.dead = false; }
  });
  bus.on('s:quest', () => { marksDirty = true; }); bus.on('s:welcome', () => { marksDirty = true; });
  bus.on('npc:interact', ({ id }) => { const v = views.get(id), me = state.me(); if (!v || !me) return; v.faceYaw = yawTo(v.ent.x, v.ent.z, me.x, me.z); v.faceUntil = now + 9000; v.talkUntil = now + 4500; });

  // ---------------------------------------------------------------- contorno
  function detachOutline(o) { if (o.mesh) { o.mesh.removeFromParent(); o.mesh = null; } o.view = null; }
  function setOutline(o, v, hex, width) {
    if (o.view !== v) {
      detachOutline(o);
      if (v && v.model.mesh?.geometry?.attributes.smoothN) {
        const src = v.model.mesh; o.view = v;
        if (src.isSkinnedMesh) { o.mesh = new THREE.SkinnedMesh(src.geometry, o.mat); o.mesh.bindMode = src.bindMode; o.mesh.bind(src.skeleton, src.bindMatrix); } else { o.mesh = new THREE.Mesh(src.geometry, o.mat); o.mesh.scale.copy(src.scale); }
        o.mesh.frustumCulled = false; o.mesh.name = 'outline'; src.parent.add(o.mesh);
      }
    }
    if (!v) return;
    o.mat.userData.back.value = Math.max(0.5, v.radius * 1.1);
    o.color.setHex(hex); o.mat.userData.width.value = clamp(v.camDist * width, 0.012, 0.09) / (v.placeholder ? v.height / 1.24 : 1);
  }
  const relColor = (v) => (v.kind === 'mob' ? 0xd8141c : v.kind === 'npc' ? 0xf0bc4a : 0xd9a544);

  // ---------------------------------------------------------------- rótulos
  function label(v) {
    const e = v.ent, title = v.kind === 'npc' ? v.def?.title || '' : '';
    const key = `${e.name}|${v.kind === 'npc' ? '' : e.level}|${title}`;
    if (v.label && v.label.key === key) return v.label;
    const tag = v.def?.boss ? 'boss' : v.def?.elite ? 'elite' : '';
    return (v.label = { key, name: e.name, level: v.kind === 'npc' ? 0 : e.level, title, tag, color: v.kind === 'npc' ? '#f2c763' : v.kind === 'mob' ? (tag === 'boss' ? '#ff8d72' : tag ? '#f0897c' : '#e9a899') : v.id === state.selfId ? '#f7e3b0' : '#eee4cf' });
  }
  const byFar = (a, b) => b.camDist - a.camDist;
  const order = [];

  // ---------------------------------------------------------------- quadro
  function update(dt) {
    now = performance.now();
    const me = state.me(), R = RANGE[state.quality] || RANGE.medium;
    const cx = me ? me.x : cam.pivot.x, cz = me ? me.z : cam.pivot.z, tSim = offset === null ? 0 : now - offset - DELAY;
    if (now > retryAt) { retryAt = now + 1500; const gear = gearReady(); for (const v of list) if (v.placeholder ? modelReady(v.humanoid ? 'hero' : 'mob_' + (v.def?.model || v.ent.def)) : gear && v.model.incomplete) build(v); }
    if (marksDirty && now > marksAt && state.self) { marksDirty = false; marksAt = now + 200; for (const v of list) if (v.kind === 'npc') { let s = null; try { s = npcQuestStatus(state.self, v.ent.def); } catch { /* self incompleto */ } v.mark = s ? MARK[s] : -1; } }
    pipe.hurt = damp(pipe.hurt, state.self && !state.self.dead && state.self.hp < state.self.maxHp * 0.25 ? 0.32 + Math.sin(now * 0.005) * 0.1 : 0, 4, dt);
    _pm.multiplyMatrices(pipe.camera.projectionMatrix, pipe.camera.matrixWorldInverse); _fr.setFromProjectionMatrix(_pm);

    drawn = animated = 0; order.length = 0; shadows.begin();
    for (let i = list.length - 1; i >= 0; i--) {
      const v = list[i], e = v.ent, self = v.id === state.selfId;
      if (v.leaving) { v.leaving += dt; if (v.leaving > (v.wasDead ? 1.4 : 0.3)) { destroy(v); continue; } } else {
        if (e.dead && e.hp > 0) e.dead = false; // renasceu no lugar
        if (e.dead !== v.wasDead) { if (e.dead) die(v); else { v.wasDead = false; v.anim.revive(); v.pop = 0.4; } }
        if (!runForce(v) && !self) sample(v, tSim);
      }
      if (v.faceYaw !== null && now > v.faceUntil) v.faceYaw = null;

      const ddx = e.x - cx, ddz = e.z - cz; v.dist = Math.hypot(ddx, ddz);
      const far = R.draw + (v.def?.boss ? 60 : v.def?.elite ? 25 : 0);
      const vis = v.dist < (v.attached ? far + 3 : far);
      if (vis !== v.attached) { v.attached = vis; if (vis) scene.add(v.obj); else { scene.remove(v.obj); plates.release(v); v.plateA = 0; } }

      // velocidade real percorrida (serve para jogador, bots e monstros)
      const mx = e.x - v.lx, mz = e.z - v.lz; v.lx = e.x; v.lz = e.z;
      const inst = dt > 0 ? Math.min(20, Math.hypot(mx, mz) / dt) : 0;
      v.speed = damp(v.speed, v.force ? 0 : inst, self ? 24 : 12, dt);
      if (!vis) continue;

      // ---- posição e orientação
      if (v.gx !== e.x || v.gz !== e.z) {
        v.gx = e.x; v.gz = e.z; v.gy = heightAt(e.x, e.z);
        if (v.dist < 40) { const r = Math.max(0.5, v.radius); v.sx = (heightAt(e.x + r, e.z) - heightAt(e.x - r, e.z)) / (2 * r); v.sz = (heightAt(e.x, e.z + r) - heightAt(e.x, e.z - r)) / (2 * r); }
      }
      if (Number.isNaN(v.y) || Math.abs(v.y - v.gy) > 3 || !v.yinit) { v.y = v.gy; v.yinit = true; } else v.y = damp(v.y, v.gy, 20, dt);
      let rot = e.rot;
      if (!self) { // vira suave; durante golpes encara o alvo
        const want = v.faceYaw !== null ? v.faceYaw : e.rot; v.rrot = v.rrot === undefined ? want : lerpAngle(v.rrot, want, 1 - Math.exp(-(v.kind === 'npc' ? 6 : 14) * dt)); rot = v.rrot;
      }
      const ang = dt > 0 ? angDiff(v.lrot, rot) / dt : 0; v.lrot = rot;
      if (v.leaving) { if (v.wasDead) v.sink = (v.leaving / 1.4) ** 2 * (0.6 + v.height * 0.35); else v.pop = Math.max(0.01, 1 - v.leaving / 0.3); } else if (v.pop < 1) v.pop = Math.min(1, v.pop + dt * 3.2);
      v.obj.position.set(e.x, v.y - v.sink, e.z); v.obj.rotation.y = rot;

      _sph.center.set(e.x, v.y + v.height * 0.5, e.z); _sph.radius = v.height * (v.def?.boss ? 1.3 : 0.8) + 0.8; v.inView = _fr.intersectsSphere(_sph); v.obj.visible = v.inView && !v.force?.hide; // passo sombrio: some no caminho
      v.camDist = pipe.camera.position.distanceTo(_sph.center);

      // ---- molas: recuo do golpe, inclinação nas curvas, "soco" de escala
      v.vx += -v.kx * 190 * dt - v.vx * Math.min(1, 17 * dt); v.vz += -v.kz * 190 * dt - v.vz * Math.min(1, 17 * dt); v.kx += v.vx * dt; v.kz += v.vz * dt;
      v.punch = Math.max(0, v.punch - dt * 6.5);
      const run = clamp(v.speed / 6, 0, 1), leanT = v.humanoid && !v.placeholder ? clamp(-ang * 0.035, -0.2, 0.2) * run : 0; v.lean = damp(v.lean, leanT, 9, dt);
      const c = Math.cos(rot), s = Math.sin(rot); v.tilt.position.set(v.kx * c - v.kz * s, 0, v.kx * s + v.kz * c); v.tilt.rotation.set(run * 0.03, 0, v.lean);
      const po = v.pop < 1 ? 1 + 2.7 * (v.pop - 1) ** 3 + 1.7 * (v.pop - 1) ** 2 : 1, pu = Math.sin(v.punch * Math.PI) * 0.07; v.tilt.scale.set((1 + pu) * po * v.scale, (1 - pu) * po * v.scale, (1 + pu) * po * v.scale);

      // ---- animação
      if (!e.dead && !v.leaving) gait(v, self);
      const held = self ? now < freezeSelf : now < v.freeze;
      let step = v.dist < R.anim || self ? 1 : v.dist < R.anim * 1.7 ? 2 : 4; if (!v.inView) step = 6;
      v.acc += held ? dt * 0.04 : dt;
      if (++v.skip >= step) { v.skip = 0; const p0 = v.anim.phase; if (v.inView || v.anim.shot || step < 6) { v.anim.update(Math.min(v.acc, 0.25)); animated++; } v.acc = 0; footsteps(v, p0); }
      if (v.head && v.inView && v.dist < 16 && !e.dead) lookHead(v, me, self, dt, rot);
      if (v.inView) drawn++;
      for (const sw of v.swings) if (sw.at && now >= sw.at) { sw.at = 0; bus.emit('fx:swing', { id: v.id, skill: sw.skill, i: sw.i }); }

      // ---- estado visual (troca de material compartilhado)
      v.flash = Math.max(0, v.flash - dt);
      const ghost = e.buffs?.stealth > now; v.ghost = ghost;
      const lk = ghost ? LOOKS.stealth : v.flash > 0 ? (self ? LOOKS.hurt : LOOKS.hit) : e.buffs?.enrage ? LOOKS.enrage : v.id === hoverId ? LOOKS.hover : LOOKS.base;
      if (lk !== v.mat && v.model.mesh) { v.mat = lk; v.model.mesh.material = v.placeholder ? lk[0] : lk; }

      if (v.inView) {
        const fade = 1 - clamp((v.dist - R.draw * 0.55) / (R.draw * 0.35), 0, 1);
        if (fade > 0) shadows.add(e.x + v.kx, v.gy, e.z + v.kz, Math.max(0.55, v.radius * 1.35) * po, 0.62 * fade * (v.sink > 0 ? Math.max(0, 1 - v.leaving) : 1) * (v.def?.floats ? 0.6 : 1) * (ghost ? 0.3 : 1), v.sx, v.sz);
        order.push(v);
      }
    }
    shadows.end();

    const tv = views.get(state.targetId) || null, hv = hoverId && hoverId !== state.targetId ? views.get(hoverId) : null;
    setOutline(outlines.target, tv && tv.inView && tv.attached && !tv.ent.dead ? tv : null, tv ? relColor(tv) : 0, 0.0032);
    setOutline(outlines.hover, hv && hv.inView && hv.attached && !hv.ent.dead ? hv : null, hv ? relColor(hv) : 0, 0.0022);
    drawPlates(dt, R, me);
  }

  function gait(v, self) {
    const sp = v.speed, moving = self ? sp > 0.35 : (v.ent.flags & FLAG_MOVING) ? sp > 0.15 : sp > 0.7;
    if (v.force) { v.anim.setLoco('idle', 1); v.gait = 'idle'; return; }
    if (!moving) { v.gait = 'idle'; v.anim.setLoco(v.kind === 'npc' && now < v.talkUntil ? 'talk' : 'idle', 1); if (v.kind === 'npc') greet(v); return; }
    if (v.humanoid) {
      v.gait = sp > (v.gait === 'run' ? 2.4 : 3.0) ? 'run' : 'walk';
      v.anim.setLoco(v.gait, v.gait === 'run' ? clamp(sp / (STRIDE[v.anim.cls] || 3.2), 0.75, 1.5) : clamp(sp / 1.9, 0.6, 1.7));
    } else {
      const top = v.def?.speed || 4; v.gait = v.runs && sp > top * (v.gait === 'run' ? 0.55 : 0.68) ? 'run' : 'walk';
      v.anim.setLoco(v.gait, v.gait === 'run' ? clamp(sp / top, 0.7, 1.3) : clamp(sp / (top * 0.5), 0.6, 2.1));
    }
  }
  function greet(v) { if (v.dist < 6 && now > v.greetAt && now > v.talkUntil) { if (v.greetAt) v.anim.play('wave', { fade: 0.2 }); v.greetAt = now + 45000 + Math.random() * 30000; if (!v.greeted) { v.greeted = true; v.anim.play('wave', { fade: 0.2 }); } } }
  function footsteps(v, p0) {
    if (v.gait === 'idle' || v.dist > 20 || v.ent.dead || v.def?.floats) return;
    const p = v.anim.phase; // dois apoios por ciclo
    if ((p0 < 0.22 && p >= 0.22) || (p0 < 0.72 && p >= 0.72)) bus.emit('fx:step', { id: v.id, x: v.ent.x, z: v.ent.z });
  }
  /** Cabeça acompanha o alvo (jogadores) ou o jogador que se aproxima (NPCs). */
  function lookHead(v, me, self, dt, rot) {
    let want = 0; const b = v.head;
    let t = null; if (v.kind === 'npc') { if (me && v.dist < 9) t = me; } else if (self) t = state.target();
    if (t && t !== v.ent && !v.anim.busy) { const a = angDiff(rot, yawTo(v.ent.x, v.ent.z, t.x, t.z)); if (Math.abs(a) < 1.9) want = clamp(a, -1.0, 1.0) * 0.85; }
    v.headYaw = damp(v.headYaw, want, 7, dt); if (Math.abs(v.headYaw) < 0.01 || v.anim.proc) return;
    // giro em torno do eixo vertical do personagem, expresso no espaço do osso pai
    _q.identity(); for (let p = b.parent; p && p !== v.tilt; p = p.parent) _q.premultiply(p.quaternion);
    if (v.skip === 0) (v.headRest || (v.headRest = new THREE.Quaternion())).copy(b.quaternion); else b.quaternion.copy(v.headRest || b.quaternion);
    _qy.setFromAxisAngle(_up, v.headYaw); _q2.copy(_q).invert().multiply(_qy).multiply(_q); b.quaternion.premultiply(_q2);
  }

  function drawPlates(dt, R, me) {
    const viewH = pipe.size.y; plates.begin(pipe.size); order.sort(byFar);
    const names = state.settings.showNames !== false, W = state.isTouch ? 0.94 : 1, t = now * 0.001;
    const tg = state.target(), fighting = tg && !tg.dead; // com alvo por perto o próprio nome só atrapalha a leitura
    for (let i = 0; i < order.length; i++) {
      const v = order[i], e = v.ent, self = v.id === state.selfId, tgt = v.id === state.targetId, hov = v.id === hoverId, big = v.def?.boss ? 60 : v.def?.elite ? 44 : v.kind === 'npc' ? R.plate * 0.9 : R.plate;
      let on = !e.dead && !v.leaving && v.pop >= 1 && !(self && fighting) && !(tgt && v.def?.boss) && (tgt || hov || (v.dist < big && (names || v.kind === 'npc' || (v.kind === 'mob' && v.wounded > now))));
      if (on && now > v.occlAt) { v.occlAt = now + 200 + Math.random() * 80; v.headPos(_a); const p = pipe.camera.position; v.occl = !tgt && !self && cam.blockers(p.x, p.y, p.z, _a.x - p.x, _a.y - p.y, _a.z - p.z, -0.2) < 0.97 ? 1 : 0; }
      v.plateOn = on;
      const aT = on && !v.occl ? (tgt || hov ? 1 : clamp((big - v.dist) / 5, 0, 1) * (self ? 0.85 : 0.92)) * (v.crowd && !tgt && !hov ? 0.22 : 1) : 0; v.plateA = damp(v.plateA, aT, 12, dt);
      const hp = clamp(e.hp / Math.max(1, e.maxHp), 0, 1); if (hp > v.lag) v.lag = hp; else if (hp < v.lag) { if (!v.lagHold) v.lagHold = now + 260; if (now > v.lagHold) { v.lag = Math.max(hp, v.lag - dt * 0.9); if (v.lag <= hp) v.lagHold = 0; } }
      if (v.plateA < 0.02) { if (v.mark < 0 || v.dist > 70 || v.kind !== 'npc') continue; }
      v.headPos(_a);
      // tamanho quase constante, encolhendo de leve com a distância
      const k = clamp(1.12 - v.camDist * 0.0125, 0.66, 1) * W, w = (tgt ? 214 : 190) * k * (v.def?.boss ? 1.3 : v.def?.elite ? 1.12 : 1);
      const pxm = 2 * v.camDist * Math.tan(pipe.camera.fov * Math.PI / 360) / viewH; // metros por pixel nesta profundidade
      if (v.plateA >= 0.02 && plates.ensure(v, label(v)) >= 0) {
        const bar = v.kind !== 'npc' && !self && (hp < 0.999 || tgt || (hov && v.kind === 'mob'));
        const col = v.kind === 'mob' ? (v.def?.boss ? BAR.boss : v.def?.elite ? BAR.elite : BAR.enemy) : BAR.ally;
        v.px = _p.copy(_a).project(pipe.camera).x * pipe.size.x / 2; v.py = _p.y * viewH / 2; v.pw = w; v.shown = true;
        const drop = bar ? 0 : (v.def?.title ? 0.2 : 0.32) * w / 4 * pxm; // sem barra, o texto desce para perto da cabeça
        plates.plate(v, _a.x, _a.y - drop, _a.z, w, v.plateA, bar ? hp : -1, v.lag, col, tgt ? 1 : 0);
      }
      if (v.kind === 'npc' && v.mark >= 0 && !v.occl) {
        const mk = clamp(1.2 - v.camDist * 0.014, 0.6, 1) * 46 * W * (1 + (v.mark < 2 ? Math.sin(t * 3.2) * 0.05 : 0)), a = clamp((70 - v.dist) / 12, 0, 1);
        plates.marker(v.mark, _a.x, _a.y + (v.plateA >= 0.02 ? w / 4 * pxm * (v.def?.title ? 0.82 : 0.6) : 0) + 0.05 + Math.sin(t * 2.4) * 0.05, _a.z, mk, a);
      }
    }
    // multidão: a placa mais próxima manda; as que ficariam por baixo dela esmaecem
    for (let i = order.length - 1; i >= 0; i--) {
      const v = order[i]; v.crowd = false; if (!v.shown) continue;
      for (let j = order.length - 1; j > i; j--) { const o = order[j]; if (o.shown && !o.crowd && Math.abs(o.px - v.px) < (o.pw + v.pw) * 0.27 && Math.abs(o.py - v.py) < 15) { if (v.kind === 'npc' && o.kind === 'player') { o.crowd = true; continue; } v.crowd = true; break; } }
    }
    for (const v of order) v.shown = false;
    plates.end();
  }

  // ---------------------------------------------------------------- seleção por raio (cilindro/cápsula por entidade)
  const _o = new THREE.Vector3(), _d = new THREE.Vector3();
  function pick(px, py, touch) {
    const r = pipe.renderer.domElement.getBoundingClientRect(), c = pipe.camera;
    _d.set((px - r.left) / r.width * 2 - 1, -((py - r.top) / r.height) * 2 + 1, 0.5).unproject(c); _o.copy(c.position); _d.sub(_o).normalize();
    let best = null, bs = Infinity;
    for (const v of list) {
      if (!v.attached || !v.inView || v.leaving || v.ent.dead || v.id === state.selfId) continue;
      // distância do raio ao eixo vertical da entidade
      const p = v.obj.position, wx = _o.x - p.x, wy = _o.y - p.y, wz = _o.z - p.z, b = _d.y, d = _d.x * wx + _d.y * wy + _d.z * wz, den = 1 - b * b;
      let sc = den > 1e-5 ? (b * wy - d) / den : -d, h = wy + sc * b; h = clamp(h, 0.1, v.height); sc = -(d - _d.y * h); if (sc < 0) continue;
      const qx = wx + _d.x * sc, qy = wy + _d.y * sc - h, qz = wz + _d.z * sc, dd = Math.sqrt(qx * qx + qy * qy + qz * qz);
      const rad = Math.max(0.42, v.radius) * 1.12 + sc * (touch ? 0.03 : 0.009); if (dd > rad) continue;
      const score = sc + dd * 1.5 + (v.kind === 'player' ? 4 : 0); if (score < bs) { bs = score; best = v; }
    }
    return best;
  }

  const api = {
    get: (id) => views.get(id) || null,
    forEach(fn) { for (const v of views.values()) fn(v); },
    get count() { return views.size; },
    views, pick, update, heightAt,
    setHover(id) { hoverId = id; }, get hover() { return hoverId; },
    get loading() { return loading; },
    inForce(id) { return !!views.get(id)?.force; },
    stats: () => ({ entities: views.size, listed: list.length, drawn, animated }),
  };
  return api;
}
