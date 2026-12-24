// Tomadas do trailer. setup/frame rodam NA PÁGINA (T = director.js, G = __game). y das câmeras em metros absolutos.
const GEAR = {
  knight: { weapon: 'greatsword_ember', helm: 'helm_knight', chest: 'chest_knight' },
  mage: { weapon: 'staff_eye', helm: 'crown_halo', chest: 'robe_gold' },
  assassin: { weapon: 'dagger_gold', helm: 'mask_gold', chest: 'garb_shadow' },
};
export const saveFor = (cls, o = {}) => ({ v: 1, name: o.name || { knight: 'Aldric', mage: 'Isaura', assassin: 'Corven' }[cls], cls, look: { skin: 4, hair: 0, hairStyle: 2, primary: 0, secondary: 5, gear: {} }, level: 10, xp: 0, gold: 1840, inv: [{ item: 'potion_hp_m', qty: 9 }, { item: 'potion_mp_s', qty: 6 }], equip: GEAR[cls], quests: { q_morvak: { state: 'active', prog: [0] } }, ...o.extra });

const BT = 60 / 62 * 3, BB = 240 / 104; // compassos: "O Olho que Sonha" (3/4, 62 bpm) e "Missa do Sol Negro" (4/4, 104 bpm)

export const SHOTS = {
  // 1. tela de título real, sem os botões: o eclipse nasce do preto e o Olho se abre
  titulo: { kind: 'title', dur: 8.8, css: '.st-title,.st-stage{display:none!important}',
    setup: (T) => { __TITLE.open(0, true); __TITLE.pow(0, true); __TITLE.look(0, -0.1); window.__TZ = 1.0; },
    frame: (t, T) => { window.__TZ = 1.0 + 0.55 * T.soft(t / 9); T.once('p', 0.3, () => __TITLE.pow(1)); T.once('o', 4.35, () => __TITLE.open(1)); T.once('l', 5.9, () => __TITLE.look(-0.9, -0.2)); T.once('m', 6.9, () => __TITLE.look(0.0, -0.75)); T.once('b', 8.1, () => __TITLE.blink()); } },
  // 2. o mundo
  chama: { dur: BT + 0.1, bots: 14, at: [0, -40, 0], pre: 4,
    setup: (T) => { T.cam = T.move({ p: [6.5, 1.0, -13], l: [0, 3.4, 0], f: 44 }, { p: [2.6, 1.7, -10], l: [0, 4.6, 0], f: 42 }, 3, 'lin'); } },
  catedral: { dur: BT + 0.1, bots: 24, at: [0, -40, 0], pre: 6,
    setup: (T) => { T.cam = T.move({ p: [-5.5, 11.5, -22.5], l: [0, 9.5, 10], f: 56 }, { p: [-2.5, 16, -23.5], l: [0, 12, 10], f: 56 }, 3, 'lin'); } },
  costelas: { dur: BT + 0.1, zone: 'bosque', at: [0, -156, 0], pre: 3,
    setup: (T) => { const y = T.ground(-3.5, -126); T.cam = T.move({ p: [-2.6, y + 0.9, -131], l: [-7, y + 4.2, -100], f: 46 }, { p: [-3.6, y + 1.5, -122], l: [-7, y + 5.5, -96], f: 46 }, 3, 'lin'); } },
  rosto: { dur: BT * 1.07 + 0.1, zone: 'bosque', at: [0, -156, 0], pre: 3,
    setup: (T) => { const y = T.ground(-46, -116); T.cam = T.move({ p: [-43.1, y + 1.75, -110.3], l: [-56, y + 4.0, -119], f: 46 }, { p: [-44.0, y + 1.9, -111], l: [-56.4, y + 4.3, -119], f: 43 }, 1.7, 'lin'); } },
  olho: { dur: BT + 0.1, zone: 'bosque', at: [0, -100, 0], pre: 20,
    setup: (T) => { const y = T.ground(0, -100); T.cam = T.move({ p: [0, y + 17, -100], l: [44, y + 24, -76], f: 40 }, { p: [0.5, y + 19, -99.7], l: [44, y + 29.5, -76.6], f: 34 }, 3.2, 'lin'); } },
  // 3. as três classes lado a lado, diante da Chama
  fardo: { dur: BB * 1.5 + 0.1, bots: 3, at: [0, -7.6, Math.PI], pre: 2,
    setup: (T) => { const B = T.bots(), m = B.find((b) => b.cls === 'mage'), a = B.find((b) => b.cls === 'assassin'), k = B.find((b) => b.cls === 'knight'); T.post(m, -1.9, -8.2, Math.PI); T.post(a, 1.9, -8.2, Math.PI); T.post(k, 30, -30, 0); T.dress(m); T.dress(a, undefined, { hair: 0, primary: 0, secondary: 5 }); T.look(Math.PI);
      T.cam = T.move({ p: [0, 0.75, -14.2], l: [0, 2.0, -7], f: 42 }, { p: [0, 0.95, -12.6], l: [0, 2.0, -7], f: 42 }, BB * 1.5, 'lin'); } },
  // 4. cada classe em combate real (a simulação decide dano, mortes e reações)
  cavaleiro: { dur: BB * 1.5 + 0.1, cls: 'knight', zone: 'bosque', at: [-5, -101, 0], pre: 4, pre2: 0.35,
    setup: (T) => { T.clear(-5, -88, 60); T.immortal(); T.cut = BB * 0.75; },
    stage: (T) => { T.place(-5, -99, 0); const K = T.K = [[-5, -88], [-7.8, -87], [-2.4, -87.2], [-6.4, -84.8], [-3.4, -85]].map(([x, z]) => T.mob('skeleton', x, z, Math.PI, { hp: 900, maxHp: 900 })); K.forEach((m) => { m.stunUntil = 0; }); const y = T.ground(-5, -90);
      const a = T.move({ p: [-2.2, y + 0.9, -103], l: [-5, y + 1.9, -88], f: 48 }, { p: [-3.2, y + 1.0, -96], l: [-5, y + 1.7, -88], f: 46 }, 1.6, 'out'), b = T.move({ p: [-0.9, y + 1.0, -93.0], l: [-5.2, y + 2.0, -88.6], f: 46 }, { p: [-1.6, y + 0.9, -92.4], l: [-5.2, y + 1.8, -88.6], f: 41 }, 1.8, 'lin');
      T.cam = (t) => (t < T.cut ? a(t) : b(t - T.cut)); },
    frame: (t, T) => { const K = T.K; T.once('c', 0.05, () => T.skill(2, K[0])); T.once('g', 0.3, () => K.forEach((m) => T.aggro(m))); T.once('w', 0.5, () => T.skill(3, K[0])); T.once('e', T.cut + 0.08, () => { K[0].hp = 60; T.skill(5, K[0]); }); } },
  mago: { dur: BB * 1.5 + 0.1, cls: 'mage', zone: 'bosque', at: [-1, -80, 0], pre: 4, pre2: 0.35,
    setup: (T) => { T.clear(0, -68, 60); T.immortal(); T.cut = BB * 0.5; },
    stage: (T) => { T.place(-1, -78, 0); T.K = [[0, -65], [-2.5, -64], [2, -63.5], [-1, -61.5], [3, -66], [-4, -66.5], [1, -60.5], [-1.5, -67.5]].map(([x, z], i) => T.mob(i % 3 === 2 ? 'spider' : 'wolf', x, z, Math.PI, { hp: 230, maxHp: 230 })); const y = T.ground(-1, -78);
      const a = T.move({ p: [-4.8, y + 0.8, -80.2], l: [-0.8, y + 1.9, -77.8], f: 44 }, { p: [-4.2, y + 0.7, -80.2], l: [-0.8, y + 2.0, -77.8], f: 40 }, 1.3, 'lin'), b = T.move({ p: [-2.6, y + 1.7, -84], l: [-2.9, y + 3.2, -66], f: 48 }, { p: [-2.4, y + 1.5, -82.6], l: [-2.9, y + 3.2, -66], f: 47 }, 2.3, 'lin');
      T.cam = (t) => (t < T.cut ? a(t) : b(t - T.cut)); },
    frame: (t, T) => { T.once('e', 0.1, () => T.skill(5, T.K[0], 0.08)); T.once('g', 0.7, () => T.K.forEach((m) => T.aggro(m))); T.once('l', 2.7, () => T.skill(1, T.K.find((m) => !m.dead) || T.K[0])); } },
  assassina: { dur: BB * 1.5 + 0.1, cls: 'assassin', zone: 'bosque', at: [112, 62, 0], pre: 4, pre2: 0.35,
    setup: (T) => { T.clear(112, 76, 60); T.immortal(); T.cut = BB * 0.75; },
    stage: (T) => { T.place(110, 70, 0); T.K = [T.mob('treant', 110.6, 79, Math.PI, { hp: 900, maxHp: 2600 })]; T.aggro(T.K[0]); const y = Math.max(T.ground(110, 78), -2.6);
      const a = T.move({ p: [112.0, y + 0.9, 67.6], l: [110.2, y + 2.3, 79], f: 48 }, { p: [111.6, y + 1.0, 70], l: [110.4, y + 2.3, 79], f: 48 }, 1.7, 'lin'), b = T.move({ p: [104.9, y + 1.0, 72.9], l: [110.2, y + 2.0, 76.2], f: 48 }, { p: [105.7, y + 0.9, 73.4], l: [110.2, y + 1.9, 76.2], f: 43 }, 1.8, 'lin');
      T.cam = (t) => (t < T.cut ? a(t) : b(t - T.cut)); },
    frame: (t, T) => { const m = T.K[0]; T.once('f', 0.12, () => T.skill(3, m)); T.once('s', 0.95, () => T.skill(2, m)); T.once('m', T.cut + 0.08, () => T.skill(5, m)); } },
  // 5. jogabilidade com a interface real e a câmera do jogo
  praca: { dur: BB + 0.1, hud: true, bots: 26, at: [0, -24, 0], pre: 8,
    setup: (T) => { let i = 0; for (const b of T.bots()) if (i < 22) { const a = i * 2.4, r = 6 + (i % 5) * 2.6; if (i % 4) { T.post(b, Math.sin(a) * r, Math.cos(a) * r - 4, a + Math.PI); if (i % 3 === 0) T.pl.doEmote(window.__SIM, b, ['wave', 'cheer', 'sit'][i % 3 + (i % 2)]); } i++; } T.place(1.5, -21, 0); },
    stage: (T) => T.place(1.5, -22, 0), pre2: 0.6,
    frame: (t, T, G) => { G.input.setJoystick(0.12, 1); } },
  cacada: { dur: BB + 0.1, hud: true, cls: 'mage', bots: 12, zone: 'bosque', at: [-2, -84, 0], pre: 8, pre2: 1.3,
    setup: (T) => { T.clear(-2, -72, 45); T.place(-2, -84, 0); T.immortal(); },
    stage: (T, G) => { T.place(-2, -84, 0); T.K = [[-1, -74], [2.6, -72], [-4.6, -72.5], [0.5, -69.5], [5, -70], [-7, -70]].map(([x, z], i) => T.mob(i % 2 ? 'spider' : 'wolf', x, z, Math.PI, { hp: 3400, maxHp: 4200 })); T.bots().slice(0, 5).forEach((b, i) => { T.post(b, [-7, 4.5, -5, 6.5, 2][i], [-79, -78, -82, -81, -77][i], 0); T.dress(b); b.cds[5] = 1e15; T.fight(b, T.K[i]); }); T.K.forEach((m, i) => T.aggro(m, T.bots()[i % 5])); G.actions.setTarget(T.K[0].id); },
    frame: (t, T, G) => { T.once('a', 0.0, () => T.skill(1, T.K[0])); T.once('b', 0.95, () => T.skill(3, T.K[0])); } },
  // 6. Morvak
  morvak: { dur: BB + 0.1, zone: 'bosque', at: [0, 128, 0], pre: 3,
    setup: (T) => { T.immortal(); T.place(2, 138, 0); T.M = T.Z().mobs.find((m) => m.def === 'morvak'); T.M.hp = 26000; T.hold(T.M); const y = T.ground(0, 150);
      T.cam = T.move({ p: [-3.6, y + 0.8, 137], l: [0, y + 3.0, 150], f: 44 }, { p: [-2.6, y + 0.9, 139.5], l: [0, y + 5.4, 150], f: 48 }, 2.0, 'soft'); T.shakeK = 1.4; },
    frame: (t, T) => { T.once('r', 0.0, () => T.special(T.M, 4)); } },
  grupo: { dur: BB + 0.1, bots: 27, zone: 'bosque', at: [0, 128, 0], pre: 3, pre2: 1.6,
    setup: (T) => { T.immortal(); T.place(-3, 128, 0); T.M = T.Z().mobs.find((m) => m.def === 'morvak'); T.M.hp = 60000; T.hold(T.M); },
    stage: (T) => { let n = 0; T.team = []; for (const b of T.bots()) { if (b.cls === 'mage' && T.team.filter((q) => q.cls === 'mage').length >= 4 || n >= 15) continue; const a = Math.PI + (n - 7) * 0.33, r = b.cls === 'mage' ? 11 : 5.4; T.post(b, Math.sin(a) * r, 150 + Math.cos(a) * r, a + Math.PI); T.dress(b); b.maxHp = b.hp = 9000; T.fight(b, T.M); if (b.cls === 'mage') { b.cds[5] = 1e15; b.cds[3] = 1e15; } T.aggro(T.M, b); T.team.push(b); n++; } const y = T.ground(0, 150);
      T.cam = T.move({ p: [-9.5, y + 1.5, 138], l: [0, y + 3.2, 150], f: 50 }, { p: [-6.5, y + 1.7, 137], l: [0, y + 3.4, 150], f: 50 }, 2.4, 'lin'); },
    frame: (t, T) => { T.once('s', 0.0, () => T.special(T.M, 0)); } },
  cerco: { dur: BB + 0.1, bots: 27, cls: 'mage', hud: true, zone: 'bosque', at: [0, 128, 0], pre: 8, pre2: 1.8,
    setup: (T) => { T.immortal(); T.place(-2, 134, 0); T.M = T.Z().mobs.find((m) => m.def === 'morvak'); T.M.hp = 41000; T.hold(T.M); },
    stage: (T, G) => { let n = 0, g = 0; for (const b of T.bots()) { if (b.cls === 'mage' && g >= 2 || n >= 11) continue; if (b.cls === 'mage') g++; const a = Math.PI + (n - 5) * 0.42, r = b.cls === 'mage' ? 11 : 5.4; T.post(b, Math.sin(a) * r, 150 + Math.cos(a) * r, a + Math.PI); T.dress(b); b.maxHp = b.hp = 9000; T.fight(b, T.M); if (b.cls === 'mage') { b.cds[5] = 1e15; b.cds[3] = 1e15; } T.aggro(T.M, b); n++; } T.place(-1.5, 139, 0.1); G.actions.setTarget(T.M.id); G.cam.lookBy(40, -34); G.cam.zoomBy(-0.12); },
    frame: (t, T) => { T.once('e', 0.0, () => T.skill(1, T.M)); T.once('s', 0.2, () => T.special(T.M, 1)); T.once('f', 0.85, () => T.skill(3, T.M)); } },
  golpe: { dur: BB + 0.1, cls: 'knight', bots: 9, zone: 'bosque', at: [0, 128, 0], pre: 3, pre2: 0.7,
    setup: (T) => { T.immortal(); T.place(0.5, 141, 0); T.M = T.Z().mobs.find((m) => m.def === 'morvak'); T.M.hp = 20000; T.hold(T.M); },
    stage: (T) => { T.place(1.2, 141.4, 0); let n = 0; for (const b of T.bots()) { if (b.cls === 'mage' || n >= 4) continue; T.post(b, [-4, 4.6, -6, 6.5][n], [146, 146.5, 149, 150][n], [0.8, -0.8, 1.4, -1.4][n]); T.dress(b); b.maxHp = b.hp = 9000; T.fight(b, T.M); n++; } const y = T.ground(0, 150);
      T.cam = T.move({ p: [3.4, y + 0.8, 138.2], l: [0, y + 3.4, 150], f: 50 }, { p: [2.4, y + 0.7, 139.2], l: [0, y + 3.9, 150], f: 46 }, 2.4, 'lin'); T.shakeK = 1.6; },
    frame: (t, T) => { T.once('s', 0.05, () => T.special(T.M, 0)); T.once('c', 0.42, () => T.skill(2, T.M)); T.once('e', 1.02, () => T.skill(5, T.M)); } },
  // 7. fecho: a tela de título com o logotipo, sem os botões; o Olho se fecha no fim
  logo: { kind: 'title', dur: 7.6, css: 'html,body{background:#000!important}.ld,.st-acts{display:none!important}.st-title{justify-content:flex-start!important}.st-logo{width:46vw!important;max-height:none!important;margin-top:2vh}.logo{max-height:none!important}.ts{transform:translateY(21%);-webkit-mask-image:linear-gradient(transparent,#000 24%);mask-image:linear-gradient(transparent,#000 24%)}',
    setup: (T) => { __TITLE.open(1, true); __TITLE.pow(1, true); __TITLE.look(0, -0.1); window.__TZ = 1.02; const l = document.querySelector('.st-logo'); l.style.animation = 'none'; void l.offsetWidth; l.style.animation = 'lg 2.4s cubic-bezier(.16,.8,.3,1) both'; },
    frame: (t, T) => { window.__TZ = 1.02 + 0.10 * (t / 8); T.once('l', 1.6, () => __TITLE.look(0.35, -0.6)); T.once('c', 5.5, () => __TITLE.open(0)); } },
};
