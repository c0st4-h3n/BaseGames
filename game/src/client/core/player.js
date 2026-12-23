// Jogador local: movimento com resposta imediata, piloto automático (aproximar/interagir), ações e envio de posição.
import { C, POS_HZ, INTERACT_RANGE } from '../../shared/protocol.js';
import { SKILLS, CLASSES } from '../../shared/data/classes.js';
import { ZONES } from '../../shared/data/zones.js';
import { clamp, angDiff, lerpAngle, yawTo } from '../../shared/util.js';

const BODY = 0.42;                       // raio do jogador
const ACCEL = 17, BRAKE = 24, TURN = 17; // constantes exponenciais (1/s): ~60 ms até quase a velocidade cheia
const AVOID = [0, 0.45, -0.45, 0.95, -0.95, 1.5, -1.5];
const PROBE = 1.1;
const ROOT = { execute: [0.7, 0.3], cast_big: [0.45, 0.45], nova: [0.65, 0.2], channel: [1.9, 0.12], flurry: [0.8, 0.3] }; // clipe: [até quando (s), fração da velocidade]

export function createPlayer(ctx, cam, entities) {
  const { state, bus } = ctx, inp = { x: 0, y: 0, m: 0 }, step = { x: 0, z: 0 };
  let vx = 0, vz = 0, faceRot = null, faceUntil = 0, moving = false, heading = 0;
  let task = null, queued = null, sentAt = 0, sx = 1e9, sz = 0, srot = 0, smoving = false, portalSent = '', portalAt = 0, lastTarget = 0, cycle = [], cycleAt = 0, airAt = 0, side = 0, sideUntil = 0, idleT = 0;
  const send = (m) => ctx.net?.send(m);
  const zone = () => ZONES[state.zone];
  const stunned = (me) => { const t = me.buffs?.stun; return !!t && t > performance.now(); };

  function collide(x, z) {
    const w = ctx.world;
    if (w?.collide) { const r = w.collide(x, z, BODY); step.x = r.x; step.z = r.z; } else {
      const b = zone()?.bounds; step.x = x; step.z = z;
      if (b?.type === 'rect') { step.x = clamp(x, -b.hx, b.hx); step.z = clamp(z, -b.hz, b.hz); } else if (b?.type === 'circle') { const l = Math.hypot(x, z); if (l > b.r) { step.x = x / l * b.r; step.z = z / l * b.r; } }
    }
    return step;
  }
  /** Corpos grandes e NPCs são sólidos (macios): impede entrar no meio do chefe. */
  function bodies(me) {
    for (const v of entities.views.values()) {
      if (v.kind === 'player' || v.ent.dead || v.dist > 6) continue;
      const r = v.radius * (v.kind === 'npc' ? 1 : 0.8) + 0.28, dx = step.x - v.ent.x, dz = step.z - v.ent.z, d2 = dx * dx + dz * dz;
      if (d2 >= r * r || d2 < 1e-6) continue;
      const d = Math.sqrt(d2), k = (r - d) * 0.5 / d; step.x += dx * k; step.z += dz * k;
    }
  }

  // ---------------------------------------------------------------- alcance
  const edge = (me, t) => Math.hypot(t.x - me.x, t.z - me.z) - (entities.get(t.id)?.radius ?? 0.45);
  const hostile = (t) => !!t && t.kind === 'mob' && !t.dead;
  const face = (me, t, ms = 350) => { faceRot = yawTo(me.x, me.z, t.x, t.z); faceUntil = performance.now() + ms; };
  const basic = () => SKILLS[slotOf(0)] || SKILLS.basic;
  /** Distância em que o piloto automático para: corpo a corpo cola; à distância fica com folga e o mago não corre até o inimigo. */
  const stopAt = (sk) => (sk.range > 6 ? sk.range - 0.8 : sk.range - 0.35);
  const AIR = { m_basic: ['cast_bolt'], a_basic: ['stab1', 'stab2'] };
  const slotOf = (skill) => (CLASSES[state.self?.cls] || CLASSES.knight).skills[skill];

  function setTarget(id) {
    id = id || 0; if (id && !state.ents.has(id)) id = 0;
    if (state.targetId === id) return;
    state.targetId = id; send({ t: C.TARGET, id }); if (task && task.kind !== 'portal' && task.id !== id) task = null;
    syncTarget();
  }
  function syncTarget() { if (state.targetId !== lastTarget) { lastTarget = state.targetId; bus.emit('target:changed', { id: lastTarget }); } }

  function nearestEnemy(max) {
    const me = state.me(); if (!me) return null; let best = null, bs = max;
    for (const v of entities.views.values()) { if (!hostile(v.ent)) continue; const s = Math.hypot(v.ent.x - me.x, v.ent.z - me.z) + Math.abs(angDiff(cam.yaw, yawTo(me.x, me.z, v.ent.x, v.ent.z))) * 1.6; if (s < bs) { bs = s; best = v.ent; } }
    return best;
  }
  function targetNearest() {
    const me = state.me(); if (!me) return; const now = performance.now(), c = [];
    if (now - cycleAt > 4000) cycle = [];
    cycleAt = now;
    for (const v of entities.views.values()) if (hostile(v.ent)) { const d = Math.hypot(v.ent.x - me.x, v.ent.z - me.z); if (d < 32) c.push({ id: v.id, s: d + Math.abs(angDiff(cam.yaw, yawTo(me.x, me.z, v.ent.x, v.ent.z))) * 2.5 }); }
    if (!c.length) return; c.sort((a, b) => a.s - b.s);
    let pick = c.find((q) => q.id !== state.targetId && !cycle.includes(q.id));
    if (!pick) { cycle = []; pick = c.find((q) => q.id !== state.targetId) || c[0]; }
    cycle.push(pick.id); setTarget(pick.id);
  }

  // ---------------------------------------------------------------- ações
  function attack() {
    const me = state.me(); if (!me || me.dead) return;
    let t = state.target(); if (!hostile(t)) t = nearestEnemy(24);
    if (!t) { // sem inimigo por perto: golpe no ar, para o botão nunca parecer morto
      const now = performance.now(); if (now > airAt && !stunned(me)) { airAt = now + 620; const v = entities.get(me.id); if (v) { const b = basic(), c = AIR[b.id] || ['attack1', 'attack2']; v.anim.play(c[v.combo++ % c.length], { prio: 1, fade: 0.06 }); setTimeout(() => bus.emit('fx:swing', { id: me.id, skill: b.id, i: 0 }), Math.max(0, b.windup - 60)); } }
      return;
    }
    setTarget(t.id); face(me, t); sendPos(me, true); send({ t: C.ATTACK, id: t.id });
    task = { kind: 'attack', id: t.id, stop: stopAt(basic()) };
  }
  function stopAttack() { if (task?.kind === 'attack' || task?.kind === 'skill') task = null; queued = null; send({ t: C.STOP }); }

  function useSkill(slot) {
    if (slot === 0) return attack();
    const me = state.me(), sk = SKILLS[slotOf(slot)]; if (!me || !sk) return;
    const now = performance.now(), cd = Math.max((state.cds[slot]?.end || 0), (state.cds[0]?.end || 0)) - now;
    if (cd > 30 && cd < 420) { queued = { slot, at: now + cd + 15 }; return; } // apertou um pouco antes: sai assim que puder
    queued = null;
    if (sk.type === 'blink') { // para onde está andando; parado, para onde olha
      let yaw = me.rot; if (inp.m > 0) yaw = cam.yaw + Math.atan2(-inp.x, inp.y); else if (moving) yaw = heading;
      me.rot = Math.atan2(Math.sin(yaw), Math.cos(yaw)); faceRot = me.rot; faceUntil = now + 400; task = null; return fire(me, slot, sk);
    }
    if (sk.type !== 'buff' && sk.type !== 'aoe_self') {
      let t = state.target(); if (!hostile(t)) { t = nearestEnemy(Math.max(14, sk.range + 4)); if (t) setTarget(t.id); }
      const ready = cd <= 30 && !me.dead && (state.self?.level || 1) >= ((CLASSES[state.self?.cls] || CLASSES.knight).unlock[slot] || 1) && (state.self?.mp ?? 0) >= sk.mp;
      if (t && ready && edge(me, t) > sk.range - 0.1) { task = { kind: 'skill', id: t.id, slot, stop: sk.type === 'cone' ? sk.range * 0.75 : stopAt(sk) }; return; }
      if (t) face(me, t, 500);
    }
    fire(me, slot, sk);
  }
  function fire(me, slot, sk = SKILLS[slotOf(slot)]) {
    const t = state.target(), now = performance.now(), aim = sk.type !== 'blink' && faceRot !== null && now < faceUntil ? faceRot : me.rot;
    // a simulação usa a última orientação recebida: manda a posição já virada para onde o golpe sai
    sendPos(me, true, aim); send({ t: C.SKILL, slot, rot: +aim.toFixed(3) });
    if (sk.type === 'blink' || sk.buff?.stealth) { task = null; return; } // fuga: nada de voltar correndo para o alvo
    if (hostile(t) && sk.type !== 'buff') task = { kind: 'attack', id: t.id, stop: stopAt(basic()), soft: true };
  }

  function talk(me, t) { face(me, t, 700); cam.sideView(yawTo(me.x, me.z, t.x, t.z)); setTarget(t.id); sendPos(me, true); bus.emit('npc:interact', { id: t.id, npc: t.def }); }
  function goTalk(t) { const me = state.me(); if (!me || me.dead) return; setTarget(t.id); if (Math.hypot(t.x - me.x, t.z - me.z) <= INTERACT_RANGE - 0.4) { task = null; talk(me, t); } else task = { kind: 'npc', id: t.id, stop: 2.15 }; }
  function interact() {
    const me = state.me(); if (!me || me.dead) return; let best = null, bd = INTERACT_RANGE;
    for (const v of entities.views.values()) if (v.kind === 'npc') { const d = Math.hypot(v.ent.x - me.x, v.ent.z - me.z); if (d < bd) { bd = d; best = v.ent; } }
    if (best) { task = null; return talk(me, best); }
    for (const p of zone()?.portals || []) if (Math.hypot(p.x - me.x, p.z - me.z) < p.r + 9) { task = { kind: 'portal', x: p.x, z: p.z, stop: 0.6 }; return; }
    const t = state.target(); if (t?.kind === 'npc') goTalk(t);
  }
  function click(x, y, touch) {
    const v = entities.pick(x, y, touch); if (!v) return;
    if (v.kind === 'npc') return goTalk(v.ent);
    if (v.id === state.targetId && v.kind === 'mob') return attack();
    setTarget(v.id);
  }

  // ---------------------------------------------------------------- piloto automático
  const dir = { x: 0, z: 0 };
  function autopilot(me, now) {
    const t = task; dir.x = dir.z = 0; if (!t) return false;
    let tx = t.x, tz = t.z, reach;
    if (t.kind !== 'portal') {
      const e = state.ents.get(t.id); if (!e || (t.kind !== 'npc' && e.dead)) { task = null; return false; }
      tx = e.x; tz = e.z; reach = edge(me, e);
      if (t.kind === 'attack') {
        if (reach > 40) { task = null; return false; }
        if (reach <= t.stop + (t.near ? 0.5 : 0)) { t.near = true; return false; } t.near = false; // histerese: não fica "sambando" no limite
      } else if (reach <= t.stop) {
        task = null; face(me, e, 500);
        if (t.kind === 'npc') talk(me, e); else fire(me, t.slot);
        return false;
      }
    } else { reach = Math.hypot(tx - me.x, tz - me.z); if (reach <= t.stop) { task = null; return false; } }
    // direção livre mais próxima da direta; mantém o lado escolhido para não oscilar diante do obstáculo
    const want = yawTo(me.x, me.z, tx, tz), ahead = Math.min(PROBE, Math.max(0.3, reach));
    let yaw = want;
    if (ctx.world?.collide) {
      for (let i = 0; i < AVOID.length; i++) {
        let a = AVOID[i]; if (side && now < sideUntil && a * side < 0) continue;
        const nx = me.x + Math.sin(want + a) * ahead, nz = me.z + Math.cos(want + a) * ahead, r = ctx.world.collide(nx, nz, BODY + 0.05);
        if (Math.hypot(r.x - nx, r.z - nz) < 0.06) { yaw = want + a; if (a) { side = Math.sign(a); sideUntil = now + 900; } break; }
      }
      if (now > sideUntil) side = 0;
    }
    dir.x = Math.sin(yaw); dir.z = Math.cos(yaw); return true;
  }

  // ---------------------------------------------------------------- rede
  function sendPos(me, force, rot = me.rot) {
    const now = performance.now(); if (entities.inForce(me.id)) return;
    const changed = Math.abs(me.x - sx) > 0.01 || Math.abs(me.z - sz) > 0.01 || Math.abs(angDiff(srot, rot)) > 0.04 || moving !== smoving;
    if (!changed) return; const stopping = smoving && !moving;
    if (!force && !stopping && now - sentAt < 1000 / POS_HZ - 4) return;
    sentAt = now; sx = me.x; sz = me.z; srot = rot; smoving = moving;
    send({ t: C.POS, x: +me.x.toFixed(3), z: +me.z.toFixed(3), rot: +rot.toFixed(3), moving });
  }
  function portals(me, now) {
    let inside = ''; for (const p of zone()?.portals || []) if (Math.hypot(p.x - me.x, p.z - me.z) < p.r * 0.8) inside = p.id;
    if (!inside) { portalSent = ''; return; }
    if (inside !== portalSent || now - portalAt > 2500) { portalSent = inside; portalAt = now; sendPos(me, true); send({ t: C.TRAVEL, portal: inside }); }
  }

  bus.on('zone:loading', () => { task = null; queued = null; vx = vz = 0; moving = smoving = false; sx = 1e9; portalSent = ''; syncTarget(); });
  bus.on('s:leave', syncTarget);
  bus.on('s:die', (m) => {
    if (task?.id === m.id) task = null;
    if (m.id === state.selfId) { task = queued = null; return; }
    if (m.id === state.targetId) setTimeout(() => { if (state.targetId === m.id) setTarget(0); }, 1100);
  });
  bus.on('s:hit', (m) => { if (m.dst === state.selfId && m.src && !hostile(state.target()) && state.target()?.kind !== 'npc' && hostile(state.ents.get(m.src)) && performance.now() - cycleAt > 1500) setTarget(m.src); });
  bus.on('s:err', (m) => { if (m.code === 'range' && task?.kind === 'attack') task.stop = Math.max(0.6, task.stop * 0.8); });
  bus.on('s:cast', (m) => { if (m.src === state.selfId && m.dst) { const me = state.me(), t = state.ents.get(m.dst); if (me && t && !moving) face(me, t, (m.ms || 300) + 200); } });

  return {
    actions: { setTarget, targetNearest, attack, stopAttack, useSkill, interact, emote(name) { const me = state.me(); if (me && !me.dead) { task = null; send({ t: C.EMOTE, name }); } } },
    click,
    stop() { vx = vz = 0; sx = 1e9; },
    get heading() { return heading; }, get moving() { return moving; }, get task() { return task; },
    update(dt, input) {
      const me = state.me(); if (!me || entities.loading) return;
      const now = performance.now(), dead = me.dead || state.self?.dead, forced = entities.inForce(me.id), can = !dead && !forced && !stunned(me);
      input.read(inp);
      if (queued && now >= queued.at) { const s = queued.slot; queued = null; useSkill(s); }
      let wx = 0, wz = 0, k = 0;
      if (can) {
        if (inp.m > 0) { // manual sempre vence o automático
          if (task) task = null;
          const s = Math.sin(cam.yaw), c = Math.cos(cam.yaw); wx = s * inp.y - c * inp.x; wz = c * inp.y + s * inp.x; k = inp.m > 0.82 ? 1 : 0.3 + inp.m * 0.75;
        } else if (autopilot(me, now)) { wx = dir.x; wz = dir.z; k = 1; }
      } else if (dead) task = null;
      const an = entities.get(me.id)?.anim; const root = an?.shot && ROOT[an.shot.name]; if (root && an.shot.t < root[0]) k *= root[1]; // golpes pesados e conjurações fincam os pés
      const sp = (state.self?.speed || 6.2) * k, r = 1 - Math.exp(-(k > 0 ? ACCEL : BRAKE) * dt);
      vx += (wx * sp - vx) * r; vz += (wz * sp - vz) * r;
      let v = Math.hypot(vx, vz); if (k === 0 && v < 0.12) vx = vz = v = 0;
      if (forced) vx = vz = v = 0;
      if (v > 0) {
        const n = Math.ceil(v * dt / 0.25); let x = me.x, z = me.z;
        for (let i = 0; i < n; i++) { collide(x + vx * dt / n, z + vz * dt / n); bodies(me); x = step.x; z = step.z; }
        me.x = x; me.z = z; heading = Math.atan2(vx, vz);
      }
      moving = v > 0.4;
      // orientação: movimento > golpe recente > alvo do ataque automático parado
      const tgt = state.target();
      if (k > 0) me.rot = lerpAngle(me.rot, Math.atan2(wx, wz), 1 - Math.exp(-TURN * dt));
      else if (can && faceRot !== null && now < faceUntil) me.rot = lerpAngle(me.rot, faceRot, 1 - Math.exp(-20 * dt));
      else if (can && state.self?.auto && hostile(tgt) && edge(me, tgt) < basic().range + 3) me.rot = lerpAngle(me.rot, yawTo(me.x, me.z, tgt.x, tgt.z), 1 - Math.exp(-12 * dt));
      me.rot = Math.atan2(Math.sin(me.rot), Math.cos(me.rot));
      if (!dead && !forced) { sendPos(me, false); portals(me, now); }
      syncTarget();
    },
  };
}
