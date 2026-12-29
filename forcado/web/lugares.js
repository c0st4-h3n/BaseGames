/* Lugares do mundo aberto: materiais (lug_*) e o que cada lugar faz enquanto o jogador está perto. Modelos em blender/z_lugares.py; leitura e recompensa são de quem usa as marcas. */
'use strict';
{
const { R, clamp, sm, PI, T } = J, C = ENG.C, D = T.DoubleSide, m = (n, t, o) => J.material('lug_' + n, t, o);
/* ------------------------------------------------------------ materiais */
m('sapo', 't_lug_sapo.jpg', { side: D, tint: C(1.05, 1.1, 1) }); m('queimado', 't_lug_queimado.jpg', { side: D }); m('cascalho', 't_lug_cascalho.jpg', { side: D }); m('vitral', 't_lug_vitral.png', { cut: .5, side: D, emit: .92, fog: .35, tint: C(1.15, 1.1, 1.15) });
m('placas', 't_lug_placas.png', { cut: .5, side: D, tint: C(1.12, 1.12, 1.16), bias: -.5 }); m('olhos', 't_lug_placas.png', { cut: .5, side: D, emit: 1, fog: .35, tint: C(1.1, 1.05, 1), bias: -.6 }); m('cera', 't_pedra.jpg', { side: D, tint: C(1.7, .30, .26), emit: .12, bias: 2 });
m('solar', 't_muro.jpg', { side: D, tint: C(1.55, 1.5, 1.52) }); m('rocha', 't_pedra.jpg', { side: D, tint: C(.80, .78, .96), bias: .8 }); m('lodo', 't_pedra.jpg', { side: D, tint: C(.66, .92, .92), bias: .6 }); m('sebe', 't_zon_feno.jpg', { side: D, tint: C(.46, .56, .40) }); m('estatua', 't_pedra.jpg', { side: D, tint: C(1.55, 1.5, 1.62) }); m('cinza', 't_zon_reboco.jpg', { side: D, tint: C(.62, .60, .70), bias: 1 }); m('corda', 't_zon_feno.jpg', { side: D, tint: C(.95, .88, .80) }); m('pena', 't_pedra.jpg', { side: D, tint: C(.70, .78, 1.12) }); m('agua', 't_cou_agua.jpg', { side: D, emit: .30, tint: C(.42, .62, .70), bias: 1.4 });
/* ------------------------------------------------------------ sons */
const depois = (s, f) => setTimeout(f, s * 1000), D_ = SOM.def, r_ = SOM.ruido, t_ = SOM.tom;
D_('lug_pinga', v => { t_(.06 * v, .002, .10, 1500, 620); t_(.03 * v, .002, .22, 820, 700, 'sine', .07); });
D_('lug_coaxo', v => { for (let i = 0; i < 5; i++) t_(.13 * v, .01, .07, 74 + i * 3, 52, 'sawtooth', i * .085); r_(.10 * v, .05, .5, 240, 120, 'lowpass'); });
D_('lug_pio', v => { t_(.07 * v, .06, .34, 372, 352); t_(.06 * v, .05, .16, 390, 380, 'sine', .62); t_(.08 * v, .06, .62, 372, 318, 'sine', .86); });
D_('lug_guizo', v => { for (let i = 0; i < 4; i++) t_(.028 * v, .002, .5, 1700 + R(900), 1650 + R(700), 'triangle', i * R(.05, .13)); });
D_('lug_range', v => { r_(.13 * v, .3, 1.1, 190, 120, 'bandpass', 7); t_(.06 * v, .25, 1.1, 72, 54, 'sawtooth'); r_(.05 * v, .2, .8, 1500, 900, 'bandpass', 9); });
D_('lug_tambor', v => { t_(.30 * v, .003, .32, 92, 48); r_(.10 * v, .002, .08, 600, 160, 'lowpass'); });
D_('lug_gane', v => { t_(.032 * v, .12, .5, 620, 480, 'triangle'); t_(.026 * v, .10, .7, 560, 400, 'triangle', .75); });
D_('lug_arranha', v => { [0, .16, .3, .52].forEach(a => depois(a, () => r_(.09 * v, .02, .10, 1500, 900, 'bandpass', 3))); });
D_('lug_corrente', v => { for (let i = 0; i < 5; i++) t_(.022 * v, .001, .16, 2100 + R(900), 1800, 'triangle', i * .06 + R(.03)); });
D_('lug_madeira', v => { t_(.045 * v, .16, .5, 150 + R(40), 205 + R(50), 'sawtooth'); r_(.05 * v, .14, .5, 420, 640, 'bandpass', 8); });
D_('lug_brasa', v => { [0, .05, .19].forEach(a => depois(a + R(.05), () => r_(.05 * v, .001, .03, 3800, 1500))); });
D_('lug_reza', v => { for (let i = 0; i < 6; i++) depois(i * .24 + R(.08), () => r_(.030 * v, .05, .13, 700 + R(700), 500 + R(300), 'bandpass', 5)); });
D_('lug_folego', v => { r_(.045 * v, .9, .5, 260, 520, 'bandpass', 2); depois(1.7, () => r_(.05 * v, .3, 1.5, 480, 180, 'bandpass', 2)); });
D_('lug_batida', v => { [0, .5, 1.0].forEach(a => { t_(.26 * v, .002, .18, 86, 44, 'sine', a); depois(a, () => r_(.12 * v, .001, .10, 900, 180, 'lowpass')); }); });
D_('lug_rato', v => { [0, .06, .13, .3, .36].forEach(a => depois(a, () => r_(.035 * v, .002, .03, 2600, 1700))); t_(.012 * v, .02, .08, 3300, 3900, 'sine', .42); });
D_('lug_onda', v => { r_(.06 * v, .5, .9, 300, 700, 'bandpass', 1.5); });
const zumbe = (l, x, z, f) => { const p = l.p(x, z), v = Math.max(0, 1 - Math.hypot(p.x - J.P.x, p.z - J.P.z) / 26) ** 1.4; [1, 2.01, 2.72].forEach((k, i) => t_(.075 * v / (1 + i), .5, 2.6 / (1 + i * .5), f * k, f * k * .996)); };          // sem badalo: o sino só geme, sem batida
/* ------------------------------------------------------------ ajuda: distância do jogador a um ponto do lugar, sorteio no tempo, som, faísca */
const perto = (l, x, z) => { const p = l.p(x, z); return Math.hypot(p.x - J.P.x, p.z - J.P.z); }, toca = (l, n, x, z) => { const p = l.p(x, z); SOM.toca(n, p.x, p.z); };
const vez = (l, n, dt, a, b) => { const m = l.mem; m[n] = (m[n] ?? R(b)) - dt; if (m[n] > 0) return false; m[n] = R(a, b); return true; };
const brasa = (l, x, y, z, n = 1, e = .4) => { const p = l.p(x + R(-e, e), z + R(-e, e)); J.faisca(p.x, p.y + y, p.z, n, [1, .46, .14], { v: .35, g: -.7, s: .045, l: 2.4 }); }, cinza = (l, x, y, z, o = {}) => { const p = l.p(x, z); J.poeira(p.x, p.y + y, p.z, 1, { cor: [.52, .48, .55], s: .5, v: .25, l: 2.6, a: .16, ...o }); };
/* a cera só aparece no batente de quem já ganhou o selo daquela casa */
const ceras = (l, dt) => { if (!vez(l, 'cera', dt, .5, .7)) return; for (const n in l.pecas) if (n.startsWith('cera_')) { const v = !!J.S?.selos?.[n.slice(5)], o = l.pecas[n]; if (v && !o.visible && l.mem.viuCera) { const p = l.p(o.position.x, o.position.z); J.faisca(p.x, p.y + o.position.y, p.z, 14, [1, .3, .2], { v: 1, g: 1, s: .07 }); SOM.toca('lug_cera', p.x, p.z); } o.visible = v; } l.mem.viuCera = 1; };
SOM.def('lug_cera', v => { r_(.14 * v, .002, .25, 900, 200, 'lowpass'); t_(.12 * v, .002, .3, 160, 90); });
const lugar = (n, o) => { if (typeof MUNDO !== 'undefined') MUNDO.def(n, { ...o, entra(l) { l.mem.t = R(9); for (const k in l.pecas) if (k.startsWith('cera_')) l.pecas[k].visible = false; o.entra?.(l); }, quadro(l, dt) { if (!(dt > 0) || perto(l, 0, 0) > 70) return; l.mem.t += dt; o.quadro?.(l, dt); } }); };
/* ------------------------------------------------------------ as quatro portas */
lugar('porta_sapo', { quadro(l, dt) {
  ceras(l, dt); if (vez(l, 'pinga', dt, .7, 2.6)) { const x = R(-2.8, 2.8), p = l.p(x, -1.9); toca(l, 'lug_pinga', x, -1.9); J.poeira(p.x, p.y + .06, p.z, 1, { cor: [.4, .7, .4], s: .25, v: .2, l: .5, a: .3 }); }
  if (vez(l, 'coaxo', dt, 11, 20)) toca(l, 'lug_coaxo', R(-6, 6), -9); if (vez(l, 'corrente', dt, 9, 18)) toca(l, 'lug_corrente', 10.8, .8);
} });
lugar('porta_coruja', { quadro(l, dt) {
  const m = l.mem; ceras(l, dt); for (const i of [1, 2, 3]) { const o = l.pecas['olhos' + i]; if (!o) continue; if (m['f' + i] > 0) { if ((m['f' + i] -= dt) <= 0) o.visible = true; } else if (vez(l, 'p' + i, dt, 1.6, 6.5)) { m['f' + i] = R() < .2 ? R(.6, 1.6) : .13; o.visible = false; } }
  if (vez(l, 'pio', dt, 12, 22)) toca(l, 'lug_pio', R(-14, 14), -5); if (vez(l, 'guizo', dt, 5, 12) || J.P.correndo && perto(l, 0, 3) < 11 && vez(l, 'susto', dt, .5, 1.2)) toca(l, 'lug_guizo', R(-8, 8), 1);
} });
lugar('porta_lampreia', { quadro(l, dt) {
  const m = l.mem; ceras(l, dt); if (vez(l, 'gira', dt, 3.2, 5.5)) { m.g = 0; m.lado = R() < .5 ? -1 : 1; toca(l, 'lug_range', 0, -2.5); } if (m.g < 1) { const a = sm(0, 1, m.g); m.g += dt / 1.5; const b = sm(0, 1, m.g) - a; [1, -.72, .5].forEach((k, i) => { const o = l.pecas['anel' + (i + 1)]; if (o) o.rotation.z += b * k * m.lado * PI / 8; }); }
  if (l.pecas.lingua) { const k = 1 + Math.sin(m.t * .9) * .035; l.pecas.lingua.scale.set(k, k, 1); } m.bum = (m.bum ?? 0) - dt; if (m.bum <= 0) { m.bn = ((m.bn ?? 0) + 1) % 4; m.bum = [1.5, .75, .375, .375][m.bn]; toca(l, 'lug_tambor', 0, -9); }          // marcha do outro lado do muro
  if (vez(l, 'onda', dt, 3, 6)) toca(l, 'lug_onda', R() < .5 ? -7 : 7, 4);
} });
lugar('porta_solar', { quadro(l, dt) {
  ceras(l, dt); if (vez(l, 'gane', dt, 13, 26)) { toca(l, 'lug_gane', R(-3, 3), -6); if (R() < .6) depois(1.8, () => toca(l, 'lug_arranha', 0, -5)); } if (vez(l, 'corrente', dt, 7, 15)) toca(l, 'lug_corrente', 2.6, -2.5);          // nesta casa não há cães
} });
/* ------------------------------------------------------------ Cardal: brasa, cinza, a coleira balançando e um berço que para quando alguém chega */
const FOGOS = [[-10.4, 7.0], [13.8, -1.8], [8.2, -13.2], [-3.6, -14.4], [10.4, 7.6], [-12.4, -3.0]];
lugar('cardal', { quadro(l, dt) {
  const m = l.mem, c = l.pecas.coleira, b = l.pecas.berco; if (c) { c.rotation.z = Math.sin(m.t * 1.3) * .07; c.rotation.x = Math.sin(m.t * .9 + 1) * .05; }
  const d = b ? perto(l, b.position.x, b.position.z) : 99; m.emb = (m.emb ?? 1) + ((d < 3.4 ? 0 : 1) - (m.emb ?? 1)) * Math.min(1, dt * (d < 3.4 ? 5 : .25)); if (b) { b.rotation.z = Math.sin(m.t * 1.7) * .13 * m.emb; if (m.emb > .5 && vez(l, 'berco', dt, 1.75, 1.95)) toca(l, 'lug_madeira', b.position.x, b.position.z); }
  if (vez(l, 'brasa', dt, .10, .35)) { const f = J.escolhe(FOGOS); brasa(l, f[0], R(.2, .8), f[1], 1, .8); } if (vez(l, 'cinza', dt, .25, .6)) cinza(l, clamp(R(-9, 9), -20, 20), R(1.5, 3.4), R(-9, 9), { g: .12, s: .10, a: .55, l: 4, v: .5 });
  if (vez(l, 'fumo', dt, .8, 1.8)) { const f = J.escolhe(FOGOS); cinza(l, f[0], .8, f[1], { g: -.35, s: 1.3, a: .13 }); } if (vez(l, 'estala', dt, 2, 6)) { const f = J.escolhe(FOGOS); toca(l, 'lug_brasa', f[0], f[1]); }
} });
/* ------------------------------------------------------------ marcos do caminho */
lugar('moinho', { quadro(l, dt) {          // roda sem vento, aos trancos; de vez em quando volta
  const m = l.mem, o = l.pecas.pas; if (vez(l, 'tranco', dt, 2.4, 6)) { m.alvo = R() < .2 ? -.12 : R(.1, .34); toca(l, 'lug_madeira', 0, 0); if (R() < .4) depois(.5, () => toca(l, 'lug_range', 0, 0)); } m.v = (m.v ?? 0) + ((m.alvo ?? 0) - (m.v ?? 0)) * Math.min(1, dt * 1.8); m.alvo = (m.alvo ?? 0) * Math.exp(-dt * .55); if (o) o.rotation.z += m.v * dt;
  if (vez(l, 'corvo', dt, 16, 34)) toca(l, 'corvo', -5.7, 1.4);
} });
lugar('forca', { quadro(l, dt) { const m = l.mem; [1, 2, 3].forEach(i => { const o = l.pecas['corda' + i]; if (o) { o.rotation.z = Math.sin(m.t * (1.05 + i * .13) + i * 2) * .075; o.rotation.x = Math.sin(m.t * .8 + i) * .05; } }); if (vez(l, 'range', dt, 3, 6)) toca(l, 'lug_madeira', 1.5, -2); if (vez(l, 'corvo', dt, 11, 26)) toca(l, 'corvo', 4.6, -1); } });
lugar('ermida', { quadro(l, dt) { if (vez(l, 'folego', dt, 4.2, 5.4)) toca(l, 'lug_folego', R() < .5 ? -2.2 : 2.2, J.escolhe([3.6, 1.6, -.4, -2.4])); if (vez(l, 'po', dt, 1, 2.4)) cinza(l, R(-3, 3), 2.6, R(-5, 4), { s: .9, a: .08, g: .06 }); } });          // alguém ainda dorme aqui, mas as enxergas estão vazias
lugar('menires', { quadro(l, dt) { if (vez(l, 'brasa', dt, .3, .9)) brasa(l, 0, .35, 0); if (vez(l, 'estala', dt, 3, 7)) toca(l, 'lug_brasa', 0, 0); if (vez(l, 'reza', dt, 6, 13) && perto(l, 0, 0) < 13) { const a = J.escolhe([0, 1, 2, 3, 4, 5, 6]) * .733 + .94; toca(l, 'lug_reza', Math.sin(a) * 6, Math.cos(a) * 6); } } });
lugar('celeiro', { quadro(l, dt) {          // o prato do Duque desce sozinho
  const m = l.mem, o = l.pecas.balanca; if (o) { o.rotation.z = Math.sin(m.t * .6) * .035; o.rotation.y = Math.sin(m.t * .37) * .10; } if (vez(l, 'rato', dt, 3.5, 9)) toca(l, 'lug_rato', R(-3.5, 3.5), -4.2); if (vez(l, 'po', dt, .8, 2)) cinza(l, R(-3, 3), R(2, 4), R(-4, 4), { cor: [.62, .54, .40], s: .5, a: .14, g: .15 });
} });
lugar('sinos', { quadro(l, dt) {          // gemem e balançam quando alguém passa
  const m = l.mem; [1, 2, 3, 4, 5].forEach(i => { const o = l.pecas['sino' + i]; if (!o) return; const d = perto(l, o.position.x, o.position.z), k = 'a' + i; m[k] = Math.max(m[k] ?? 0, d < 3.2 ? .16 * (1 - d / 3.2) + .05 : 0) * Math.exp(-dt * .42); o.rotation.z = Math.sin(m.t * 2.1 + i) * (m[k] + .012); if (d < 3.4 && !(m['s' + i] > 0)) { m['s' + i] = R(2.6, 3.6); zumbe(l, o.position.x, o.position.z, [146.8, 196, 98, 130.8, 164.8][i - 1]); } m['s' + i] = (m['s' + i] ?? 0) - dt; });
} });
lugar('jaulas', { quadro(l, dt) { if (vez(l, 'corrente', dt, 5, 12)) toca(l, 'lug_corrente', J.escolhe([-5.6, -2.8, 0, 2.8, 5.6]), -1); if (vez(l, 'marcha', dt, 14, 24)) [0, .75, 1.12, 1.5].forEach(a => depois(a, () => toca(l, 'lug_tambor', 4, 9))); } });
lugar('vigia', { quadro(l, dt) { if (vez(l, 'range', dt, 4, 9)) toca(l, 'lug_madeira', 0, -1.6); if (vez(l, 'corvo', dt, 18, 36)) toca(l, 'corvo', 0, -1.6); } });
const EIXO = new T.Vector3(Math.cos(.454), 0, -Math.sin(.454)); lugar('balsa', { quadro(l, dt) { const o = l.pecas.guincho, m = l.mem; if (vez(l, 'puxa', dt, 5, 10)) { m.p = 1; toca(l, 'lug_madeira', -3.6, .6); } if (m.p > 0) { m.p -= dt * .9; if (o) o.rotateOnAxis(EIXO, dt * Math.sin(Math.max(0, m.p) * PI) * .9); } if (vez(l, 'onda', dt, 2.5, 5)) toca(l, 'lug_onda', -5.5, 7); } });          // alguém puxa do outro lado
lugar('poco_lacrado', { quadro(l, dt) { if (perto(l, 0, 0) < 9 && vez(l, 'bate', dt, 9, 17)) { toca(l, 'lug_batida', 0, 0); [0, .5, 1].forEach(a => depois(a, () => { if (l.grupo) for (let i = 0; i < 4; i++) cinza(l, R(-1.6, 1.6), 1.5, R(-1.6, 1.6), { s: .35, a: .3, l: .8 }); })); } if (vez(l, 'pinga', dt, 2, 5)) toca(l, 'lug_pinga', 0, 0); } });          // três batidas, de dentro
lugar('cruzeiro', { quadro(l, dt) { if (vez(l, 'range', dt, 6, 13)) toca(l, 'lug_madeira', J.escolhe([-3.5, 3.6]), 2.2); if (vez(l, 'corrente', dt, 9, 20)) toca(l, 'lug_corrente', 0, 0); } });
/* canil: o pano preto que fechava o túnel para a tela de carregamento sai; agora a boca dá na estrada e quem chega de fora vê a grade lá dentro */
J.on('sitio', id => { if (id !== 'canil') return; for (const [q] of MUNDO.sitios.canil?.quadras ?? []) { if (q.name !== 'z_breu') continue; const p = q.geometry.attributes.position.array, i = q.geometry.index.array, v = []; for (let k = 0; k < i.length; k += 3) if (!(p[i[k] * 3] < -18.4 && p[i[k + 1] * 3] < -18.4 && p[i[k + 2] * 3] < -18.4)) v.push(i[k], i[k + 1], i[k + 2]); if (v.length < i.length) q.geometry.setIndex(v); } });
}
