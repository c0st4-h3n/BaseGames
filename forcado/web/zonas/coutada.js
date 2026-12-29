/* A Coutada: floresta de caça do Barão. Cenário em blender/z_coutada.py (o traçado e as marcas estão lá).
   Percurso: porteira, estrada dos batedores, clareira dos laços, canil de caça, cornija da ravina (desvio: ponte do Cavaleiro Chaleira), acampamento do monteiro, vau, círculo de Montaria, saída.
   Luz quente marca o caminho; luz verde marca lugar baixo ou escondido. */
'use strict';
{
const { R, clamp, lerp, sm, PI, T } = J, C = ENG.C, D = T.DoubleSide;
/* ------------------------------------------------------------ materiais */
const m = (n, t, o) => J.material('cou_' + n, t, o);
J.material('chao_cou', 't_cou_trilha.jpg', { map2: 't_cou_mata.jpg', bias: .3, tint: C(1, .9, 1) });
m('casca', 't_cou_casca.jpg', { tint: C(1.02, .96, 1.04) }); m('marco', 't_cou_casca.jpg', { fog: .66, tint: C(1.1, 1, 1.2) }); m('marco_folha', 't_cou_folhas.png', { fog: .66, cut: .4, side: D, tint: C(.9, .8, .95) });
m('folhas', 't_cou_folhas.png', { cut: .4, side: D, sway: .7, tint: C(1.15, 1.08, 1.1) }); m('fundo', 't_cou_fundo.png', { cut: .42, side: D, tint: C(.95, .9, 1.15), bias: -.4 }); m('placas', 't_cou_placas.png', { cut: .5, side: D, tint: C(1.35, 1.3, 1.25), bias: -.5 });
m('couro', 't_cou_couro.jpg', { side: D, tint: C(1.15, 1.05, 1) }); m('carne', 't_cou_carne.jpg', { side: D, tint: C(1.3, 1.1, 1.1) }); m('osso', 't_pedra.jpg', { side: D, tint: C(1.9, 1.7, 1.35) }); m('corda', 't_cou_couro.jpg', { side: D, tint: C(2.5, 2.2, 1.7) }); m('trapo', 't_cou_couro.jpg', { side: D, tint: C(2.7, 1.1, .95) }); m('palha', 't_madeira.jpg', { side: D, tint: C(1.9, 1.5, .8) }); m('ouro', 't_ferro.jpg', { side: D, tint: C(3., 2.1, .8) });
m('menir', 't_pedra.jpg', { side: D, bias: -.2, tint: C(1.22, 1.16, 1.34) }); m('agua', 't_cou_agua.jpg', { emit: .55, tint: C(.62, 1.15, .95), bias: 1 }); m('laje', 't_calcada.jpg', { bias: 1.4, tint: C(.95, .9, 1.05), side: D }); m('brilho', 't_pedra.jpg', { tint: C(.35, 2.9, 1.5), emit: 1, bias: 5, side: D });
/* ------------------------------------------------------------ sons */
SOM.def('cou_laco', v => { SOM.ruido(.30 * v, .002, .12, 2600, 500, 'bandpass', 1.4); SOM.tom(.16 * v, .002, .30, 260, 520, 'triangle'); SOM.ruido(.12 * v, .06, .35, 700, 240, 'bandpass', 3); });
SOM.def('cou_estala', v => { for (const t of [0, .05, .13]) SOM.tom(.10 * v, .001, .05, R(240, 420), 120, 'square', t); SOM.ruido(.10 * v, .001, .09, 2200, 500); });
SOM.def('cou_grade', v => { for (let i = 0; i < 7; i++) SOM.tom(.06 * v, .002, .08, 170 + 36 * (i % 3), 110, 'square', i * .06); SOM.tom(.42 * v, .002, .5, 100, 32, 'sine', .36); SOM.ruido(.3 * v, .30, .3, 1500, 90, 'lowpass'); });
SOM.def('cou_ergue', v => { for (let i = 0; i < 14; i++) SOM.tom(.045 * v, .002, .07, 200 + 30 * (i % 4), 130, 'square', i * .13); SOM.ruido(.08 * v, .2, 1.7, 420, 260, 'bandpass', 2); });
SOM.def('cou_plim', v => { [1, 1.5, 2.67].forEach((k, i) => SOM.tom(.14 * v / (i + 1), .001, .9, 1180 * k, 1150 * k, 'triangle')); SOM.ruido(.2 * v, .001, .08, 5200, 2400); SOM.tom(.10 * v, .002, .35, 520, 480, 'triangle', .28); });
SOM.def('cou_coruja', v => { for (const [t, f] of [[0, 410], [.42, 380], [.60, 372]]) SOM.tom(.05 * v, .05, .26, f, f * .93, 'sine', t); }); SOM.def('cou_uivo', v => { SOM.tom(.035 * v, .5, 1.6, 240, 420, 'triangle'); SOM.tom(.03 * v, .3, 1.9, 420, 250, 'triangle', 1.3); }); SOM.def('cou_vara', v => { SOM.ruido(.05 * v, .02, .12, 900, 300, 'bandpass', 2); SOM.tom(.03 * v, .001, .06, 300, 140, 'square'); });
/* ------------------------------------------------------------ ajudas */
const F = () => J.S.flags, aqui = () => J.z?.id === 'coutada', M = () => J.z.mem, tem = n => !!J.z.marcas[n];
const npc = (q, em, x = {}) => typeof NPCS !== 'undefined' && NPCS[q] ? [{ ...NPCS[q], em, quem: q, falar: typeof HIST !== 'undefined' && HIST.fala ? HIST.fala(q) : undefined, ...x }] : [];
const bilhete = (id, em, texto, r = 1.9) => { const q = J.marca(em); if (q && typeof HIST !== 'undefined' && HIST.leBilhete) J.interagivel({ x: q.x, z: q.z, r, texto, f: () => HIST.leBilhete(id) }); };
/* move uma peça de altura em t segundos (0 = já); peso: cai acelerando */
function ergue(nome, dy, t = 1, fim) { const p = J.z.pecas[nome]; if (!p) return fim?.(); p.userData.y0 ??= p.position.y; const a = p.position.y, b = p.userData.y0 + dy; if (t <= 0) { p.position.y = b; return fim?.(); } let k = 0; J.quadros.push(dt => { if (k >= 1) return; k = Math.min(1, k + dt / t); p.position.y = lerp(a, b, b < a ? k * k : sm(0, 1, k)); if (k >= 1) fim?.(); }); }
/* gira o eixo de tombo da peça: J.quebra derruba para -Z do mundo; aqui ela passa a cair para o ângulo dado */
function tombaPara(nome, a) { const p = J.z.pecas[nome]; if (!p || p.userData.eixo) return; const g = new T.Group(); while (p.children.length) g.add(p.children[0]); g.rotation.y = -a; p.rotation.order = 'YXZ'; p.rotation.y = a; p.add(g); p.userData.eixo = true; }
/* as malhas da floresta vêm em binário dentro do JSON (metade do tamanho): aqui viram as listas que o núcleo espera */
const TIPOS = { p: Int16Array, uv: Int16Array, i: Uint16Array, n: Int8Array, c: Uint8Array, g: Int8Array };
async function abre() { const o = await ENG.json('z_coutada.json'), g = {}; for (const n in o.g) { g[n] = {}; for (const k in o.g[n]) { const v = o.g[n][k]; g[n][k] = typeof v === 'string' ? Array.from(new TIPOS[k](Uint8Array.from(atob(v), c => c.charCodeAt(0)).buffer)) : v; } } return { ...o, g }; }
/* recorta as malhas grandes em quadras: só desenha o que está na tela e antes do fim da névoa */
const QUADRA = 27;
function recorta() {
  const l = M().quadras = []; for (const q of [...J.z.grupo.children]) {
    if (!q.isMesh || q.name.includes('|') || q.name.startsWith('longe_') || q.name.startsWith('cou_marco')) continue; const g = q.geometry, p = g.attributes.position.array, ix = g.index.array, cel = new Map();
    for (let i = 0; i < ix.length; i += 3) { const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3, k = Math.floor((p[a] + p[b] + p[c]) / 3 / QUADRA) * 1000 + Math.floor((p[a + 2] + p[b + 2] + p[c + 2]) / 3 / QUADRA); let v = cel.get(k); if (!v) cel.set(k, v = []); v.push(ix[i], ix[i + 1], ix[i + 2]); }
    for (const v of cel.values()) { const n = new T.BufferGeometry(); for (const a in g.attributes) n.setAttribute(a, g.attributes[a]); n.setIndex(v); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, z0 = 1e9, z1 = -1e9; for (const i of v) { const x = p[i * 3], y = p[i * 3 + 1], z = p[i * 3 + 2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z; } const c = new T.Vector3((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); n.boundingSphere = new T.Sphere(c, Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2); const h = new T.Mesh(n, q.material); h.name = q.name; h.matrixAutoUpdate = false; J.z.grupo.add(h); l.push([h, c.x, c.z, Math.hypot(x1 - x0, z1 - z0) / 2]); }
    J.z.grupo.remove(q);
  }
  for (const n in J.z.pecas) { const p = J.z.pecas[n]; for (const h of p.children) l.push([h, p.position.x, p.position.z, 5]); }          // some a malha, não o grupo: quem quebra a peça mexe no grupo
}
function some() { const c = J.cam.position, v = ENG.U.uFog.value.y + 3; for (const [h, x, z, r] of M().quadras ?? []) { h.visible = Math.hypot(x - c.x, z - c.z) - r < v; } }
/* ------------------------------------------------------------ laços: prendem quem passa correndo ou esquivando. Vale também para os caçadores */
J.estados.laco = { vel: 0, trava: true, entra(d) { BRACOS.toca('tonto', { dur: d.dur, mix: .06 }); }, quadro(dt) { const P = J.P; P.x = lerp(P.x, P.ed.x, 1 - Math.exp(-dt * 9)); P.z = lerp(P.z, P.ed.z, 1 - Math.exp(-dt * 9)); if (P.et > P.ed.dur) { J.muda('livre'); SOM.toca('cou_estala'); } } };
J.on('aperta', a => { if (J.P.est !== 'laco' || !/atk|sec|esquiva|usa|frente|tras|esq|dir/.test(a)) return; J.P.ed.dur -= .16; J.treme(.18); SOM.toca('cou_vara'); });
function armaLacos() { M().lacos = []; for (let i = 1; tem('laco' + i); i++) { const q = J.marca('laco' + i), p = J.z.pecas['laco' + i]; if (p) { p.scale.set(1, 1, 1); p.userData.y0 ??= p.position.y; p.position.y = p.userData.y0; } M().lacos.push({ x: q.x, z: q.z, p, armado: true }); } }
function dispara(l) { l.armado = false; SOM.toca('cou_laco', l.x, l.z); J.poeira(l.x, J.alt(l.x, l.z) + .1, l.z, 7, { s: .5, v: 1.6, cor: [.24, .20, .20] }); if (l.p) { let k = 0; J.quadros.push(dt => { if (k >= 1 || l.armado) return; k = Math.min(1, k + dt / .16); l.p.scale.set(1 - .72 * k, 1 + .3 * k, 1 - .72 * k); l.p.position.y = l.p.userData.y0 + .34 * k; }); } }
function lacos() {
  const P = J.P; for (const l of M().lacos ?? []) { if (!l.armado) continue;
    if (Math.hypot(P.x - l.x, P.z - l.z) < .66 && P.est !== 'morto' && (P.correndo || P.est === 'esquiva')) { dispara(l); P.inv = 0; P.vx = P.vz = 0; J.fere({ dano: 7, x: l.x, z: l.z, bloqueavel: false, empurra: 0, nome: 'laco' }); if (P.est !== 'morto' && J.modo === 'jogo') { J.muda('laco', { dur: 1.7, x: l.x, z: l.z }); if (!F().cou_laco) { F().cou_laco = 1; UI.nota('Laço de caça. Debata-se. Andando devagar, ele não dispara'); } J.alerta?.(l.x, l.z, 16); } continue; }
    for (const e of J.inimigos) if (e.vivo && !e.k.chefe && e.est === 'caca' && Math.hypot(e.x - l.x, e.z - l.z) < .6 && e.c.cur === 'corre') { dispara(l); e.abre(2.4); J.poeira(e.x, J.alt(e.x, e.z) + .2, e.z, 4, { s: .5 }); break; } }
}
/* ------------------------------------------------------------ jirau: parapeito e rampa seguram o corpo, mas não a vista nem a seta */
function jirau() {
  const s = (...q) => J.obstaculo({ seg: q, baixo: true, ativo: true }), [x0, x1, z0, z1] = [-18.6, -14.6, 23.4, 27.0], [r1, a, b] = [-8.8, 24.0, 26.4];
  s(x0, z0, x0, z1, .42); s(x0, z0, x1, z0, .42); s(x0, z1, x1, z1, .42); s(x1, z0, x1, a, .42); s(x1, b, x1, z1, .42); s(x1, a, r1, a, .42); s(x1, b, r1, b, .42);
  /* entre o parapeito e o chão de baixo é tudo cheio: não sobra fresta para o corpo cair */
  s(x0 - .45, z0 - .45, x0 - .45, z1 + .45, .87); s(x0 - .45, z1 + .45, x1, z1 + .45, .87); s(x0 - .45, z0 - .45, x1, z0 - .45, .87); s(x1 + .4, b + .47, r1 - 1.2, b + .47, .89); s(x1 + .4, 23.33, r1 - 1.2, 23.55, .87);
  s(x0 - .9, z0 - .9, x0 - .9, z1 + .9, .42); s(x0 - .9, z1 + .9, x1 + .2, z1 + .9, .42); s(x1 + .2, z1 + .9, x1 + 1, b + .95, .42); s(x1 + 1, b + .95, r1 - 1, b + .95, .42); s(x0 - .9, z0 - .9, x1, z0 - .9, .42); s(x1, z0 - .9, r1 - 1, a - .9, .42);
}
/* ------------------------------------------------------------ gaiola de Jonas */
function gaiola() {
  const q = J.marca('gaiola'), p = J.z.pecas.gaiola, c = J.marca('jonas'); if (!q || !c) return; const abre = () => { if (p) p.rotation.y = -1.9; };
  if (F().jonas_solto) return abre(); const j = J.npcs.find(n => n.quem === 'jonas'); if (j) { j.preso = true; if (j.c.tem('preso')) { j.anim = 'preso'; j.c.play('preso', { force: true }); } }
  M().porta = J.quebravel({ id: 'gaiola', seg: [c.x - .9, c.z + .95, c.x + .9, c.z + .95, .4], r: 1.2, por: ['pesado', 'selo'], aviso: 'Ferro mole. Um golpe pesado abre', f() {
    F().jonas_solto = 1; SOM.toca('cou_plim', c.x, c.z); J.salva(); J.emite('jonas_solto'); if (p) { let v = 0, a = 0; J.quadros.push(dt => { v += (-2.0 - a) * 26 * dt; v *= Math.exp(-dt * 2.6); a += v * dt; p.rotation.y = a; }); }
    const n = J.npcs.find(n => n.quem === 'jonas'); if (!n) return; J.depois(1.1, () => { if (!aqui() || J.modo !== 'jogo') return; if (n.falar && Math.hypot(J.P.x - n.x, J.P.z - n.z) < 5 && !J.inimigos.some(e => e.vivo && e.est !== 'dorme' && e.d < 12)) n.falar(n); foge(n); });
  } }); if (!M().porta) { F().jonas_solto = 1; abre(); }
}
/* solto, Jonas corre para casa pela trilha por onde o jogador veio */
function foge(n) {
  const rota = ['gaiola', 'r5c', 'r5a', 'fuga1', 'fuga2'].filter(tem).map(q => J.marca(q)); let i = 0, espera = .6; n.segue = n.preso = false; J.semInteragivel(n.alvo);
  J.quadros.push(dt => { if (n.foi || J.modo !== 'jogo') return; if ((espera -= dt) > 0) return; const q = rota[i]; if (!q || Math.hypot(J.P.x - n.x, J.P.z - n.z) > 26) { n.foi = true; J.cena.remove(n.c.root); J.cena.remove(n.som); J.npcs = J.npcs.filter(x => x !== n); return; }
    const a = Math.atan2(q.x - n.x, q.z - n.z), v = 4.3 * dt; n.x += Math.sin(a) * v; n.z += Math.cos(a) * v; if (Math.hypot(q.x - n.x, q.z - n.z) < .5) i++; n.dy = lerp(n.dy ?? 0, 0, 1 - Math.exp(-dt * 6)); n.yaw0 = a; const r = n.c.root; r.rotation.y += J.angd(a, r.rotation.y) * (1 - Math.exp(-dt * 10)); r.position.set(n.x, J.alt(n.x, n.z) + n.dy, n.z); n.som.position.set(n.x, J.alt(n.x, n.z) + .03, n.z); n.c.play(['corre', 'walk', 'vira', 'idle'].find(k => n.c.tem(k)), { mix: .15 }); });
}
/* ------------------------------------------------------------ barricadas */
function barricadas() {
  const a = J.marca('barricada_atalho'), b = J.marca('barricada_segredo'), seg = (q, l) => { const c = Math.cos(q.yawP), s = Math.sin(q.yawP); return [q.x - c * l, q.z + s * l, q.x + c * l, q.z - s * l, .5]; };
  if (a) { const d = J.marca('atalho_dentro'), dentro = () => (J.P.x - a.x) * (d.x - a.x) + (J.P.z - a.z) * (d.z - a.z) > 0; tombaPara('barricada_atalho', Math.atan2(d.x - a.x, d.z - a.z));
    const o = J.quebravel({ peca: 'barricada_atalho', seg: seg(a, 1.9), r: 1.6, get por() { return dentro() ? ['pesado', 'selo'] : []; }, get aviso() { return dentro() ? 'Escoras podres. Um golpe pesado derruba' : 'Escorada pelo outro lado'; }, f() { F().atalho_aberto = 1; UI.nota('Atalho aberto'); } }); if (o) J.gatilho({ x: a.x, z: a.z, r: 4.5, repete: true, f: () => { o.disse = false; } }); }
  if (b) { const d = J.marca('segredo_fora'); tombaPara('barricada_segredo', Math.atan2(b.x - d.x, b.z - d.z) + PI); J.quebravel({ peca: 'barricada_segredo', seg: seg(b, 1.7), r: 1.6, por: ['selo'], aviso: 'Troncos inteiros. O garfo não basta', f() { J.treme(1); } }); }
}
/* ------------------------------------------------------------ ponte: a corrente só desce para quem vence o Cavaleiro Chaleira */
function corrente() { const q = J.z.pecas.corrente_ponte; if (F().chaleira_vencido) { if (q) q.visible = false; return; } M().corrente = J.obstaculo({ seg: [-26.6, -30.4, -21.4, -30.4, .85], ativo: true, baixo: true }); J.interagivel({ x: -24, z: -29.4, r: 1.9, texto: 'Puxar a corrente', se: () => !!M().corrente?.ativo, f: () => { UI.nota('Presa. O dono da ponte tem a chave'); SOM.toca('ferro', -24, -30.4); } }); }
function soltaCorrente() { const c = M().corrente; if (!c?.ativo) return; c.ativo = false; J.semObstaculo(c); const q = J.z.pecas.corrente_ponte; SOM.toca('cou_grade', -24, -30.4); UI.nota('A corrente da ponte caiu'); ergue('corrente_ponte', -2.6, .9, () => { if (q) q.visible = false; }); }
/* ------------------------------------------------------------ Montaria. A luta começa ao pisar no círculo ou quando ela acorda; o portão só desce com o jogador do lado de dentro */
const CENTRO = [0, -64], MURO = [-2.4, -50.6, 2.4, -50.6, .55], chefe = () => J.inimigos.find(e => e.tipo === 'montaria' && e.vivo), dentroDoCirculo = r => Math.hypot(J.P.x - CENTRO[0], J.P.z - CENTRO[1]) < r;
function portoes() { ergue('portao_montaria', 3.3, 0); if (F().montaria_morta) ergue('portao_saida', 3.3, 0); else M().saida = J.obstaculo({ seg: [-2.4, -78.4, 2.4, -78.4, .55], ativo: true }); pedras(); }
/* sem o módulo de Montaria, as pedras ao menos seguram o corpo */
function pedras() { if (J.montariaPedras) return J.montariaPedras(); for (let i = 1; i <= 5; i++) { const q = J.marca('pedra' + i); if (q) J.obstaculo({ x: q.x, z: q.z, r: 1.15 }); } }
function comecaLuta() { const e = chefe(); if (e && !M().luta && !F().montaria_morta) J.chefe(e, { muros: [MURO] }); }
J.on('chefe', e => { if (!aqui() || e?.tipo !== 'montaria' || M().luta) return; M().luta = e; (e.muros ??= []).forEach(m => { m.ativo = false; }); });
/* roda a cada quadro enquanto a luta existe */
function luta() {
  const q = M(), e = q.luta; if (!e || q.abriu) return; if (!q.fechou) { const l = Math.hypot(e.x - CENTRO[0], e.z - CENTRO[1]); if (l > 11.6) { e.x = CENTRO[0] + (e.x - CENTRO[0]) * 11.6 / l; e.z = CENTRO[1] + (e.z - CENTRO[1]) * 11.6 / l; }
    if (dentroDoCirculo(12)) { q.fechou = true; if (!e.muros.length) e.muros.push(J.obstaculo({ seg: MURO, ativo: true })); e.muros.forEach(m => { m.ativo = true; }); ergue('portao_montaria', 0, .42, () => { SOM.toca('cou_grade', 0, -50.6); J.treme(.9); for (let i = -1; i < 2; i++) J.poeira(i * 1.5, J.alt(0, -50.6) + .2, -50.9, 4, { s: 1, v: 1.4 }); }); } }
}
function abreSaida() { if (!aqui() || M().abriu) return; M().abriu = true; F().montaria_morta = 1; J.salva(); J.depois(1.4, () => { if (!aqui()) return; if (M().saida) { J.semObstaculo(M().saida); M().saida = null; } SOM.toca('cou_ergue', 0, -78.4); ergue('portao_saida', 3.3, 2.4); ergue('portao_montaria', 3.3, 2.4); UI.nota('O portão do Pavilhão se abriu'); }); }
J.on('montaria_morta', abreSaida); J.on('morte', e => { if (!aqui()) return; if (e.tipo === 'montaria' && !J.montariaPedras) J.depois(2, abreSaida); if (/chaleira/.test(e.tipo)) J.depois(1.2, () => aqui() && soltaCorrente()); }); J.on('descansa', () => { if (aqui()) armaLacos(); });

J.zona('coutada', {
  nome: 'A Coutada', arquivo: 'z_coutada', monta: abre, get frase() { return typeof HIST !== 'undefined' && HIST.zonas?.coutada?.frase || 'É proibido caçar. É proibido correr. É proibido parecer comestível.'; }, corNevoa: [.24, .22, .56],
  climas: [
    { x: 18, z: 84, fog: [.155, .125, .335], fog2: [.20, .16, .47], perto: 5, longe: 56 },                                                                              // porteira
    { x: 0, z: 62, fog: [.15, .125, .33], fog2: [.19, .155, .45], perto: 5, longe: 52 },                                                                                // estrada
    { x: -18, z: 70, fog: [.07, .16, .24], fog2: [.12, .15, .36], perto: 3, longe: 40, lua: [.46, .42, 1.0], amb: [.09, .13, .24], chao: [.02, .15, .10] },              // valeta
    { x: -16, z: 36, fog: [.135, .14, .36], fog2: [.17, .17, .48], perto: 6, longe: 56, lua: [.64, .52, 1.18] },                                                         // clareira
    { x: -42, z: 8, fog: [.175, .115, .29], fog2: [.21, .14, .40], perto: 6, longe: 50, amb: [.135, .12, .25] },                                                         // canil
    { x: -8, z: -14, fog: [.09, .16, .30], fog2: [.14, .165, .45], perto: 6, longe: 62, lua: [.60, .52, 1.16], chao: [.02, .15, .10] },                                  // cornija e ravina
    { x: -28, z: -46, fog: [.10, .15, .31], fog2: [.15, .16, .45], perto: 5, longe: 56, chao: [.02, .14, .09] },                                                         // ermida
    { x: 22, z: -6, fog: [.165, .125, .32], fog2: [.20, .16, .44], perto: 6, longe: 56, amb: [.13, .13, .26] },                                                          // acampamento
    { x: 9, z: -34, fog: [.10, .155, .31], fog2: [.15, .165, .45], perto: 5, longe: 56, chao: [.02, .14, .10] },                                                         // vau
    { x: 0, z: -64, fog: [.17, .115, .35], fog2: [.23, .15, .50], ceu: [1.05, .95, 1.04], perto: 7, longe: 66, lua: [.72, .52, 1.26], amb: [.125, .125, .28] },          // círculo
    { x: 34, z: 34, fog: [.14, .125, .33], fog2: [.18, .15, .45], perto: 5, longe: 50 }, { x: 54, z: 41, fog: [.09, .15, .29], fog2: [.14, .15, .42], perto: 4, longe: 44, chao: [.02, .14, .09] }],
  nevoa: [[-24, -24, 9], [-6, -20, 8], [11, -31, 5], [-16, 36, 9], [-20, 62, 6], [-6, 77, 6], [0, -64, 9], [4, 62, 7], [-42, 8, 8], [-34, -50, 6]],
  get personagens() { return ['chaleira', 'jonas'].filter(n => J.tipos[n]); },
  inimigos: [
    { tipo: 'batedor', em: 'bat1', id: 'bat1', rota: ['r1b', 'r1a'] }, { tipo: 'batedor', em: 'bat2', id: 'bat2' }, { tipo: 'batedor', em: 'bat3', id: 'bat3' },
    { tipo: 'besteiro', em: 'besteiro1', id: 'bes1', jirau: true }, { tipo: 'batedor', em: 'bat4', id: 'bat4', rota: ['r4a', 'r4b'] },
    { tipo: 'sabujo', em: 'sab1', id: 'sab1', rota: ['r5a', 'r5d'] }, { tipo: 'sabujo', em: 'sab2', id: 'sab2' }, { tipo: 'sabujo', em: 'sab3', id: 'sab3' }, { tipo: 'batedor', em: 'bat5', id: 'bat5' },
    { tipo: 'sabujo', em: 'sab4', id: 'sab4', rota: ['r6a', 'r6b'] }, { tipo: 'besteiro', em: 'bes2', id: 'bes2' },
    { tipo: 'batedor', em: 'bat6', id: 'bat6', unico: true }, { tipo: 'monteiro', em: 'monteiro1', id: 'mon1', unico: true, rota: ['rm1', 'rm2', 'rm3'] },
    { tipo: 'batedor', em: 'bat7', id: 'bat7', rota: ['r7a', 'r7b'] }, { tipo: 'sabujo', em: 'sab5', id: 'sab5' },
    { tipo: 'montaria', em: 'montaria', id: 'montaria', unico: true, muros: [MURO], se: S => !S.flags.montaria_morta }],
  get npcs() { return [...npc('jonas', 'jonas', { dy: .36, se: S => !S.flags.jonas_solto && !S.flags.jonas_entregue }), ...npc('chaleira', 'chaleira', {})]; },
  altares: [{ em: 'altar_ponte', id: 'encruzilhada', nome: 'Encruzilhada da ponte' }, { em: 'altar_acampamento', id: 'acampamento', nome: 'Acampamento do monteiro' }],
  itens: [{ id: 'segredo1', em: 'segredo1', lascas: 1, texto: 'Pegar a lasca', cor: [.6, 1, .7] }, { id: 'segredo2', em: 'segredo2', lascas: 1, texto: 'Pegar a lasca', cor: [.6, 1, .7] }, { id: 'segredo3', em: 'segredo3', lascas: 1, cobres: 60, texto: 'Pegar a lasca', cor: [.6, 1, .7] },
    { id: 'pao', em: 'item_pao', paes: 1, texto: 'Pegar o pão' }, { id: 'valeta', em: 'item_valeta', cobres: 25, texto: 'Revistar a trouxa' }, { id: 'canil', em: 'item_canil', cobres: 30, texto: 'Pegar os cobres' }, { id: 'mirante', em: 'item_mirante', cobres: 45, texto: 'Revistar o caçador' }],
  saidas: [{ em: 'saida_vila', para: 'vila', chega: 'de_coutada', texto: 'Voltar à vila', r: 2.2 }, { em: 'saida_pavilhao', para: 'pavilhao', chega: 'de_coutada', texto: 'Seguir para o Pavilhão', r: 2.4, se: S => S.flags.montaria_morta }],
  gatilhos: [{ em: 'montaria', r: 10.6, repete: true, f: comecaLuta }],
  entra() { if (!J.z.aberto) recorta(); jirau(); armaLacos(); gaiola(); barricadas(); corrente(); portoes(); bilhete('batedores', 'papel_batedores', 'Ler o rol'); bilhete('monteiro', 'papel_monteiro', 'Ler o caderno'); bilhete('carta', 'papel_carta', 'Ler a carta'); M().som = 6; some(); },
  quadro(dt) {
    if (dt <= 0) return; const q = M(), P = J.P; if ((q.tv = (q.tv ?? 0) - dt) <= 0) { q.tv = .2; some(); } luta(); if (J.modo === 'jogo') lacos(); if (F().chaleira_vencido) soltaCorrente();
    if ((q.som -= dt) <= 0) { q.som = R(7, 17); const a = R(2 * PI), d = R(8, 22); SOM.toca(['cou_coruja', 'cou_vara', 'cou_vara', 'cou_uivo'][R(4) | 0], P.x + Math.cos(a) * d, P.z + Math.sin(a) * d); }
    /* vaga-lumes nos lugares de luz verde */
    if (R() < dt * 5) { const l = J.luzes().filter(l => l.f === 'verde' && Math.hypot(l.p[0] - P.x, l.p[2] - P.z) < 24); if (l.length) { const v = J.escolhe(l), x = v.p[0] + R(-4, 4), z = v.p[2] + R(-4, 4); J.faisca(x, v.p[1] + R(-.8, 1.2), z, 1, [.25, 1, .5], { v: .3, g: -.06, s: .05, l: 3.2 }); } }
  }
});
}
