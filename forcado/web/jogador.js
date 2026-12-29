/* Jogador: movimento, golpes, bloqueio, esquiva, cura, dano, morte, progressão. Estados em J.estados (golpes.js acrescenta outros). */
'use strict';
{
const { clamp, lerp, sm, angd, R, G, PI, I } = J;
const P = J.P = { x: 0, z: 0, y: 1.52, yaw: 0, pitch: 0, vx: 0, vz: 0, vida: 100, vidaMax: 100, fol: 100, folMax: 100, oleo: 60, oleoMax: 60, est: 'livre', et: 0, ed: {}, g: null, gt: 0, combo: 0, comboT: 0, fila: null, filaT: 0, inv: 0, passo: 0, dor: 0, agacha: 0, folT: 0, vivo: true, forcaMul: 1 };
J.novo = () => ({ v: 1, zona: 'canil', altar: null, nivel: 1, cobres: 0, lascas: 0, atr: { vida: 0, folego: 0, forca: 0, oleo: 0 }, nos: {}, forma: 'estabulo', selos: {}, paes: 4, paesMax: 4, forja: 0, flags: {}, mortos: {}, pegos: {}, perdidos: null, tempo: 0, mortes: 0 });
J.S = J.novo();
J.salva = () => { const t = JSON.stringify(J.S); J.reserva = JSON.parse(t); try { localStorage.setItem('forcado', t); } catch {} }; J.le = () => { let s = null; try { s = JSON.parse(localStorage.getItem('forcado')); } catch {} s ??= J.reserva; return s?.v === 1 ? { ...J.novo(), ...s } : null; };
J.recalcula = (cheio) => { const a = J.S.atr, m = P.vidaMax; P.vidaMax = 100 + 12 * a.vida; P.folMax = 100 + 8 * a.folego; P.oleoMax = 60 + 10 * a.oleo; P.forcaMul = (1 + .06 * a.forca) * (1 + .12 * J.S.forja); if (cheio) { P.vida = P.vidaMax; P.fol = P.folMax; P.oleo = P.oleoMax; } else P.vida = Math.min(P.vidaMax, P.vida + Math.max(0, P.vidaMax - m)); J.emite('recalcula'); };
/* ------------------------------------------------------------ progressão */
J.custoNivel = (n = J.S.nivel) => 60 + 25 * n; J.ganha = n => { J.S.cobres += n; J.emite('cobres', n); }; J.lasca = n => { J.S.lascas += n; SOM.toca('lasca'); UI.nota(n > 1 ? `${n} lascas de brasão` : 'Lasca de brasão'); J.emite('lasca', n); };
J.sobe = atr => { const c = J.custoNivel(); if (J.S.cobres < c) return false; J.S.cobres -= c; J.S.nivel++; J.S.atr[atr]++; J.recalcula(); if (J.S.nivel % 3 === 0) J.lasca(1); J.emite('nivel', J.S.nivel); J.salva(); return true; };
J.descansa = alt => { J.S.altar = { zona: J.z.id, x: P.x, z: P.z, yaw: P.yaw, id: alt?.id }; (J.S.altares ??= {})[alt?.id ?? J.z.id] = { ...J.S.altar, nome: alt?.nome ?? 'Altar da vila' }; J.recalcula(true); J.S.paes = J.S.paesMax; for (const z in J.S.mortos) for (const id in J.S.mortos[z]) if (J.S.mortos[z][id] !== 2) delete J.S.mortos[z][id]; J.povoa(); SOM.toca('altar'); J.salva(); J.emite('descansa', alt); UI.abre('altar', alt); };
/* ------------------------------------------------------------ estados. { entra(d), quadro(dt), sai(), vel: 0..1 de velocidade, trava: não sai por ação do jogador } */
J.muda = (n, d = {}) => { J.estados[P.est]?.sai?.(n); P.est = n; P.et = 0; P.ed = d; J.estados[n].entra?.(d); };
const podeAgir = () => P.est === 'livre' || P.est === 'bloqueio' || P.est === 'golpe' && P.gt >= P.g.cancela;
const gasta = n => { P.fol = Math.max(0, P.fol - n); P.folT = .5; }; J.gasta = gasta;
J.golpeia = (nome, d = {}) => { const g = GOLPES[nome]; if (!g) return console.warn('golpe desconhecido: ' + nome); if (P.fol <= 2) { UI.semFolego?.(); return; } J.muda('golpe', { nome, ...d }); };
const forma = () => FORMAS[J.S.forma] ?? FORMAS.estabulo; J.forma = forma;
const proximoLeve = () => { const l = J.listaLeves ? J.listaLeves(forma()) : forma().leves, n = l[P.combo % l.length]; P.combo = (P.combo + 1) % l.length; return n; };
J.estados = {
  livre: { vel: 1, entra() { P.g = null; } },
  golpe: {
    vel: .5, entra(d) { const g = P.g = GOLPES[d.nome]; P.gt = 0; P.bateram = g.hits.map(() => new Set()); P.soou = false; P.decidiu = !g.leve || !!d.semCarga; P.carga = d.carga ?? 0; gasta(g.fol ?? 12); BRACOS.toca(g.clipe ?? d.nome, { dur: g.dur, at: d.at ?? 0 }); P.gt = d.at ?? 0; if (g.inv) P.inv = Math.max(P.inv, g.inv); g.entra?.(d); J.emite('golpe', g, d); },
    quadro(dt) {
      const g = P.g, a = P.gt; P.gt += dt * (g.rit ?? 1);
      if (!P.decidiu && P.gt >= (g.prep ?? .11)) { P.decidiu = true; if (I.on.atk && forma().pesado) return J.muda('carga'); }
      if (!P.soou && P.gt >= (g.somEm ?? g.hits[0]?.t[0] - .05 ?? .1)) { P.soou = true; SOM.toca(g.som ?? 'golpe'); }
      for (const [t0, t1, dist] of g.avanco ?? []) { const k = Math.max(0, Math.min(P.gt, t1) - Math.max(a, t0)) / (t1 - t0); if (k > 0) avanca(dist * k); }
      g.hits.forEach((h, i) => { if (P.gt >= h.t[0] && a <= h.t[1]) J.varre(h, P.bateram[i], g); }); g.quadro?.(dt, a, P.gt);
      if (P.filaT > 0 && P.gt >= g.cancela) { const f = P.fila; P.fila = null; P.filaT = 0; if (f === 'atk') return J.golpeia(proximoLeve()); if (f === 'pesado') return J.muda('carga'); }
      if (P.gt >= g.cancela && I.on.sec && forma().secundario === 'bloqueio') return J.muda('bloqueio'); if (P.gt >= g.dur) { P.comboT = .45; J.muda('livre'); }
    }, sai() { if (P.g?.sai) P.g.sai(); }
  },
  /* segurar o ataque: P.ed.k vai de 0 a 1 em .9 s; soltar dispara o pesado */
  carga: { vel: .4, entra() { P.combo = 0; BRACOS.toca(forma().carga ?? 'carga', { segura: true, mix: .1 }); }, quadro(dt) { P.ed.k = clamp(P.et / .9, 0, 1); if (!(I.on.atk || I.on.pesado) && P.et > .12 || P.et > 1.6) J.golpeia(J.nomePesado ? J.nomePesado(forma(), P.ed.k) : forma().pesado, { carga: P.ed.k }); } },
  bloqueio: { vel: .5, entra() { P.bloqT = J.t; BRACOS.toca('bloqueio', { segura: true, mix: .07 }); }, quadro() { if (!I.on.sec) J.muda('livre'); } },
  esquiva: { vel: 0, entra(d) { P.inv = Math.max(P.inv, d.inv ?? .30); BRACOS.toca('esquiva', { lado: d.lado, frente: d.frente, mix: .05 }); SOM.toca('esquiva'); }, quadro(dt) { const D = P.ed.dur ?? .34, k = Math.min(1, P.et / D), v = (P.ed.v ?? 11.5) * (1 - k) ** .8; P.x += P.ed.x * v * dt; P.z += P.ed.z * v * dt; if (P.et >= D) J.muda('livre'); } },
  come: { vel: .42, entra() { BRACOS.toca('come', { dur: 1.1 }); }, quadro() { if (!P.ed.foi && P.et > .72) { P.ed.foi = true; J.S.paes--; P.vida = Math.min(P.vidaMax, P.vida + J.curaPao()); SOM.toca('morde'); J.emite('cura'); } if (P.et > 1.1) J.muda('livre'); } },
  ferido: { vel: .35, trava: true, entra(d) { BRACOS.toca('ferido', { dur: d.dur ?? .3, lado: d.lado, mix: .04 }); }, quadro() { if (P.et > (P.ed.dur ?? .3)) J.muda('livre'); } },
  tonto: { vel: .2, trava: true, entra(d) { BRACOS.toca('tonto', { dur: d.dur ?? 1, mix: .06 }); }, quadro() { if (P.et > (P.ed.dur ?? 1)) J.muda('livre'); } },
  morto: { vel: 0, trava: true, entra() { BRACOS.toca('morre', { mix: .1 }); } }
};
J.curaPao = () => 45;
const avanca = d => { let l = d; for (const e of J.inimigos) if (e.vivo) { const q = Math.hypot(e.x - P.x, e.z - P.z) - e.raio - .75; if (q < l && Math.abs(angd(Math.atan2(-(e.x - P.x), -(e.z - P.z)), P.yaw)) < .8) l = Math.max(0, q); } P.x -= Math.sin(P.yaw) * l; P.z -= Math.cos(P.yaw) * l; }; J.avanca = avanca;
/* varre: aplica um golpe do jogador aos inimigos no alcance. h = { dano, postura, alc (m), arco (meio ângulo em graus), quebra, costas, congela, empurra } */
J.varre = (h, ja, g = {}) => { let n = 0; for (const e of J.inimigos) { if (!e.vivo || ja.has(e) || e.intocavel) continue; const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz), larg = Math.asin(clamp(e.raio / Math.max(d, .01), 0, 1)), a = Math.max(0, Math.abs(angd(Math.atan2(-dx, -dz), P.yaw)) - larg); if (d - e.raio > h.alc || a > h.arco * G) continue; if (!J.vista(P.x, P.z, e.x, e.z) && d > 1.4) continue; ja.add(e); n++; const k = Math.min(d - e.raio * .7, h.alc) / Math.max(d, .01), ph = J.alt(e.x, e.z) + Math.min(e.altura * .78, 1.5) + P.pitch * .8; J.acerta(e, { ...h, dano: h.dano * P.forcaMul * (1 + .6 * (P.carga ?? 0)), postura: (h.postura ?? h.dano) * (1 + .5 * (P.carga ?? 0)), tipo: g.tipo ?? (g.leve ? 'leve' : 'pesado'), x: P.x + dx * k, z: P.z + dz * k, y: ph, dx, dz, golpe: g, jogador: true }); } if (n) { const c = h.congela ?? (g.leve ? .05 : .09); J.congela(c); J.treme(h.treme ?? (g.leve ? .22 : .5)); BRACOS.impacto(g.leve ? 1 : 1.8); J.emite('acertou', n, h, g); } if (g && !ja.has('q')) for (const o of [...J.quebraveis]) { const dx = o.x - P.x, dz = o.z - P.z, d = Math.hypot(dx, dz); if (d < h.alc + (o.r ?? 1) && Math.abs(angd(Math.atan2(-dx, -dz), P.yaw)) < 1) { ja.add('q'); J.quebra(o, g.tipo ?? (g.leve ? 'leve' : 'pesado')); BRACOS.impacto(1.4); J.congela(.05); } } return n; };
/* ------------------------------------------------------------ levar dano. Devolve 'ferido' | 'bloqueou' | 'esquivou' | 'ignorou' | 'aparou'
   i = { dano, de: inimigo, x, z origem, bloqueavel (padrão true), aparavel, empurra, guarda: custo de fôlego ao bloquear, nome, golpe }. J.filtros.fere pode alterar i ou devolver um resultado. */
J.filtros = { fere: [], acerta: [] };
J.fere = i => {
  if (P.est === 'morto' || J.modo !== 'jogo' || J.imortal) return 'ignorou'; const ox = i.x ?? i.de?.x ?? P.x, oz = i.z ?? i.de?.z ?? P.z, ang = Math.atan2(-(ox - P.x), -(oz - P.z)), lado = angd(ang, P.yaw); i.lado = lado; i.dano0 = i.dano;
  if (P.inv > 0) { J.emite('esquivou', i); return 'esquivou'; } for (const f of J.filtros.fere) { const r = f(i); if (r) return r; } if (i.dano <= 0) return 'ignorou';
  if (P.est === 'bloqueio' && i.bloqueavel !== false && Math.abs(lado) < 1.2) { gasta(i.guarda ?? i.dano * 1.05); const vaza = i.vaza ?? .12; P.vida -= i.dano * vaza; BRACOS.impacto(1.6, 'bloqueio'); SOM.toca('bloqueio'); J.treme(.45); const s = Math.sin(P.yaw), c = Math.cos(P.yaw); J.faisca(P.x - s * .8, P.y - .25, P.z - c * .8, 16, [1, .8, .4], { v: 3 }); empurrao(ox, oz, (i.empurra ?? 3) * .6); J.emite('bloqueou', i); if (P.vida <= 0) return J.morre(i), 'ferido'; if (P.fol <= 0) { UI.nota('Guarda quebrada'); SOM.toca('guarda_quebra'); J.muda('tonto', { dur: 1.05 }); } return 'bloqueou'; }
  P.vida -= i.dano; P.dor = 1; P.inv = .5; P.folT = Math.max(P.folT, .3); J.treme(Math.min(1.4, .5 + i.dano / 30)); SOM.toca('dor'); empurrao(ox, oz, i.empurra ?? 4.5); J.emite('ferido', i); if (P.vida <= 0) { J.morre(i); return 'ferido'; } const firme = P.est === 'golpe' && P.g.firme; if (!firme && P.est !== 'agarrado') J.muda('ferido', { dur: i.dano >= 24 ? .5 : .28, lado }); return 'ferido';
};
const empurrao = (x, z, f) => { const dx = P.x - x, dz = P.z - z, l = Math.hypot(dx, dz) || 1; P.vx += dx / l * f * 1.6; P.vz += dz / l * f * 1.6; }; J.empurrao = empurrao;
J.morre = i => { if (P.est === 'morto') return; P.vida = 0; J.S.mortes++; J.muda('morto'); J.modo = 'morto'; SOM.toca('morte'); J.lento(.35, 1.2); if (J.S.cobres > 0) J.S.perdidos = { zona: J.z.id, x: P.x, z: P.z, cobres: J.S.cobres }; J.S.cobres = 0; J.salva(); J.emite('morreu', i); UI.morreu(i); };
J.renasce = async () => { const a = J.S.altar, S = J.S; for (const z in S.mortos) for (const id in S.mortos[z]) if (S.mortos[z][id] !== 2) delete S.mortos[z][id]; S.paes = S.paesMax; J.recalcula(true); P.dor = 0; P.inv = 1; J.muda('livre'); await J.vaiPara(a?.zona ?? S.zona, a ? { x: a.x, z: a.z, yaw: a.yaw } : 'inicio'); };
J.on('entra', id => { const p = J.S.perdidos; if (!p || p.zona !== id) return; const o = J.item({ x: p.x, z: p.z, cor: [.95, .55, .2], texto: `Recuperar ${p.cobres} cobres`, f: () => { J.ganha(p.cobres); J.S.perdidos = null; UI.nota(`${p.cobres} cobres recuperados`); } }); o.id = undefined; });
/* ------------------------------------------------------------ ações */
const agenda = a => { P.fila = a; P.filaT = .3; };
J.on('aperta', a => {
  if (J.modo !== 'jogo' || P.est === 'morto') return; const f = forma();
  if (a === 'atk') { if (P.est === 'livre' || P.est === 'bloqueio') J.golpeia(proximoLeve()); else agenda('atk'); }
  if (a === 'pesado') { if (P.est === 'livre' || P.est === 'bloqueio') J.muda('carga'); else agenda('pesado'); }
  if (a === 'sec') { if (f.secundario === 'bloqueio') { if (P.est === 'livre') J.muda('bloqueio'); } else if (podeAgir()) J.secundarios[f.secundario]?.('aperta'); }
  if (a === 'esquiva') J.esquiva(); if (a === 'pao' && podeAgir() && J.S.paes > 0 && P.vida < P.vidaMax) J.muda('come'); if (a === 'agacha') P.agachado = !P.agachado; if (a === 'selo' && podeAgir()) J.usaSelo?.();
  const n = /^forma(\d)$/.exec(a); if (n && podeAgir()) J.trocaForma(+n[1] - 1);
});
J.on('solta', a => { if (a === 'sec' && forma().secundario !== 'bloqueio') J.secundarios[forma().secundario]?.('solta'); });
J.secundarios = {};                          // golpes.js: { brasa(acao), arremesso(acao) } com acao 'aperta' | 'solta'
J.formasTidas = () => Object.keys(FORMAS).filter(k => k === 'estabulo' || J.S.nos[FORMAS[k].no]); J.trocaForma = i => { const n = J.formasTidas()[i]; if (!n || n === J.S.forma) return; J.S.forma = n; P.combo = 0; BRACOS.troca(n); SOM.toca('troca'); J.muda('livre'); J.emite('forma', n); };
J.esquiva = () => { const pode = P.est === 'livre' || P.est === 'bloqueio' || P.est === 'carga' || P.est === 'come' || P.est === 'golpe' && (P.gt >= (P.g.esquivaEm ?? P.g.cancela) || P.gt < .12); if (!pode || P.fol < 6) return; let [x, z] = I.eixo(); if (Math.hypot(x, z) < .2) { x = 0; z = 1; } const l = Math.hypot(x, z), s = Math.sin(P.yaw), c = Math.cos(P.yaw); x /= l; z /= l; const o = { x: c * x + s * z, z: -s * x + c * z, lado: x, frente: -z, custo: 22 }; J.ajustaEsquiva?.(o); gasta(o.custo); P.agachado = false; J.muda('esquiva', o); };
/* ------------------------------------------------------------ quadro do jogador */
J.jogador = dt => {
  const P_ = P; J.S.tempo += dt; P.et += dt; P.inv -= dt; P.dor = Math.max(0, P.dor - dt * 1.6); P.filaT -= dt; P.comboT -= dt; if (P.est === 'livre' && P.comboT <= 0) P.combo = 0;
  if (P.est !== 'morto') { P.yaw -= I.dx * (P.est === 'golpe' ? .7 : 1); P.pitch = clamp(P.pitch - I.dy, -1.25, 1.25); } BRACOS.olhou(I.dx, I.dy); I.dx = I.dy = 0; const E = J.estados[P.est]; E.quadro?.(dt); if (J.modo !== 'jogo' && J.modo !== 'morto') return;
  const [mx, mz] = P.est === 'morto' ? [0, 0] : I.eixo(), s = Math.sin(P.yaw), c = Math.cos(P.yaw), corre = I.on.corre && P.est === 'livre' && mz < -.3 && P.fol > 1 && !P.agachado; P.correndo = corre && Math.hypot(P.vx, P.vz) > 3; if (corre && !J.paz) gasta(14 * dt); if (I.on.corre && P.agachado) P.agachado = false;
  const v = (corre ? J.paz ? 7 : 5.9 : P.agachado ? 1.9 : mz > .3 ? 3.2 : 3.9) * (P.ed.vel ?? P.g?.vel ?? E.vel ?? 1), k = 1 - Math.exp(-dt * 11); P.vx += ((c * mx + s * mz) * v - P.vx) * k; P.vz += ((-s * mx + c * mz) * v - P.vz) * k; const x0 = P.x, z0 = P.z; P.x += P.vx * dt; P.z += P.vz * dt;
  for (const e of J.inimigos) if (e.vivo && !e.intocavel && !e.atravessa) { const dx = P.x - e.x, dz = P.z - e.z, l = Math.hypot(dx, dz), m = e.raio + .42; if (l < m && l > .01 && !P.atravessa) { P.x += dx / l * (m - l); P.z += dz / l * (m - l); } } for (const n of J.npcs) { const dx = P.x - n.x, dz = P.z - n.z, l = Math.hypot(dx, dz), m = n.raio + .42; if (l < m && l > .01) { P.x += dx / l * (m - l); P.z += dz / l * (m - l); } } P.tocou = J.empurra(P, .42); if (Math.hypot(P.x - x0, P.z - z0) > .12 && J.cruzou(x0, z0, P.x, P.z)) { P.x = x0; P.z = z0; J.empurra(P, .42); if (J.cruzou(x0, z0, P.x, P.z)) { P.x = x0; P.z = z0; } }
  const vel = Math.hypot(P.vx, P.vz), ant = P.passo; P.passo += vel * dt * (corre ? 1.45 : 1.75); if (Math.floor(ant / PI) !== Math.floor(P.passo / PI) && vel > 1) SOM.toca(P.agachado ? 'passo_leve' : 'passo');
  if (P.folT > 0) P.folT -= dt; else if (P.est !== 'golpe') P.fol = Math.min(P.folMax, P.fol + (P.est === 'bloqueio' ? 13 : 36) * dt); P.agacha = lerp(P.agacha, P.agachado ? 1 : 0, 1 - Math.exp(-dt * 10));
  P.y = lerp(P.y, J.alt(P.x, P.z) + (P.est === 'morto' ? .38 : 1.52 - .55 * P.agacha), 1 - Math.exp(-dt * (P.est === 'morto' ? 4 : 13)));
};
}
