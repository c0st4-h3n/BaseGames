// As três peças do jogo. Todas nascem do mesmo leitmotiv ("Cinzalva": 1–5–4–3–1, salto de quinta e queda),
// que é nobre no Bastião (ré menor, 3/4), corrompido por um trítono no Bosque (mi frígio) e marcial no Chefe (dó menor).
// Cada peça: {bpm, bpb, tonic, space, strips, form(pass) → [seções], bar(E, sec, i, st)}.
// E(inst, midi, tempo, duração, força, opções) — opções: c = camada de combate; x = ornamento (cortado no modo leve);
// a/r = ataque/soltura em s; sl = portamento.
import { chord, melody, voiceLead, bassOf, ladder } from './theory.js';

const bars = (s) => s.trim().split(/\s*\|\s*/);
function section(name, chords, o = {}) {
  const ch = bars(chords); return { name, ch, n: ch.length, ...o, pad: voiceLead(ch, 53, 70, 3), hi: voiceLead(ch, 62, 79, 3), full: voiceLead(ch, 48, 69, 4) };
}

// ============================================================ BASTIÃO — "O Último Fogo Aceso"
const bA = 'Dm | Bb | F | C | Gm | Dm/F | Em7b5 | A | Dm | Bb | F | C | Bb | Gm | A7 | Dm';
const bB = 'F | C/E | Dm | Am/C | Bb | F/A | Gm7 | C | F | C/E | Dm | Am/C | Bb | Gm | Asus4 | A';
const bC = 'Dm | Dm/C | Bbmaj7 | Gm | Dm/A | Em7b5 | Asus4 | A7';
const mA = melody(`D4:1 A4:1.5 G4:.5 | F4:2 D4:1 | F4:1 C5:1.5 Bb4:.5 | G4:2 E4:1 | Bb4:1 D5:1.5 C5:.5 | A4:2 F4:1 | G4:1 Bb4:1.5 G4:.5 | A4:3
 | D4:1 A4:1.5 G4:.5 | F4:2 D4:1 | F4:1 C5:1.5 Bb4:.5 | G4:1 C5:1 E5:1 | F5:1.5 E5:.5 D5:1 | D5:1 Bb4:1 G4:1 | A4:1.5 G4:.5 E4:1 | D4:3`, 3);
const mB = melody(`A4:1 C5:2 | G4:2 A4:.5 Bb4:.5 | A4:1 D5:2 | E5:2 C5:1 | D5:1.5 C5:.5 Bb4:1 | C5:2 A4:1 | Bb4:1 A4:.5 G4:1.5 | G4:3
 | A4:1 C5:2 | G4:1 C5:1 E5:1 | F5:2 E5:.5 D5:.5 | E5:1 C5:2 | D5:1 F5:1.5 D5:.5 | Bb4:1 D5:1 G4:1 | A4:1 D5:2 | C#5:3`, 3);
const mCounter = melody(`F5:3 | D5:2 F5:1 | A5:2 F5:1 | E5:3 | D5:2 Bb4:1 | D5:3 | E5:2 D5:1 | C#5:3 | F5:2 E5:1 | D5:2 F5:1 | A5:2 F5:1 | G5:3 | Bb5:2 F5:1 | G5:2 D5:1 | E5:2 C#5:1 | D5:3`, 3);
const mBcello = melody(`F3:3 | E3:2 G3:1 | F3:2 A3:1 | C4:3 | Bb3:2 D4:1 | C4:3 | Bb3:2 D4:1 | E4:3 | F3:2 A3:1 | G3:3 | A3:2 D4:1 | C4:3 | Bb3:2 F3:1 | G3:2 Bb3:1 | D4:3 | C#4:2 E4:1`, 3);
const mCbell = melody(`D5:1 A5:2 | r:1 G5:1 F5:1 | D5:3 | r:1 Bb5:1 G5:1 | A5:3 | r:1 G5:1 Bb5:1 | A5:3 | r:1 G5:1 E5:1`, 3);
const B = {
  intro: section('intro', 'Dm | Dm/C | Bb | A7', { lead: 0 }),
  A: section('A', bA), B: section('B', bB), C: section('C', bC),
};
const HARP = [[0, 2, 3, 4, 3, 2], [0, 2, 4, 5, 4, 3], [0, 3, 2, 4, 3, 5], [0, -1, 2, 3, 4, -1]];

const bastion = {
  title: 'O Último Fogo Aceso', bpm: 80, bpb: 3, tonic: 62, space: 'stone',
  strips: {
    warm: { g: 0.11, send: 0.35, pan: 0, lp: 1800 }, strings: { g: 0.16, send: 0.4, pan: -0.15, lp: 5200 }, bass: { g: 0.36, send: 0.1, pan: 0, lp: 700 },
    harp: { g: 0.6, send: 0.32, pan: 0.28, lp: 9500 }, cello: { g: 0.58, send: 0.34, pan: -0.12, lp: 6800 }, flute: { g: 0.46, send: 0.42, pan: 0.2, lp: 6000 },
    oo: { g: 0.17, send: 0.6, pan: 0.05, lp: 3000 }, bell: { g: 0.24, send: 0.6, pan: 0.35, lp: 7000 }, toll: { g: 0.36, send: 0.6, pan: -0.3, lp: 2600 },
    drums: { g: 0.55, send: 0.25, pan: 0, lp: 6000 }, stac: { g: 0.42, send: 0.25, pan: -0.1, lp: 4500 },
  },
  form(pass) {
    const v = pass % 2; const f = [];
    if (pass === 0) f.push([B.intro, {}]);
    f.push([B.A, { lead: v ? 'flute' : 'cello', harp: v ? 2 : 0, str: v ? 1 : 0, drum: v }], [B.B, { lead: v ? 'strings8' : 'flute', harp: 1, str: 1, cel: 1, drum: 1 }], [B.C, { oo: 1, harp: 3, bell: 1 }],
      [B.A, { lead: 'cello', harp: 1, str: 1, counter: 1, oo: v, drum: 1 }], [B.B, { lead: v ? 'flute' : 'strings8', harp: v ? 0 : 2, str: 1, oo: 1, cel: v ? 0 : 1, drum: 1 }], [B.C, { oo: 1, harp: 3, bell: 1, soft: 1 }]);
    return f;
  },
  bar(E, s, i, o, r) {
    const c = chord(s.ch[i]), b = bassOf(c, 38), last = i === s.n - 1, first = i === 0; const arc = 0.88 + 0.16 * Math.sin(Math.PI * ((i % 8) + 0.5) / 8); // respiração da frase de 8 compassos
    // cama
    s.pad[i].forEach((m) => E('warm', m, 0, 3.1, 0.8 * arc, { a: 0.35, r: 0.9 }));
    E('bass', b - (b > 45 ? 12 : 0), 0, 2.9, (o.str ? 0.9 : 0.62) * arc, { a: 0.12, r: 0.5 });
    if (o.str) { s.pad[i].forEach((m, k) => E('strings', m + (k === 0 ? 0 : 0), 0, 3.05, 0.72 * arc, { a: 0.4, r: 0.8 })); if ((i >> 2) % 2) E('strings', s.hi[i][2], 0, 3.05, 0.42 * arc, { a: 0.6, r: 0.9, x: 1 }); }
    if (o.oo) s.hi[i].forEach((m, k) => E('oo', m - (k === 2 ? 12 : 0), 0, 3.1, 0.7 * arc, { a: 0.5, r: 1.1, x: k === 1 ? 1 : 0 }));
    // harpa
    const T = [b, ...ladder(c, b + 7, 6)], pt = HARP[o.harp ?? 0];
    if (s === B.intro) { [0, 2, 3, 4, 5, 6].forEach((k, n) => E('harp', T[k], n * 0.5, 2, 0.55 + n * 0.05)); if (first) { E('toll', 38, 0, 5, 0.9); } if (i % 2 === 0) { E('bell', i ? 82 - 8 : 81, 1, 3, 0.6); E('bell', i ? 77 - 8 + 1 : 77, 2, 3, 0.4); } if (last) E('cello', 57, 0, 2.9, 0.4, { a: 0.8, r: 0.5 }); return; }
    if (last && s === B.A) { [0, 2, 3, 4, 5].forEach((k, n) => E('harp', T[k], n * 0.33, 2, 0.62 - n * 0.05)); } else pt.forEach((k, n) => { if (k >= 0) E('harp', T[k], n * 0.5, 1.6, (n === 0 ? 0.72 : n === 3 ? 0.56 : 0.46) * arc * r.range(0.9, 1.08), n % 2 ? { x: 0 } : undefined); });
    // melodia
    const M = s === B.A ? mA : s === B.B ? mB : null;
    if (M && o.lead) for (const n of M[i]) {
      const v = (0.74 + 0.16 * (n.m - 62) / 15) * arc * (n.b === 0 ? 1.04 : 0.96); const long = n.d >= 2;
      if (o.lead === 'cello') E('cello', n.m, n.b, n.d * 1.02, v, { a: long ? 0.12 : 0.07, r: 0.22, sl: 1 });
      else if (o.lead === 'flute') E('flute', n.m + (s === B.A ? 12 : 12), n.b, n.d * 0.97, v, { a: 0.07, r: 0.18 });
      else { E('strings', n.m + 12, n.b, n.d, v * 0.72, { a: 0.1, r: 0.3 }); E('cello', n.m, n.b, n.d * 1.02, v * 0.9, { a: 0.09, r: 0.25, sl: 1 }); }
    }
    if (o.counter) for (const n of mCounter[i]) E('flute', n.m, n.b, n.d * 0.98, 0.5 * arc, { a: 0.16, r: 0.3 });
    if (o.cel && s === B.B) for (const n of mBcello[i]) E('cello', n.m, n.b, n.d, 0.5 * arc, { a: 0.18, r: 0.3 });
    if (o.bell && s === B.C) for (const n of mCbell[i]) E('bell', n.m, n.b, 3, (o.soft ? 0.5 : 0.7) * (n.b ? 0.85 : 1));
    if (first && s !== B.C) E('toll', 38, 0, 5, 0.5);
    if (last || i === 7) { const h = ladder(c, 74, 3); h.forEach((m, k) => E('bell', m, 1 + k * 0.5, 2, 0.34, { x: 1 })); }
    if (o.drum) { E('d:frame', 60, 0, 1, 0.62 * arc); E('d:tap', 60, 1, 1, 0.3); E('d:tap', 60, 2, 1, 0.36); if (i % 4 === 3) E('d:frame', 62, 2.5, 1, 0.4); }
    // combate (treino no pátio)
    for (let k = 0; k < 6; k++) E('stac', k % 3 === 0 ? b : k % 3 === 1 ? b + 12 : T[1], k * 0.5, 0.4, k % 2 ? 0.55 : 0.8, { c: 1 });
    E('d:taiko', 60, 0, 1, 0.75, { c: 1 }); E('d:tom', 60, 1.5, 1, 0.45, { c: 1 }); E('d:tom', 60, 2, 1, 0.6, { c: 1 }); if (i % 2) E('d:taiko', 62, 2.5, 1, 0.55, { c: 1 });
  },
};

// ============================================================ BOSQUE — "Onde a Névoa Lembra Nomes"
const F = {
  mist: section('mist', 'Em | Em | Fmaj7/E | Em | Ab/Eb | Ab/Eb | Em | Em'),
  lament: section('lament', 'Em | Cm/Eb | G/D | C#dim | Cmaj7 | Am6 | Bsus4 | B7b9'),
  lull: section('lull', 'Em | Bb/F | Em | C/E | Em | Bb/F | F#m7b5 | B7'),
};
// o tema do Bastião, corrompido: a quinta vira trítono (mi–si♭)
const fLull = melody(`E5:1 Bb5:1.5 A5:.5 G5:1 | F5:3 r:1 | E5:1 B5:1.5 A5:.5 G5:1 | E5:4 | E5:1 Bb5:1.5 A5:.5 B5:1 | D6:2 Bb5:2 | A5:1.5 G5:.5 F#5:1 E5:1 | D#5:4`, 4);
const fFlute = melody(`E5:3 F5:1 | Eb5:3 C5:1 | D5:2 B4:2 | C#5:3 E5:1 | B4:3 C5:1 | F#5:2 E5:2 | E5:3 F#5:1 | D#5:4`, 4);
const fMist = melody(`r:4 | B4:3 C5:1 | B4:4 | r:4 | C5:3 Eb5:1 | D5:.5 C5:3.5 | B4:4 | r:4`, 4);
const forest = {
  title: 'Onde a Névoa Lembra Nomes', bpm: 60, bpb: 4, tonic: 64, space: 'forest',
  strips: {
    warm: { g: 0.14, send: 0.35, pan: 0, lp: 900 }, glass: { g: 0.13, send: 0.7, pan: 0.3, lp: 5000 }, bass: { g: 0.5, send: 0.12, pan: 0, lp: 420 }, strings: { g: 0.16, send: 0.5, pan: -0.25, lp: 2300 },
    oo: { g: 0.15, send: 0.75, pan: 0.15, lp: 2200 }, flute: { g: 0.38, send: 0.65, pan: -0.3, lp: 4200 }, box: { g: 0.34, send: 0.6, pan: 0.4, lp: 6500 }, harp: { g: 0.5, send: 0.55, pan: 0.2, lp: 6000 }, cello: { g: 0.36, send: 0.5, pan: -0.1, lp: 2800 },
    toll: { g: 0.34, send: 0.8, pan: -0.5, lp: 1100 }, drums: { g: 0.52, send: 0.3, pan: 0, lp: 7000 }, stac: { g: 0.6, send: 0.22, pan: -0.05, lp: 4800 }, horn: { g: 0.26, send: 0.4, pan: 0.15, lp: 2600 }, timp: { g: 0.4, send: 0.3, pan: 0, lp: 3000 },
  },
  form(pass) { const a = [[F.mist, { fl: 1 }], [F.lament, { v: 0 }], [F.lull, {}], [F.mist, { fl: 1 }], [F.lament, { v: 1 }]], b = [[F.lull, { thin: 1 }], [F.mist, { fl: 1 }], [F.lament, { v: 1 }], [F.mist, { fl: 0 }], [F.lull, {}]]; return pass % 2 ? b : a; },
  bar(E, s, i, o, r) {
    const c = chord(s.ch[i]), root = 28 + ((c.bass - 4) % 12 + 12) % 12, rb = root > 33 ? root - 12 + 12 : root; const swell = 0.75 + 0.25 * Math.sin(Math.PI * ((i % 4) + 0.5) / 4);
    E('bass', 28, 0, 4.2, 0.55, { a: 1, r: 1.5 }); // pedal de mi: a floresta nunca sai do lugar
    if (s === F.mist) {
      s.pad[i].forEach((m, k) => E('warm', m - (k === 0 ? 12 : 0), 0, 4.2, 0.62 * swell, { a: 1.2, r: 1.8 }));
      if (i % 2 === 0) { E('glass', 76, 0.5, 5, 0.6 * swell, { a: 2.2, r: 2.5 }); E('glass', i % 4 ? 77 : 82, 2, 4, 0.42, { a: 2, r: 2.5, x: 1 }); } // segunda menor / trítono
      if (i === 4) s.hi[i].forEach((m) => E('oo', m - 12, 0, 7.5, 0.7, { a: 2.2, r: 2.5 }));
      if (o.fl) for (const n of fMist[i]) E('flute', n.m + 12 * (n.m < 60 ? 1 : 0), n.b, n.d, 0.66, { a: 0.18, r: 0.5, sl: 1 });
      if (i % 4 === 3) { const L = ladder(c, 52, 5); [0, 2, 4].forEach((k, n) => E('harp', L[k], 1 + n * 0.75 + r.range(-0.05, 0.05), 3, 0.5 - n * 0.08)); }
      if (i === 0) E('toll', 40, 0, 5, 0.6); if (i === 5) E('box', 88, 2.5, 3, 0.35, { x: 1 });
    } else if (s === F.lament) {
      s.full[i].forEach((m, k) => E(o.v && k > 1 ? 'oo' : 'strings', m, 0, 4.15, (k === 0 ? 0.8 : 0.66) * swell, { a: 0.9, r: 1.4 }));
      E('cello', bassOf(c, 40), 0, 4.1, 0.62 * swell, { a: 0.5, r: 0.8, sl: 1 });
      if (o.v || i > 3) for (const n of fFlute[i]) E('flute', n.m, n.b, n.d * 1, 0.7, { a: 0.14, r: 0.4, sl: 1 });
      const L = ladder(c, 57, 5); E('harp', L[(i * 2) % 3 + 1], 1.5, 3, 0.4); E('harp', L[(i * 2 + 1) % 3 + 2], 2.75, 3, 0.32, { x: 1 });
      if (i % 2) E('glass', L[4] + 12, 2, 3.5, 0.4, { a: 1.6, r: 2, x: 1 });
    } else {
      E('warm', s.pad[i][0] - 12, 0, 4.2, 0.6, { a: 1, r: 1.6 }); E('warm', s.pad[i][1], 0, 4.2, 0.42, { a: 1.2, r: 1.6 });
      for (const n of fLull[i]) { E('box', n.m, n.b + r.range(0, 0.035), 3, 0.72 * r.range(0.85, 1.05)); if (!o.thin && n.b === 0) E('box', n.m - 12, n.b + 0.02, 3, 0.34); }
      const L = ladder(c, 64, 3); E('box', L[0], 2.5, 2, 0.26, { x: 1 }); if (!o.thin && i % 2) E('oo', s.hi[i][1] - 12, 0, 4.2, 0.5, { a: 1.6, r: 2 });
      if (i === 7) E('strings', 76, 0, 4, 0.4, { a: 2.5, r: 1.5 }), E('strings', 77, 1, 3, 0.35, { a: 2, r: 1.5 });
    }
    if (i % 4 === 0 && r() < 0.6) { E('d:odaiko', 57, 0, 2, 0.26); E('d:odaiko', 57, 0.42, 2, 0.17); } // coração distante
    // ---- combate: semicolcheias graves, taikos em 3+3+2, metais nos acentos
    const lo = bassOf(c, 40), fifth = c.pcs.includes((c.bass + 7) % 12) ? 7 : 6, O = [0, 0, 12, 0, 0, fifth, 0, 12, 0, 0, 13, 0, 12, 0, fifth, 1], ac = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 0];
    for (let k = 0; k < 16; k++) E('stac', lo + O[k], k * 0.25, 0.22, ac[k] ? 0.92 : 0.52, { c: 1 });
    if (i % 2) for (let k = 0; k < 8; k++) E('stac', s.pad[i][k % 3] + 12 > 76 ? s.pad[i][k % 3] : s.pad[i][k % 3] + 12, k * 0.5, 0.3, 0.42, { c: 1, x: 1 });
    [0, 0.75, 1.5, 2, 2.75, 3.5].forEach((b, k) => E(k % 3 === 0 ? 'd:odaiko' : 'd:taiko', 60, b, 1, k % 3 === 0 ? 0.85 : 0.68, { c: 1 }));
    [0.5, 1.25, 2.5, 3.25].forEach((b) => E('d:tom', 60 + (b > 2 ? 2 : 0), b, 1, 0.42, { c: 1, x: 1 })); [1, 3].forEach((b) => E('d:rim', 60, b, 1, 0.34, { c: 1 }));
    if (i % 4 === 3) [3, 3.25, 3.5, 3.75].forEach((b, k) => E('d:taiko', 60 + k, b, 1, 0.5 + k * 0.1, { c: 1 }));
    if (i % 2 === 0) { E('horn', lo + 12, 0, 1.6, 0.8, { c: 1, a: 0.05, r: 0.4 }); E('horn', lo + 12 + fifth, 0, 1.6, 0.62, { c: 1, a: 0.05, r: 0.4 }); E('horn', lo + 13, 3, 0.9, 0.7, { c: 1, a: 0.04, r: 0.3 }); }
    E('timp', rb < 36 ? rb + 12 : rb, 0, 1, 0.75, { c: 1 });
  },
};

// ============================================================ CHEFE — "Morvak, o Colosso Oco"
const X = {
  dread: section('dread', 'Cm | Cm | Cm | Db/C'),
  A: section('A', 'Cm | Cm | Ab | Ab | Fm | Fm | G | G'),
  A2: section('A2', 'Cm | Ab | Eb/G | Bb | Fm | Cm/Eb | Db | G'),
  B: section('B', 'Fm | Cm/Eb | Db | Ab/C | Fm | Cm | Dm7b5 | G7'),
  brk: section('brk', 'Cm | F#dim/C | Cm | Db/C | Cm | F#dim/C | Ab | G7'),
};
const xA = melody(`C4:1 G4:2 F4:1 | Eb4:3 C4:1 | Eb4:1 C5:2 Bb4:1 | Ab4:4 | Ab4:1 C5:2 Bb4:1 | Ab4:2 F4:2 | G4:2 F4:1 D4:1 | G4:3 r:1`, 4);
const xA2 = melody(`C5:3 D5:1 | Eb5:2 C5:2 | Bb4:3 G4:1 | D5:2 F5:2 | F5:3 Eb5:1 | Eb5:2 C5:2 | Db5:3 F5:1 | D5:2 B4:2`, 4);
const xB = melody(`C5:1.5 Ab4:.5 F5:2 | Eb5:3 C5:1 | F5:1.5 Eb5:.5 Db5:2 | C5:4 | C5:1.5 Ab4:.5 F5:2 | G5:3 Eb5:1 | F5:1.5 D5:.5 Ab5:2 | G5:2 F5:1 D5:1`, 4);
const OST = [[0, 0, 7, 0, 0, 8, 7, 0], [0, 0, 12, 0, 0, 7, 3, 0], [0, 12, 0, 7, 0, 12, 0, 8]];
const boss = {
  title: 'Morvak, o Colosso Oco', bpm: 144, bpb: 4, tonic: 60, space: 'stone',
  strips: {
    bass: { g: 0.36, send: 0.08, pan: 0, lp: 650 }, stac: { g: 0.56, send: 0.2, pan: -0.12, lp: 5200 }, strings: { g: 0.24, send: 0.35, pan: -0.2, lp: 4500 }, horn: { g: 0.33, send: 0.38, pan: 0.15, lp: 4000 }, choir: { g: 0.15, send: 0.5, pan: 0, lp: 5000 },
    timp: { g: 0.38, send: 0.28, pan: 0.05, lp: 3500 }, drums: { g: 0.47, send: 0.22, pan: 0, lp: 9000 }, warm: { g: 0.13, send: 0.3, pan: 0, lp: 1000 }, toll: { g: 0.36, send: 0.5, pan: -0.2, lp: 2500 }, bell: { g: 0.2, send: 0.5, pan: 0.3, lp: 6000 },
  },
  form(pass) { const t = pass % 2 ? 2 : 0; const f = pass === 0 ? [[X.dread, { t }]] : []; f.push([X.A, { t, horn: 1 }], [X.A2, { t, choir: 1, horn: pass % 2 }], [X.B, { t, choir: 1, horn: 1, big: 1 }], [X.brk, { t, brk: 1 }], [X.A, { t, horn: 1, choir: 1, big: 1 }], [X.A2, { t, choir: 1, str: 1, big: 1 }]); return f; },
  bar(E0, s, i, o, r) {
    const E = (inst, m, b, d, v, q) => E0(inst, inst[0] === 'd' && inst[1] === ':' ? m : m + o.t, b, d, v, q);
    const c = chord(s.ch[i]), lo = bassOf(c, 36), maj = !c.minor, last = i === s.n - 1, soft = o.brk ? 0.72 : 1; const pick = OST[s === X.B ? 2 : s === X.A2 ? 1 : 0];
    // ostinato: colcheias com acento 3+3+2, grau adaptado ao acorde
    for (let k = 0; k < 8; k++) { let d = pick[k]; if (d === 3 && maj) d = 4; if (d === 8 && maj) d = 9; if (d === 7 && !c.pcs.includes((c.bass + 7) % 12)) d = c.pcs.includes((c.bass + 6) % 12) ? 6 : 8; const acc = k === 0 || k === 3 || k === 6; E('stac', lo + d, k * 0.5, 0.4, (acc ? 0.95 : 0.62) * soft); if (acc) E('stac', lo + 12 + d, k * 0.5, 0.4, 0.55 * soft, { x: 1 }); }
    E('bass', lo > 41 ? lo - 12 : lo, 0, 3.9, 0.85, { a: 0.05, r: 0.2 });
    const tm = lo >= 36 && lo <= 48 ? lo : lo - 12; E('timp', tm, 0, 1, 0.85 * soft); if (i % 2) { E('timp', tm, 2.5, 1, 0.5); E('timp', tm, 3, 1, 0.65); } if (last) for (let k = 0; k < 8; k++) E('timp', tm, 2 + k * 0.25, 0.3, 0.35 + k * 0.07);
    [0, 1.5, 3].forEach((b, k) => E('d:taiko', 58 + k, b, 1, (k ? 0.5 : 0.8) * soft));
    s.full[i].forEach((m, k) => { if (o.choir) { if (k) E('choir', m + (k === 3 ? 0 : 0), 0, 4, 0.72, { a: 0.09, r: 0.35 }); } else if (k < 3) E('warm', m, 0, 4, 0.7, { a: 0.3, r: 0.5 }); });
    if (s === X.dread) { if (i === 0) { E('toll', 36, 0, 5, 0.9); E('d:odaiko', 58, 0, 2, 0.9); } E('horn', 48, 0, 4, 0.5 + i * 0.12, { a: 0.6, r: 0.3 }); if (i === 3) { E('horn', 49, 0, 4, 0.7, { a: 0.5, r: 0.2 }); E('d:swell', 60, 4 - 2.1 * 2.4, 2, 0.6); } }
    const lead = s === X.A ? xA : s === X.A2 ? xA2 : s === X.B ? xB : null;
    if (lead) for (const n of lead[i]) {
      const v = 0.85 * (n.b === 0 ? 1.05 : 0.97), up = s === X.A ? 0 : -12;
      if (o.horn) { E('horn', n.m + up, n.b, n.d * 0.95, v, { a: 0.045, r: 0.18 }); if (s === X.A) E('horn', n.m - 12, n.b, n.d * 0.95, v * 0.6, { a: 0.05, r: 0.18, x: 1 }); }
      if (o.choir && s !== X.A) E('choir', n.m, n.b, n.d, v, { a: 0.07, r: 0.25 }); if (o.choir && s === X.A) E('choir', n.m + 12, n.b, n.d, v * 0.7, { a: 0.07, r: 0.25 });
      if (o.big || o.str) E('strings', n.m + 12, n.b, n.d, v * 0.75, { a: 0.05, r: 0.2 });
    }
    if (o.big && !o.brk) s.hi[i].forEach((m) => { for (const b of [0, 1.5, 3]) E('strings', m, b, b === 3 ? 0.9 : 1.3, 0.4, { a: 0.02, r: 0.12, x: 1 }); });
    if (o.brk) { if (i % 2 === 0) { E('toll', 36, 0, 4, 0.6); E('choir', 60, 0, 7.6, 0.6, { a: 0.5, r: 0.6 }); E('choir', i % 4 ? 61 : 54, 4, 3.8, 0.6, { a: 0.4, r: 0.6 }); } if (i > 3) E('horn', 48 + (i - 4) * 2 - (i === 7 ? 0 : 0), 0, 3.8, 0.5 + 0.1 * (i - 4), { a: 0.2, r: 0.2 }); }
    if (last) E('d:swell', 60, 4 - 2.1 * 2.4, 2, 0.75); if (i === 0 && s !== X.dread) { E('d:crash', 60, 0, 3, 0.7); E('d:odaiko', 58, 0, 2, 0.95); }
    // ---- combate: bateria completa, cordas agudas em semicolcheias, metais curtos
    [0, 1.5, 3].forEach((b) => E('d:odaiko', 60, b, 1, b ? 0.72 : 0.95, { c: 1 })); [0.5, 1, 2, 2.5, 3.5].forEach((b, k) => E('d:tom', 60 + (k % 3), b, 1, 0.42 + 0.06 * k, { c: 1 })); [0.75, 1.75, 2.75, 3.75].forEach((b) => E('d:tom', 64, b, 0.5, 0.3, { c: 1, x: 1 }));
    [1, 3].forEach((b) => { E('d:rim', 58, b, 1, 0.5, { c: 1 }); E('d:taiko', 63, b, 1, 0.8, { c: 1 }); }); if (i % 2 === 0) E('d:anvil', 60, 2, 1, 0.36, { c: 1 });
    for (let k = 0; k < 8; k++) E('d:shaker', 60, k * 0.5, 0.2, k % 2 ? 0.5 : 0.32, { c: 1, x: 1 });
    const H = s.hi[i]; for (let k = 0; k < 16; k++) if (k % 4 !== 3 || !o.brk) E('stac', Math.min(78, H[[0, 1, 2, 1][k % 4]]), k * 0.25, 0.2, k % 4 === 0 ? 0.55 : 0.36, { c: 1, x: k % 2 });
    if (i % 4 === 0) E('d:crash', 62, 0, 2, 0.42, { c: 1 }); if (i % 2 === 1) { E('horn', lo + 12, 3, 0.4, 0.8, { c: 1, a: 0.02, r: 0.1 }); E('horn', lo + 12, 3.5, 0.45, 0.9, { c: 1, a: 0.02, r: 0.12 }); }
  },
};

export const PIECES = { bastion, forest, boss };
export const MELODIES = { mA: [mA, bA], mB: [mB, bB], mCounter: [mCounter, bA], mBcello: [mBcello, bB], mCbell: [mCbell, bC], fLull: [fLull, F.lull.ch.join('|')], fFlute: [fFlute, F.lament.ch.join('|')], fMist: [fMist, F.mist.ch.join('|')], xA: [xA, X.A.ch.join('|')], xA2: [xA2, X.A2.ch.join('|')], xB: [xB, X.B.ch.join('|')] };

// ============================================================ VINHETAS (tempo em segundos; tônica do clima atual)
const MAJ = [0, 2, 4, 7, 9];
export const STINGERS = {
  levelup: { len: 4.2, duck: 0.12, hold: 3, play(E, k) {
    for (let n = 0; n < 11; n++) E('harp', k - 12 + MAJ[n % 5] + 12 * Math.floor(n / 5), n * 0.042, 1.2, 0.45 + n * 0.035);
    const seq = [[0.46, 0.38, -4, [0, 4, 7]], [0.86, 0.38, -2, [0, 4, 7]], [1.26, 2.2, 0, [0, 4, 7]]];
    for (const [t, d, off, iv] of seq) { const big = d > 1; iv.forEach((q, j) => { E('horn', k - 12 + off + q, t, d, big ? 0.95 : 0.8, { a: 0.03, r: big ? 0.9 : 0.12 }); E('strings', k + off + q, t, d, 0.8, { a: 0.05, r: big ? 1 : 0.15 }); if (big) E('choir', k + q, t, d, 0.8, { a: 0.12, r: 1.1 }); }); E('bass', k - 24 + off, t, d, 1, { a: 0.02, r: big ? 0.8 : 0.1 }); E('timp', k - 24 + off, t, 1, 0.9); }
    E('d:crash', 60, 1.26, 3, 0.7); E('d:odaiko', 60, 1.26, 2, 0.8); [0, 4, 7, 12, 16, 19].forEach((q, n) => E('bell', k + 12 + q, 1.3 + n * 0.11, 2, 0.6 - n * 0.05)); } },
  quest: { len: 3.2, duck: 0.35, hold: 1.8, play(E, k) {
    [[0, -7, [0, 4, 7]], [0.42, -5, [0, 4, 7]], [0.84, 0, [0, 4, 7]]].forEach(([t, off, iv], n) => { iv.forEach((q) => E('strings', k + off + q, t, n === 2 ? 1.4 : 0.44, 0.75, { a: 0.06, r: n === 2 ? 1 : 0.2 })); E('bass', k - 24 + off + (off < -4 ? 12 : 0), t, n === 2 ? 1.3 : 0.4, 0.8, { a: 0.03, r: 0.5 }); iv.forEach((q, j) => E('harp', k + off + q, t + j * 0.05, 1.5, 0.75)); });
    [[0, 9], [0.42, 11], [0.84, 12], [1.02, 16], [1.2, 19], [1.38, 24]].forEach(([t, q]) => E('bell', k + q, t, 2, 0.6)); E('d:frame', 60, 0.84, 1, 0.8); } },
  death: { len: 6.5, duck: 0.05, hold: 5, play(E, k) {
    E('toll', 38, 0, 5, 1); E('d:odaiko', 56, 0, 2, 1); E('bass', k - 24, 0, 4.6, 1, { a: 0.05, r: 1.6 });
    [[0.35, 12, 3], [1.35, 10, 2], [2.35, 8, 0], [3.35, 7, -1]].forEach(([t, q, h], n) => { E('cello', k + q, t, n === 3 ? 1.8 : 1.05, 0.85 - n * 0.1, { a: 0.1, r: n === 3 ? 1.5 : 0.25, sl: 1 }); E('oo', k + h, t, n === 3 ? 1.8 : 1.05, 0.8, { a: 0.2, r: 1 }); E('strings', k + h - 5, t, n === 3 ? 1.8 : 1.05, 0.7, { a: 0.2, r: 1 }); });
    E('toll', 38, 3.35, 5, 0.6); } },
  victory: { len: 10.5, duck: 0.03, hold: 9, play(E, k) {
    const q = 0.5, chords = [[0, 0, 3, [0, 4, 7]], [3, -5, 3, [0, 4, 7]], [6, -4, 1.5, [0, 4, 7]], [7.5, -2, 1.5, [0, 4, 7]], [9, 0, 6, [0, 4, 7, 12]]];
    [[0, 0, 1], [1, 7, 1.5], [2.5, 5, 0.5], [3, 4, 2], [5, 2, 1], [6, 8, 1.5], [7.5, 10, 1], [8.5, 11, 0.5], [9, 12, 6]].forEach(([b, m, d]) => { E('horn', k + m, b * q, d * q * 0.96, 0.95, { a: 0.03, r: d > 3 ? 1.2 : 0.15 }); E('strings', k + 12 + m, b * q, d * q, 0.85, { a: 0.05, r: d > 3 ? 1.4 : 0.2 }); if (b >= 6) E('choir', k + m, b * q, d * q, 0.9, { a: 0.08, r: d > 3 ? 1.5 : 0.2 }); });
    chords.forEach(([b, off, d, iv], n) => { iv.forEach((v) => { E('choir', k - 12 + off + v + (off < -3 ? 12 : 0), b * q, d * q, 0.75, { a: 0.1, r: n === 4 ? 1.6 : 0.25 }); E('horn', k - 12 + off + v, b * q, d * q, 0.55, { a: 0.05, r: n === 4 ? 1.4 : 0.2 }); }); E('bass', k - 24 + off + (off < -3 ? 12 : 0), b * q, d * q, 1, { a: 0.03, r: 0.4 }); E('timp', k - 24 + off, b * q, 1, 0.95); E('d:odaiko', 60, b * q, 1, 0.85); });
    for (let n = 0; n < 6; n++) E('timp', k - 26 + 2 - 2, (8 + n / 6) * q, 0.3, 0.4 + n * 0.08); E('d:crash', 60, 0, 3, 0.8); E('d:swell', 60, 9 * q - 2.1, 2, 0.7); E('d:crash', 60, 9 * q, 3, 1); E('toll', 38 + (k - 62), 9 * q, 5, 0.6);
    [0, 4, 7, 12, 16, 19, 24].forEach((v, n) => E('bell', k + 12 + v, 9 * q + 0.1 + n * 0.12, 2, 0.6)); } },
};
