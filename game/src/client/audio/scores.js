// As peças do jogo — direção "pesadelo lúcido": sacro, silencioso e errado.
// Todas nascem do mesmo leitmotiv ("Cinzalva": 1–5–4–3–1, salto de quinta e queda):
//   title   caixinha de música torta que canta o tema numa sala imensa, hesita e fica sem corda antes da última nota
//   bastion catedral vazia: ré menor, 3/4 lento; piano de feltro, órgão ao longe, coro em "u", violoncelo
//   forest  quase sem pulso: pedal de mi, vidro, notas sugadas, voz solitária com a quinta quebrada em trítono; combate = valsa macabra
//   boss    missa do sol negro: dó menor; pedal de órgão, cantochão em quintas paralelas, coro, tímpanos; no meio, o vazio
// Peça: {bpm, bpb, tonic, gain?, space, start, strips, form(pass) → [[seção, opções]...], tempo?(sec,i,o), bar(E, sec, i, o, r)}.
// E(inst, midi, tempo, duração, força, opções) — c = camada de combate; x = ornamento (cortado no perfil leve);
// a/r = ataque/soltura (s); sl = portamento; gl = glissando em semitons; end = o som TERMINA no tempo dado; h = humanização (s).
import { chord, melody, voiceLead, bassOf, ladder } from './theory.js';

const bars = (s) => s.trim().split(/\s*\|\s*/);
function section(name, chords, o = {}) { const ch = bars(chords); return { name, ch, n: ch.length, ...o, pad: voiceLead(ch, 53, 70, 3), hi: voiceLead(ch, 62, 79, 3), full: voiceLead(ch, 48, 69, 4) }; }

// ------------------------------------------------------------ tema
const chA1 = 'Dm | Bb | F | C | Gm | Dm/F | Em7b5 | A', chA2 = 'Dm | Bb | F | C | Bb | Gm | A7 | Dm';
const bB = 'F | C/E | Dm | Am/C | Bb | F/A | Gm7 | C | F | C/E | Dm | Am/C | Bb | Gm | Asus4 | A';
const mA1 = melody('D4:1 A4:1.5 G4:.5 | F4:2 D4:1 | F4:1 C5:1.5 Bb4:.5 | G4:2 E4:1 | Bb4:1 D5:1.5 C5:.5 | A4:2 F4:1 | G4:1 Bb4:1.5 G4:.5 | A4:3', 3);
const mA2 = melody('D4:1 A4:1.5 G4:.5 | F4:2 D4:1 | F4:1 C5:1.5 Bb4:.5 | G4:1 C5:1 E5:1 | F5:1.5 E5:.5 D5:1 | D5:1 Bb4:1 G4:1 | A4:1.5 G4:.5 E4:1 | D4:3', 3);
const mB = melody(`A4:1 C5:2 | G4:2 A4:.5 Bb4:.5 | A4:1 D5:2 | E5:2 C5:1 | D5:1.5 C5:.5 Bb4:1 | C5:2 A4:1 | Bb4:1 A4:.5 G4:1.5 | G4:3
 | A4:1 C5:2 | G4:1 C5:1 E5:1 | F5:2 E5:.5 D5:.5 | E5:1 C5:2 | D5:1 F5:1.5 D5:.5 | Bb4:1 D5:1 G4:1 | A4:1 D5:2 | C#5:3`, 3);
const mBcello = melody(`F3:3 | E3:2 G3:1 | F3:2 A3:1 | C4:3 | Bb3:2 D4:1 | C4:3 | Bb3:2 D4:1 | E4:3 | F3:2 A3:1 | G3:3 | A3:2 D4:1 | C4:3 | Bb3:2 F3:1 | G3:2 Bb3:1 | D4:3 | C#4:2 E4:1`, 3);

// ============================================================ TÍTULO — "O Olho que Sonha"
const bT = 'Dm | Gm/D | Eb/G | A7 | Dm | Bb | Eb | A7';
const T = {
  breath: section('sopro', 'Dm | Dm | Dm'), box: section('caixinha', chA1), hush: section('silêncio', 'Dm | Dm'), voice: section('voz', chA2),
  sun: section('sol negro', bT), wind: section('corda acabando', 'Dm | Dm | Dm | Dm | Dm'),
};
const mWind = melody('r:3 | D5:1 A5:1.5 G5:.5 | F5:2 D5:1 | D5:1 A5:1.5 G5:.5 | F5:2 E5:1', 3); // falta o ré final: a corda acaba antes
const mT = melody('A4:3 | Bb4:2 G4:1 | Bb4:2 Eb5:1 | C#5:3 | D5:2 F5:1 | F5:2 D5:1 | G5:2 Eb5:1 | E5:2 C#5:1', 3);
const title = {
  title: 'O Olho que Sonha', bpm: 62, bpb: 3, tonic: 62, gain: 1.8, space: 'cathedral', start: ['drone', 'box', 'toll'],
  strips: {
    drone: { g: 0.2, send: 0.12, pan: 0, lp: 900 }, box: { g: 0.42, send: 0.75, pan: 0.12, lp: 8000 }, toll: { g: 0.4, send: 0.8, pan: -0.25, lp: 1700 }, revpiano: { g: 0.3, send: 0.8, pan: 0.2, lp: 2600 }, piano: { g: 0.46, send: 0.7, pan: -0.15, lp: 4000 },
    oo: { g: 0.2, send: 0.8, pan: -0.05, lp: 2600 }, whisper: { g: 0.1, send: 0.7, pan: 0.3, lp: 7000 }, soprano: { g: 0.27, send: 0.8, pan: 0.05, lp: 4800 }, organ: { g: 0.15, send: 0.5, pan: 0, lp: 3200 }, choir: { g: 0.17, send: 0.7, pan: 0, lp: 4200 }, drums: { g: 0.4, send: 0.6, pan: 0, lp: 3000 },
  },
  form: () => [[T.breath, {}], [T.box, {}], [T.hush, {}], [T.voice, {}], [T.sun, {}], [T.wind, {}]],
  tempo(s, i) { return s === T.box ? [1, 1, 1, 1.07, 1, 1.05, 1.14, 1.35][i] : s === T.wind ? [1, 1.15, 1.35, 1.75, 2.5][i] : s === T.voice ? [1.05, 1.05, 1.05, 1.1, 1.05, 1.05, 1.12, 1.3][i] : s === T.sun && i === 7 ? 1.15 : 1; },
  bar(E, s, i, o, r) {
    const c = chord(s.ch[i]), b = bassOf(c, 38);
    if (s !== T.wind) E('drone', 26, 0, 3.4, s === T.sun ? 1 : 0.7, { a: 1.4, r: 2 });
    if (s === T.breath) { if (i === 0) E('toll', 38, 0, 6, 0.75); if (i === 1) E('whisper', 62, 0, 5, 0.6, { a: 2, r: 2.4 }); if (i === 2) E('revpiano', 62, 3, 1, 0.75, { end: 1 }); return; }
    if (s === T.box) {
      for (const n of mA1[i]) E('box', n.m + 12, n.b, 3, 0.8 * r.range(0.85, 1.05), { h: 0.022 });
      if (i % 2 === 0) E('box', b + 24, 0.02, 3, 0.42); else E('box', s.pad[i][1] + 12, 1.5, 3, 0.26);
      if (i === 3) E('box', 65, 2.6, 3, 0.2); if (i === 7) { E('box', 80, 1.6, 3, 0.42); E('revpiano', 57, 3, 1, 0.55, { end: 1 }); } // o lá responde como lá bemol
      return;
    }
    if (s === T.hush) { if (i === 0) { E('whisper', 57, 0, 4.4, 0.85, { a: 1.6, r: 2.6 }); E('toll', 37, 1, 6, 0.4); } else E('revpiano', 62, 3, 1, 0.7, { end: 1 }); return; }
    if (s === T.voice) {
      for (const n of mA2[i]) { E('soprano', n.m + 12, n.b, n.d * 1.02, 0.66 + 0.02 * (n.m - 62), { a: 0.18, r: 0.5, sl: 1 }); if (i % 2) E('box', n.m + 24, n.b + 1.02, 2, 0.2, { x: 1 }); }
      s.pad[i].forEach((m, k) => E('oo', m, 0, 3.2, (0.45 + i * 0.05) * (k ? 1 : 0.9), { a: 0.9, r: 1.4 })); E('piano', b, 0, 4, 0.62); E('piano', s.pad[i][2], 1.5 + r.range(0, 0.08), 3, 0.3); return;
    }
    if (s === T.sun) {
      const g = 0.5 + 0.5 * i / 7; s.full[i].forEach((m) => { E('organ', m, 0, 3.02, g, { a: 0.25, r: 0.35 }); E('choir', m, 0, 3.05, g * 0.9, { a: 0.6, r: 0.4 }); }); E('organ', b - 12 < 36 ? b : b - 12, 0, 3.02, g * 1.05, { a: 0.2, r: 0.4 });
      for (const n of mT[i]) E('soprano', n.m, n.b, n.d, 0.6 + 0.4 * g, { a: 0.15, r: 0.35, sl: 1 }); if (i % 4 === 0) { E('toll', 38, 0, 6, 0.85); E('d:odaiko', 55, 0, 2, 0.8); } if (i === 6) E('whisper', 62, 0, 6, 1, { a: 3, r: 0.08 }); return;
    }
    if (i === 0) { E('toll', 38, 0, 6, 0.5); return; } // silêncio depois do clarão
    for (const n of mWind[i]) E('box', n.m, n.b, 3, 0.66 - i * 0.09, { h: 0.03, gl: -0.12 * i * i }); if (i === 4) E('box', 63, 2.4, 3, 0.12, { gl: -3 });
  },
};

// ============================================================ BASTIÃO — "Catedral Vazia"
const B = {
  intro: section('nave', 'Dm | Dm | Bb/D | A7'), A1: section('lamento', chA1), A2: section('lamento-2', chA2), B: section('vitral', bB), C: section('sussurro', 'Dm | Dm/C | Bbmaj7 | Gm | Dm/A | Em7b5 | Eb/G | A7'), S: section('silêncio', 'Dm | Dm | Dm'),
};
const mCbox = melody('D5:1 A5:2 | r:3 | F5:1 D5:2 | r:3 | D5:1 Ab5:2 | r:3 | Bb5:1 G5:2 | r:2 E5:1', 3);
const bastion = {
  title: 'Catedral Vazia', bpm: 60, bpb: 3, tonic: 62, gain: 1.35, space: 'cathedral', start: ['drone', 'piano', 'toll', 'oo'],
  strips: {
    drone: { g: 0.18, send: 0.12, pan: 0, lp: 800 }, piano: { g: 0.62, send: 0.6, pan: -0.12, lp: 4600 }, revpiano: { g: 0.26, send: 0.8, pan: 0.3, lp: 2400 }, toll: { g: 0.36, send: 0.85, pan: -0.35, lp: 1500 }, oo: { g: 0.19, send: 0.75, pan: 0.05, lp: 2600 }, whisper: { g: 0.085, send: 0.7, pan: 0.35, lp: 6500 },
    organ: { g: 0.1, send: 0.75, pan: 0.1, lp: 1700 }, cello: { g: 0.5, send: 0.5, pan: -0.1, lp: 5200 }, soprano: { g: 0.25, send: 0.8, pan: 0.15, lp: 4600 }, strings: { g: 0.15, send: 0.5, pan: -0.2, lp: 3600 }, bass: { g: 0.3, send: 0.15, pan: 0, lp: 600 }, box: { g: 0.26, send: 0.85, pan: 0.45, lp: 7000 },
    drums: { g: 0.42, send: 0.45, pan: 0, lp: 4000 }, stac: { g: 0.36, send: 0.35, pan: -0.1, lp: 3800 },
  },
  form(pass) {
    const v = pass % 2; const f = pass === 0 ? [[B.intro, {}]] : [[B.S, {}]];
    f.push([B.A1, { lead: 'piano' }], [B.A2, { lead: v ? 'soprano' : 'piano', oo: 1 }], [B.S, { box: 1 }], [B.B, { lead: v ? 'cello' : 'soprano', oo: 1, str: 1, cel: !v }], [B.C, {}], [B.A1, { lead: 'cello', oo: 1, org: 1 }], [B.A2, { lead: 'cello', oo: 1, org: 1, str: 1, dbl: 1 }]);
    if (v) f.push([B.S, {}], [B.B, { lead: 'piano', cel: 1, oo: 1 }]); return f;
  },
  tempo(s, i) { return i === s.n - 1 ? 1.18 : i === s.n - 2 ? 1.07 : s === B.A1 && i === 3 ? 1.06 : 1; },
  bar(E, s, i, o, r) {
    const c = chord(s.ch[i]), b = bassOf(c, 38), first = i === 0, last = i === s.n - 1, arc = 0.84 + 0.2 * Math.sin(Math.PI * ((i % 8) + 0.5) / 8);
    E('drone', 26, 0, 3.4, s === B.S || s === B.intro ? 0.85 : 0.45, { a: 1.2, r: 2 });
    if (first) E('toll', 38, 0, 6, s === B.S ? 0.75 : 0.45);
    if (s === B.intro) { if (i === 1) E('revpiano', 57, 3, 1, 0.6, { end: 1 }); if (i > 1) s.pad[i].forEach((m) => E('oo', m, 0, 3.2, 0.45, { a: 1.3, r: 1.6 })); if (i === 2) { E('piano', 58, 0, 4, 0.5); E('piano', 65, 1, 4, 0.42); } if (last) { E('piano', 57, 0, 4, 0.5); E('piano', 61, 1, 4, 0.4); E('piano', 64, 2, 4, 0.36); } }
    else if (s === B.S) { if (o.box && i === 1) [[74, 0], [81, 1], [79, 2.6]].forEach(([m, t]) => E('box', m, t, 3, 0.42, { h: 0.04 })); if (i === 1 && !o.box) E('whisper', 62, 0, 4, 0.7, { a: 1.6, r: 2 }); if (last) E('revpiano', 62, 3, 1, 0.6, { end: 1 }); }
    else if (s === B.C) {
      s.pad[i].forEach((m, k) => E('whisper', m, 0, 3.1, 0.75 * arc, { a: 0.6, r: 1.2, x: k === 1 ? 1 : 0 })); s.pad[i].forEach((m) => E('oo', m, 0, 3.1, 0.5 * arc, { a: 1.1, r: 1.5 })); for (const n of mCbox[i]) E('box', n.m, n.b, 3, 0.62, { h: 0.03 }); E('bass', b, 0, 2.9, 0.6, { a: 0.4, r: 0.9 });
      if (i === 5) E('piano', 88, 1.5, 3, 0.25); if (i === 6) E('toll', 37, 0, 6, 0.4); // sino um semitom abaixo: a napolitana
    } else {
      const M = s === B.A1 ? mA1 : s === B.A2 ? mA2 : mB, L = ladder(c, b + 7, 5);
      // mão esquerda: um baixo e duas notas que chegam tarde
      const pv = (o.lead === 'piano' ? 0.62 : 0.48) * arc; E('piano', b - (b > 44 ? 12 : 0), 0, 4, pv); E('piano', L[1], 1 + r.range(0, 0.06), 3, pv * 0.6); if (i % 2 === 0 || s === B.B) E('piano', L[2], 2 + r.range(0, 0.06), 3, pv * 0.55);
      if (o.oo) s.pad[i].forEach((m, k) => E('oo', m, 0, 3.15, 0.58 * arc, { a: 0.7, r: 1.2, x: k === 1 && o.str ? 1 : 0 })); if (o.org) { E('organ', b, 0, 3.1, 0.7 * arc, { a: 0.5, r: 0.8 }); s.pad[i].forEach((m) => E('organ', m, 0, 3.1, 0.5 * arc, { a: 0.6, r: 0.8 })); }
      if (o.str) s.pad[i].forEach((m) => E('strings', m, 0, 3.05, 0.62 * arc, { a: 0.5, r: 0.9 })); if (o.str || o.org) E('bass', b, 0, 2.95, 0.7 * arc, { a: 0.2, r: 0.6 });
      for (const n of M[i]) {
        const v = (0.7 + 0.012 * (n.m - 62)) * arc * (n.b ? 0.95 : 1.03);
        if (o.lead === 'piano') { E('piano', n.m + 12, n.b, 4, v * 1.05, { h: 0.012 }); if (n.d >= 2) E('piano', n.m, n.b + 0.015, 4, v * 0.45); }
        else if (o.lead === 'cello') E('cello', n.m - (s === B.B ? 12 : 0), n.b, n.d * 1.03, v, { a: n.d >= 2 ? 0.16 : 0.09, r: 0.3, sl: 1 }); else E('soprano', n.m + (s === B.B ? 0 : 12), n.b, n.d * 1.02, v * 0.95, { a: 0.18, r: 0.5, sl: 1 });
        if (o.dbl) E('soprano', n.m + 12, n.b, n.d, v * 0.6, { a: 0.25, r: 0.5, sl: 1 });
      }
      if (o.cel && s === B.B) for (const n of mBcello[i]) E('cello', n.m, n.b, n.d * 1.02, 0.5 * arc, { a: 0.25, r: 0.4 });
      if ((i === 7 || last) && r() < 0.75) { const m = M[i][0].m + 12; E('box', m, 1.5, 3, 0.42); E('box', m + 1, 2.2, 3, 0.26); } // eco que erra por um semitom
      if (i === 11 || i === 3) E('revpiano', L[3], 3, 1, 0.3, { end: 1, x: 1 });
    }
    // treino no pátio: coração e cordas secas
    E('d:heart', 60, 0, 1, 0.8, { c: 1 }); E('d:heart', 60, 1.5, 1, 0.65, { c: 1 }); for (let k = 0; k < 6; k++) E('stac', k % 3 === 0 ? b : k % 3 === 1 ? b + 12 : b + 13 - (c.minor ? 1 : 0), k * 0.5, 0.4, k % 3 ? 0.42 : 0.75, { c: 1 }); E('d:taiko', 58, 0, 1, 0.6, { c: 1 }); if (i % 2) E('d:taiko', 60, 2.5, 1, 0.45, { c: 1 });
  },
};

// ============================================================ BOSQUE — "Jardim Morto"
const F = { still: section('imóvel', 'Em | Em | Ab/Eb | Em'), lure: section('chamado', 'Em | Cm/Eb | Em | Bb/F'), stuck: section('caixinha presa', 'Em | Em | Fmaj7/E | Em'), lament: section('procissão', 'Em | Cm/Eb | G/D | C#dim | Cmaj7 | B7b9'), none: section('nada', 'Em | Em') };
// o tema com a quinta quebrada (mi–si♭), cantado de longe
const fLure = melody('E5:.75 Bb5:1.75 A5:.5 r:1 | G5:1 Eb5:2 r:1 | E5:.75 B5:1.75 A5:.5 r:1 | F5:3 r:1', 4), fLam = melody('E4:1 B4:1.5 A4:.5 G4:1 | G4:2 Eb4:2 | D4:1 B4:1.5 A4:.5 G4:1 | G4:2 E4:2 | E4:1 G4:1 F#4:2 | F#4:2 D#4:2', 4);
const ODD = [64, 70, 71, 75, 76, 77, 82, 87, 59, 58]; // notas soltas: mi, si♭/si, mi♭, fá — sempre a um semitom do repouso
const forest = {
  title: 'Jardim Morto', bpm: 40, bpb: 4, tonic: 64, gain: 1.25, space: 'void', start: ['drone', 'glass', 'piano'],
  strips: {
    drone: { g: 0.26, send: 0.1, pan: 0, lp: 700 }, glass: { g: 0.13, send: 0.8, pan: 0.35, lp: 4600 }, piano: { g: 0.56, send: 0.85, pan: -0.3, lp: 3600 }, revpiano: { g: 0.34, send: 0.8, pan: 0.35, lp: 2600 }, whisper: { g: 0.12, send: 0.6, pan: -0.4, lp: 7000 }, soprano: { g: 0.2, send: 0.95, pan: 0.3, lp: 3000 }, oo: { g: 0.16, send: 0.85, pan: -0.15, lp: 1900 }, box: { g: 0.24, send: 0.85, pan: 0.5, lp: 6000 },
    toll: { g: 0.3, send: 0.95, pan: -0.55, lp: 1000 }, cello: { g: 0.4, send: 0.6, pan: -0.1, lp: 3000 }, warm: { g: 0.15, send: 0.4, pan: 0, lp: 800 }, drums: { g: 0.5, send: 0.3, pan: 0, lp: 6000 }, stac: { g: 0.56, send: 0.28, pan: -0.05, lp: 4600 }, organ: { g: 0.13, send: 0.4, pan: 0.1, lp: 2600 }, timp: { g: 0.38, send: 0.35, pan: 0, lp: 2600 },
  },
  form(pass) { const a = [[F.still, {}], [F.lure, {}], [F.none, {}], [F.stuck, {}], [F.lament, {}]], b = [[F.stuck, { far: 1 }], [F.still, {}], [F.lament, {}], [F.none, {}], [F.lure, { oo: 1 }]], c = [[F.none, {}], [F.lure, { oo: 1 }], [F.still, {}], [F.lament, {}], [F.stuck, {}]]; return [a, b, c][pass % 3]; },
  tempo(s, i) { return s === F.lure ? 1.12 : s === F.stuck ? [1, 1, 1.08, 1.25][i] : 1; },
  bar(E, s, i, o, r) {
    const c = chord(s.ch[i]), far = (m, t, v) => E('piano', m, t, 4, v, { h: 0.08 });
    if (s !== F.none || i === 0) E('drone', 28, 0, 4.6, s === F.none ? 0.35 : 0.72, { a: 2.4, r: 3 });
    if (s === F.still) {
      E('glass', 76, r.range(0, 1), 3.4, 0.55, { a: 2.4, r: 3, gl: i % 2 ? -1 : 0 }); if (i % 2) E('glass', 77, 1.5, 2.8, 0.45, { a: 2, r: 3, gl: 1 }); // semitons que se cruzam escorregando
      const n = 1 + (r() * 2.4 | 0); for (let k = 0; k < n; k++) far(r.pick(ODD), r.range(0.2, 3.4), r.range(0.3, 0.6)); if (i === 2) { s.pad[i].forEach((m) => E('oo', m, 0, 5.2, 0.62, { a: 2.6, r: 3 })); E('toll', 39, 0, 6, 0.5); } if (r() < 0.6) E('revpiano', r.pick([59, 64, 70]), 4, 1, 0.55, { end: 1 });
    } else if (s === F.lure) {
      for (const n of fLure[i]) E('soprano', n.m, n.b, n.d, 0.72, { a: 0.35, r: 0.9, sl: 1, h: 0.05, gl: n.d > 2.5 ? -0.6 : 0 }); s.pad[i].forEach((m, k) => E(o.oo ? 'oo' : 'warm', m - (k ? 0 : 12), 0, 4.2, 0.5, { a: 1.6, r: 2.2 })); if (i % 2) far(r.pick([40, 41]), 3, 0.5); if (i === 3) E('whisper', 64, 0.5, 3.5, 0.9, { a: 2.2, r: 0.15 });
    } else if (s === F.stuck) { // três notas presas no mesmo dente do cilindro, cada vez mais devagar
      const v = o.far ? 0.4 : 0.62, seq = i < 3 ? [[76, 0], [82, 0.5], [81, 1.25], [76, 2], [82, 2.5], [81, 3.25]] : [[76, 0], [82, 0.8], [81, 2.1]]; seq.forEach(([m, t]) => E('box', m, t, 3, v * r.range(0.85, 1.05), { h: 0.02, gl: i === 3 ? -0.5 : 0 })); if (i === 2) E('glass', 65, 0, 4, 0.6, { a: 2, r: 3 }); if (i === 1) E('toll', 40, 2, 6, 0.4); if (i === 3) E('whisper', 57, 1, 4, 0.8, { a: 2.5, r: 2 });
    } else if (s === F.lament) {
      s.full[i].forEach((m, k) => { if (k < 3) E('oo', m, 0, 4.1, 0.6, { a: 1.1, r: 1.8 }); }); for (const n of fLam[i]) E('cello', n.m, n.b, n.d * 1.02, 0.62, { a: 0.3, r: 0.6, sl: 1 }); far(bassOf(c, 40), 0, 0.55); far(ladder(c, 71, 3)[i % 3], 2.5, 0.35); if (i % 3 === 0) E('toll', 40, 0, 6, 0.45); if (i === 5) E('glass', 84, 0, 4, 0.5, { a: 3, r: 2 });
    } else if (i === 1 && r() < 0.7) far(r.pick([88, 87]), 1.5, 0.3);
    if (s === F.none && i === 0) { E('d:heart', 60, 1, 1, 0.42); E('d:heart', 60, 2, 1, 0.34); E('d:heart', 60, 3, 1, 0.26); }
    // ---- combate: valsa macabra (cada tempo lento vale um compasso de 3 a 120)
    const lo = bassOf(c, 40), dim = c.pcs.includes((c.bass + 6) % 12) && !c.pcs.includes((c.bass + 7) % 12), q = 1 / 3, up = s.pad[i];
    for (let g = 0; g < 4; g++) {
      const root = lo + (g === 3 ? 1 : 0), W = { c: 1 }; E('stac', root, g, 0.3, 0.95, W); E('stac', root + 12, g, 0.3, 0.55, { c: 1, x: 1 });
      for (const k of [1, 2]) { E('stac', up[1] + (g === 3 ? 1 : 0), g + k * q, 0.25, 0.6, W); E('stac', up[2] + (g === 3 ? 1 : 0), g + k * q, 0.25, 0.55, { c: 1, x: 1 }); }
      if (g % 2) for (let k = 0; k < 6; k++) E('stac', root + 12 + [0, 1, 3, dim ? 6 : 7, 3, 1][k], g + k * q / 2, 0.15, 0.55, W); else E('stac', root + 7 - (dim ? 1 : 0), g + 2.5 * q, 0.15, 0.6, W);
      E('d:odaiko', g === 3 ? 58 : 60, g, 1, g ? 0.72 : 0.95, W); E('d:taiko', 60, g + q, 1, 0.45, W); E('d:taiko', 62, g + 2 * q, 1, 0.55, W); E('d:tom', 60, g + 2.5 * q, 1, 0.42, { c: 1, x: 1 }); if (g % 2) E('d:chain', 60, g + q, 1, 0.4, W); E('d:heart', 60, g + 0.02, 1, 0.5, W);
    }
    E('timp', lo - 4 < 36 ? lo : lo - 4 + 4, 0, 1, 0.8, { c: 1 }); if (i % 2 === 0) { [0, 12, 13].forEach((d) => E('organ', lo + d, 3, 0.85, 0.7, { c: 1, a: 0.03, r: 0.25 })); E('organ', lo + 12, 0, 1.2, 0.6, { c: 1, a: 0.03, r: 0.4 }); }
    [0, 1, 2, 3].forEach((g) => { if (g !== 1) E('cello', lo + 12 + [0, 0, 7 - (dim ? 1 : 0), 8][g], g, 0.9, 0.62, { c: 1, a: 0.05, r: 0.2, sl: 1 }); });
  },
};

// ============================================================ CHEFE — "Missa do Sol Negro"
const X = {
  introit: section('introito', 'Cm | Cm | Db/C | Cm'), dies: section('cantochão', 'Cm | Cm | Cm | Cm | Cm | Cm | Cm | G'), A: section('tema', 'Cm | Cm | Ab | Ab | Fm | Fm | G | G'), B: section('sanctus', 'Fm | Cm/Eb | Db | Ab/C | Fm | Cm | Dm7b5 | G7'), hollow: section('oco', 'Cm | Cm | Cm | Db/C'), A2: section('coroação', 'Cm | Ab | Eb/G | Bb | Fm | Cm/Eb | Db | G'),
};
const xD = melody('Eb4:1 D4:1 Eb4:1 C4:1 | D4:1 Bb3:1 C4:2 | Eb4:1 Eb4:1 F4:1 Eb4:1 | D4:1 C4:1 Bb3:2 | C4:1 G4:2 F4:1 | Eb4:2 D4:1 C4:1 | Ab4:1 G4:1 F4:1 Eb4:1 | D4:2 B3:2', 4);
const xA = melody('C4:1 G4:2 F4:1 | Eb4:3 C4:1 | Eb4:1 C5:2 Bb4:1 | Ab4:4 | Ab4:1 C5:2 Bb4:1 | Ab4:2 F4:2 | G4:2 F4:1 D4:1 | G4:3 r:1', 4);
const xA2 = melody('C5:3 D5:1 | Eb5:2 C5:2 | Bb4:3 G4:1 | D5:2 F5:2 | F5:3 Eb5:1 | Eb5:2 C5:2 | Db5:3 F5:1 | D5:2 B4:2', 4);
const xB = melody('C5:1.5 Ab4:.5 F5:2 | Eb5:3 C5:1 | F5:1.5 Eb5:.5 Db5:2 | C5:4 | C5:1.5 Ab4:.5 F5:2 | G5:3 Eb5:1 | F5:1.5 D5:.5 Ab5:2 | G5:2 F5:1 D5:1', 4);
const xH = [[72, 0, 0], [79, 1, 0], [77, 3, 0], [75, 0, 1], [72, 2, 1], [72, 0, 2], [78, 1, 2], [77, 3, 2]]; // caixinha: a quinta já quebrada na segunda vez
const boss = {
  title: 'Missa do Sol Negro', bpm: 104, bpb: 4, tonic: 60, space: 'cathedral', start: ['organ', 'choir', 'timp', 'toll'],
  strips: {
    organ: { g: 0.17, send: 0.32, pan: 0, lp: 4200 }, choir: { g: 0.17, send: 0.5, pan: 0, lp: 5000 }, soprano: { g: 0.2, send: 0.5, pan: 0.1, lp: 5200 }, bass: { g: 0.34, send: 0.08, pan: 0, lp: 600 }, horn: { g: 0.28, send: 0.35, pan: 0.18, lp: 3800 }, strings: { g: 0.18, send: 0.35, pan: -0.2, lp: 4500 }, stac: { g: 0.55, send: 0.16, pan: -0.1, lp: 5000 },
    timp: { g: 0.42, send: 0.26, pan: 0.05, lp: 3200 }, drums: { g: 0.47, send: 0.2, pan: 0, lp: 9000 }, toll: { g: 0.42, send: 0.6, pan: -0.2, lp: 2200 }, drone: { g: 0.3, send: 0.1, pan: 0, lp: 700 }, box: { g: 0.3, send: 0.85, pan: 0.3, lp: 7000 }, whisper: { g: 0.11, send: 0.6, pan: -0.3, lp: 7000 },
  },
  form(pass) { const t = pass % 2 ? 1 : 0; const f = pass === 0 ? [[X.introit, { t }]] : []; f.push([X.dies, { t, low: 1 }], [X.A, { t }], [X.B, { t }], [X.hollow, { t }], [X.dies, { t, big: 1 }], [X.A2, { t, big: 1 }]); return f; },
  bar(E0, s, i, o, r) {
    const E = (inst, m, b, d, v, q) => E0(inst, inst[1] === ':' ? m : m + o.t, b, d, v, q); const c = chord(s.ch[i]), lo = bassOf(c, 36), maj = !c.minor, last = i === s.n - 1, first = i === 0;
    if (s === X.hollow) { // o vazio dentro do colosso
      E('drone', 24, 0, 4.4, 0.9, { a: 0.6, r: 1.2 }); E('d:heart', 58, 0, 1, 0.85); E('d:heart', 58, 2, 1, 0.7); for (const [m, b, k] of xH) if (k === i) E('box', m, b, 3, 0.75, { h: 0.02 }); if (first) E('toll', 36, 0, 6, 0.8); if (i === 1) E('whisper', 60, 0, 9, 1, { a: 3.5, r: 0.1 }); if (last) { E('d:swell', 58, 4, 2, 0.85, { end: 1 }); for (let k = 0; k < 8; k++) E('timp', 36, 2 + k * 0.25, 0.3, 0.3 + k * 0.08); }
    } else {
      E('bass', lo > 41 ? lo - 12 : lo, 0, 3.95, 0.9, { a: 0.05, r: 0.25 });
      if (s === X.introit) { E('organ', 36, 0, 4.05, 0.9, { a: 0.4, r: 0.4 }); s.full[i].forEach((m) => { E('organ', m, 0, 4.05, 0.45 + i * 0.13, { a: 0.8, r: 0.4 }); if (i > 1) E('choir', m, 0, 4, 0.4 + i * 0.12, { a: 1, r: 0.6 }); }); if (i % 2 === 0) { E('toll', 36, 0, 6, 0.9); E('d:odaiko', 56, 0, 2, 0.9); } }
      else if (s === X.dies) { // cantochão em quintas paralelas sobre pedal
        for (const n of xD[i]) { const v = n.b ? 0.84 : 0.95; E('choir', n.m, n.b, n.d * 0.96, v, { a: 0.05, r: 0.22 }); E('choir', n.m - 5 < 45 ? n.m + 7 : n.m - 5, n.b, n.d * 0.96, v * 0.8, { a: 0.05, r: 0.22 }); E('organ', n.m - 12 < 36 ? n.m : n.m - 12, n.b, n.d * 0.97, 0.8, { a: 0.03, r: 0.12 }); if (o.big) { E('choir', n.m + 12, n.b, n.d * 0.96, v * 0.8, { a: 0.05, r: 0.25 }); E('horn', n.m, n.b, n.d * 0.95, v * 0.8, { a: 0.04, r: 0.15 }); } }
        E('organ', 36, 0, 4.02, 0.8, { a: 0.05, r: 0.15 }); E('organ', 43, 0, 4.02, 0.5, { a: 0.05, r: 0.15 });
      } else {
        const lead = s === X.A ? xA : s === X.A2 ? xA2 : xB; s.full[i].forEach((m, k) => { E('organ', m, 0, 4.02, 0.62, { a: 0.04, r: 0.15 }); if (s !== X.A || i > 3) E('choir', m, 0, 4, 0.66, { a: 0.1, r: 0.35, x: k === 1 ? 1 : 0 }); }); E('organ', lo, 0, 4.02, 0.85, { a: 0.04, r: 0.15 });
        for (const n of lead[i]) { const v = 0.9 * (n.b ? 0.96 : 1.05); if (s === X.A) { E('horn', n.m, n.b, n.d * 0.96, v, { a: 0.05, r: 0.2 }); E('horn', n.m - 12, n.b, n.d * 0.96, v * 0.6, { a: 0.05, r: 0.2, x: 1 }); E('choir', n.m + 12, n.b, n.d, v * 0.62, { a: 0.09, r: 0.3 }); } else { E('soprano', n.m, n.b, n.d * 1.01, v * 0.95, { a: 0.09, r: 0.3, sl: 1 }); E('choir', n.m, n.b, n.d, v * 0.85, { a: 0.07, r: 0.3 }); E('strings', n.m + (s === X.B ? 0 : 12), n.b, n.d, v * 0.7, { a: 0.06, r: 0.25 }); if (o.big) E('horn', n.m - 12, n.b, n.d * 0.96, v * 0.85, { a: 0.05, r: 0.2 }); } }
      }
      const tm = lo <= 48 ? lo : lo - 12; E('timp', tm, 0, 1, 0.95); E('d:odaiko', 58, 0, 2, 0.85); E('timp', tm, 2, 1, 0.6); if (i % 2) { E('timp', tm, 3, 1, 0.6); E('timp', tm, 3.5, 1, 0.75); } if (last) for (let k = 0; k < 8; k++) E('timp', tm, 2 + k * 0.25, 0.3, 0.35 + k * 0.07);
      if (first && s !== X.introit) { E('toll', 36, 0, 6, 0.8); E('d:crash', 58, 0, 3, 0.62); } if (last) E('d:swell', 60, 4, 2, 0.7, { end: 1 });
    }
    // ---- combate: marcha esmagadora 3+3+2, ostinato nos graves, corrente no contratempo
    const pick = [0, 0, 7, 0, 0, 8, 7, 1], fifth = c.pcs.includes((c.bass + 7) % 12) ? 7 : c.pcs.includes((c.bass + 6) % 12) ? 6 : 8, C = { c: 1 }, CX = { c: 1, x: 1 };
    for (let k = 0; k < 8; k++) { let d = pick[k]; if (d === 7) d = fifth; else if (d === 8 && maj) d = 9; const ac = k === 0 || k === 3 || k === 6; E('stac', lo + d, k * 0.5, 0.4, ac ? 1 : 0.66, C); E('stac', lo + d, k * 0.5 + 0.25, 0.2, 0.42, CX); if (ac) E('stac', lo + 12 + d, k * 0.5, 0.4, 0.62, C); }
    [0, 1.5, 3].forEach((b) => E('d:odaiko', 60, b, 1, b ? 0.78 : 1, C)); [0.5, 1, 2, 2.5, 3.5].forEach((b, k) => E('d:taiko', 60 + (k % 3), b, 1, 0.46 + 0.05 * k, C)); [1.75, 2.75, 3.25, 3.75].forEach((b) => E('d:tom', 62, b, 0.5, 0.42, CX)); [1, 3].forEach((b) => E('d:chain', 58, b, 1, 0.6, C)); if (i % 2 === 0) E('d:anvil', 56, 2, 1, 0.34, C);
    const H = s.hi[i]; if (s !== X.hollow) for (let k = 0; k < 8; k++) E('stac', Math.min(78, H[[2, 1, 0, 1][k % 4]]), k * 0.5 + 0.25, 0.2, 0.42, C); if (i % 4 === 0) E('d:crash', 62, 0, 2, 0.42, C); if (i % 2) { E('horn', lo + 12, 3, 0.45, 0.85, { c: 1, a: 0.02, r: 0.1 }); E('horn', lo + 13, 3.5, 0.45, 0.9, { c: 1, a: 0.02, r: 0.12 }); }
  },
};

export const PIECES = { title, bastion, forest, boss };
const j = (s) => s.ch.join('|');
export const MELODIES = { mA1: [mA1, chA1], mA2: [mA2, chA2], mB: [mB, bB], mBcello: [mBcello, bB], mT: [mT, bT], mCbox: [mCbox, j(B.C)], fLure: [fLure, j(F.lure)], fLam: [fLam, j(F.lament)], xA: [xA, j(X.A)], xA2: [xA2, j(X.A2)], xB: [xB, j(X.B)] };

// ============================================================ VINHETAS (tempo em s; k = tônica do clima atual)
export const STINGERS = {
  // epifania: do menor para um maior lídio — ouro demais, um pouco errado
  levelup: { need: ['choir', 'organ', 'bell', 'box', 'toll'], len: 5, duck: 0.08, hold: 3.6, play(E, k) {
    [0, 7, 12, 14, 18, 19, 24, 26].forEach((q, n) => E('box', k + 12 + q, n * 0.07, 1.5, 0.5 + n * 0.03));
    [[0, 0.62, [0, 3, 7]], [0.62, 0.55, [-4, 0, 3]], [1.17, 2.7, [0, 4, 7, 14]]].forEach(([t, d, iv], n) => { const big = n === 2; iv.forEach((q) => { E('choir', k + q, t, d, big ? 0.95 : 0.7, { a: big ? 0.08 : 0.12, r: big ? 1.6 : 0.2 }); E('organ', k + q, t, d, big ? 0.9 : 0.6, { a: 0.05, r: big ? 1 : 0.12 }); }); E('organ', k - 24 + iv[0] < 36 ? k - 12 + iv[0] : k - 24 + iv[0], t, d, 0.9, { a: 0.04, r: big ? 1 : 0.12 }); });
    E('d:crash', 58, 1.17, 3, 0.6); E('d:odaiko', 58, 1.17, 2, 0.95); E('toll', k - 24, 1.17, 6, 0.7); [12, 16, 18, 19, 24].forEach((q, n) => E('bell', k + q, 1.25 + n * 0.14, 2, 0.55)); } },
  quest: { need: ['oo', 'piano', 'bell', 'box'], len: 4.2, duck: 0.25, hold: 2.4, play(E, k) {
    [[0, [0, 3, 7]], [0.55, [-4, 0, 3]], [1.1, [0, 4, 7]]].forEach(([t, iv], n) => { iv.forEach((q, j2) => { E('piano', k + q, t + j2 * 0.03, 2, 0.66); E('oo', k + q, t, n === 2 ? 1.6 : 0.6, 0.85, { a: 0.12, r: n === 2 ? 1.6 : 0.35 }); }); E('piano', k - 24 + iv[0], t, 2, 0.7); }); [[0, 12], [0.55, 15], [1.1, 16], [1.4, 19], [1.7, 24]].forEach(([t, q]) => E('bell', k + q, t, 2, 0.5)); E('box', k + 30, 2.3, 2, 0.3); } },
  // o mundo se apaga: sino, voz caindo, nota sugada, silêncio
  death: { need: ['toll', 'soprano', 'oo', 'drone', 'revpiano'], len: 7.5, duck: 0, hold: 6, play(E, k) {
    E('toll', 38, 0, 6, 1); E('d:odaiko', 54, 0, 2, 1); E('drone', k - 36 < 24 ? k - 24 : k - 36, 0, 5, 1, { a: 0.2, r: 2 }); [[0.5, 12, 0.9], [1.4, 11, 0.9], [2.3, 8, 0.9], [3.2, 6, 1.9]].forEach(([t, q, d], n) => { E('soprano', k + q, t, d, 0.8 - n * 0.1, { a: 0.18, r: n === 3 ? 1.6 : 0.35, sl: 1, gl: n === 3 ? -1 : 0 }); E('oo', k + q - 9, t, d, 0.7, { a: 0.3, r: 1.2 }); }); E('revpiano', k - 5, 5.6, 1, 0.75, { end: 1 }); E('toll', 37, 5.62, 6, 0.6); } },
  victory: { need: ['organ', 'choir', 'horn', 'timp', 'toll', 'box'], len: 13, duck: 0, hold: 11.5, play(E, k) {
    const q = 0.6, ch = [[0, 0, 3, [0, 3, 7]], [3, -4, 3, [0, 4, 7]], [6, 1, 3, [0, 4, 7]], [9, 0, 6, [0, 4, 7, 12]]];
    [[0, 0, 1], [1, 7, 1.5], [2.5, 5, 0.5], [3, 3, 2], [5, 0, 1], [6, 8, 1.5], [7.5, 5, 1], [8.5, 1, 0.5], [9, 4, 6]].forEach(([b, m, d]) => { const l = d > 3; E('choir', k + 12 + m, b * q, d * q, 0.95, { a: 0.07, r: l ? 2 : 0.25 }); E('horn', k + m, b * q, d * q * 0.97, 0.95, { a: 0.04, r: l ? 1.4 : 0.15 }); });
    ch.forEach(([b, off, d, iv], n) => { iv.forEach((v) => { E('organ', k + off + v, b * q, d * q, 0.85, { a: 0.04, r: n === 3 ? 1.6 : 0.15 }); E('choir', k + off + v, b * q, d * q, 0.7, { a: 0.1, r: n === 3 ? 2 : 0.25 }); }); E('organ', k - 24 + off < 36 ? k - 12 + off : k - 24 + off, b * q, d * q, 1, { a: 0.03, r: n === 3 ? 1.6 : 0.15 }); E('timp', k - 24 + off + (off < 0 ? 12 : 0), b * q, 1, 0.95); E('d:odaiko', 58, b * q, 1, 0.9); });
    for (let n = 0; n < 8; n++) E('timp', k - 24, (8 + n / 8) * q, 0.3, 0.35 + n * 0.07); E('d:crash', 58, 9 * q, 3, 0.9); E('toll', k - 24, 9 * q, 6, 0.9); E('toll', k - 24, 0, 6, 0.7); [[12, 0], [19, 0.5], [17, 1.25], [16, 1.6], [13, 2.5]].forEach(([m, t]) => E('box', k + m, 10.2 + t, 3, 0.5)); } }, // a caixinha termina na nota errada
};

/** Tudo que uma peça toca (instrumentos + percussões), descoberto pela própria partitura. */
export function pieceNeeds(name) {
  const p = PIECES[name], base = new Set(p.start), cmb = new Set(); const r = () => 0.5; r.range = (a, b) => (a + b) / 2; r.bi = () => 0; r.pick = (a) => a[0];
  for (let pass = 0; pass < 3; pass++) for (const [s, o] of p.form(pass)) for (let i = 0; i < s.n; i++) p.bar((inst, m, b, d, v, q) => (q?.c ? cmb : base).add(inst), s, i, o, r);
  return { base: [...base], combat: [...cmb].filter((x) => !base.has(x)) };
}
