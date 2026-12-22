import { describe, expect, it } from 'vitest';
import { blinkAt, blocksFrom, faceFrames, faceLayer, lookAt, mouthAt, moveEdge, moveVoice, nodAngle, paintBlocks, runsOf, sanitizeFace, withNod, type Block, type Letter } from './face';
import { addLook, allIds, celShown, colorLook, drawLayer, duplicate, engineIds, sanitizeTree, stageOf, targetOf, type DrawLayer, type Tree } from './layers';
import { alignSpans, loudness, soundSpans, speechRange, textMouths, wordMouths } from './lipsync';
import { REST_POSE } from './rig';
import { polygonRuns, sketch } from './suggest';
import { frameCount } from './timeline';
import { trimTake, wavBytes, wavSamples } from './voice';
import { soundTrack } from './exporter';

const B = (...l: [number, number, Letter][]): Block<Letter>[] => l.map(([at, len, k]) => ({ at, len, k }));

describe('blocos da boca', () => {
  it('pinta um trecho cortando e juntando os vizinhos', () => {
    const l = B([0, 4, 'A'], [4, 4, 'O']);
    expect(paintBlocks(l, 2, 6, 'E')).toEqual(B([0, 2, 'A'], [2, 4, 'E'], [6, 2, 'O']));
    expect(paintBlocks(l, 2, 6, null)).toEqual(B([0, 2, 'A'], [6, 2, 'O']));
    expect(paintBlocks(l, 4, 8, 'A')).toEqual(B([0, 8, 'A']));
    expect(paintBlocks(B([0, 9, 'A']), 3, 5, 'M')).toEqual(B([0, 3, 'A'], [3, 2, 'M'], [5, 4, 'A']));
  });
  it('arrastar a ponta: o vizinho cede ou ganha o espaço', () => {
    const l = B([0, 4, 'A'], [4, 4, 'O']);
    expect(moveEdge(l, 0, 4, 'end', 6, 1)).toEqual({ list: B([0, 6, 'A'], [6, 2, 'O']), from: 0, to: 6 });
    expect(moveEdge(l, 0, 4, 'end', 2, 1).list).toEqual(B([0, 2, 'A'], [2, 6, 'O']));
    expect(moveEdge(l, 4, 8, 'start', 2, 1).list).toEqual(B([0, 2, 'A'], [2, 6, 'O']));
    expect(moveEdge(l, 4, 8, 'start', 99, 2)).toMatchObject({ from: 6, list: B([0, 6, 'A'], [6, 2, 'O']) });
    expect(moveEdge(l, 4, 8, 'end', 6, 1).list).toEqual(B([0, 4, 'A'], [4, 2, 'O']));
  });
  it('a 12 e a 24 fps é a mesma fala, e o M curto não some', () => {
    const face = faceLayer(1, { mouths: B([0, 3, 'A'], [3, 1, 'M'], [4, 4, 'O']) });
    expect([0, 1, 2, 3, 4].map((f) => mouthAt(face, f, 12)).join('')).toBe('AMOOX');
    expect([0, 1, 2, 3, 4, 7, 8].map((f) => mouthAt(face, f, 24)).join('')).toBe('AAAMOOX');
    expect(faceFrames(face, 12)).toBe(4);
    expect(faceFrames(face, 24)).toBe(8);
    expect(runsOf(5, (f) => mouthAt(face, f, 12))).toEqual([{ at: 0, len: 1, k: 'A' }, { at: 1, len: 1, k: 'M' }, { at: 2, len: 2, k: 'O' }, { at: 4, len: 1, k: 'X' }]);
  });
  it('mudar o começo da voz leva as bocas junto', () => {
    const face = faceLayer(1, { start: 2, mouths: B([2, 4, 'A'], [8, 2, 'O']) });
    expect(moveVoice(face, 6)).toMatchObject({ start: 6, mouths: B([6, 4, 'A'], [12, 2, 'O']) });
    expect(moveVoice(face, 0).mouths).toEqual(B([0, 4, 'A'], [6, 2, 'O']));
  });
});

describe('que desenho aparece', () => {
  const looks = (keys: string) => keys.split(' ').map((key, i) => ({ key: key as Letter, id: 100 + i }));
  const boca = drawLayer(1, 'Boca', { part: 'boca', looks: looks('A O feliz') });
  const olho = drawLayer(2, 'Olho', { part: 'olho-esq', looks: looks('feliz piscar').map((l) => ({ ...l, id: l.id + 100 })) });
  const face = faceLayer(9, { blink: false, mouths: B([0, 2, 'A'], [2, 2, 'U'], [4, 2, 'M']), moods: [{ at: 4, len: 8, k: 'feliz' }] });
  const tree: Tree = [face, boca, olho];
  const show = (n: DrawLayer, f: number) => celShown(n, f, stageOf(tree, 12))?.id;
  it('a boca pedida; se falta, a mais parecida; calado, a da expressão', () => {
    expect([0, 1, 2, 3].map((f) => show(boca, f))).toEqual([100, 101, 1, 102]);
    expect([0, 1, 2, 5, 6].map((f) => show(olho, f))).toEqual([2, 2, 200, 200, 2]);
    expect(frameCount(tree, 12)).toBe(6);
    expect(celShown(boca, 0, stageOf([{ ...face, visible: false }, boca], 12))?.id).toBe(1);
  });
  it('na etapa Rosto a camada em uso mostra só o desenho escolhido', () => {
    const at = (look: Letter | 'triste' | null, track: number) => stageOf(tree, 12, { look, track });
    expect(celShown(boca, 3, at('O', 1))?.look).toBe('O');
    expect(celShown(boca, 3, at('E', 1))).toBeNull();
    expect(celShown(boca, 3, at(null, 1))?.id).toBe(1);
    expect(celShown(olho, 3, at('triste', 1))?.id).toBe(2);
    expect(targetOf(tree, 1, false, 3, at('O', 1))).toMatchObject({ layer: 101, line: 101 });
  });
  it('piscar é de vez em quando e curto', () => {
    const on = Array.from({ length: 240 }, (_, f) => blinkAt(f, 24));
    expect(on.filter(Boolean)).toHaveLength(9);
    expect(lookAt(olho, on.indexOf(true), { face: faceLayer(9), fps: 24 })).toMatchObject({ key: 'piscar' });
  });
  it('desenhos a mais entram na conta das camadas, copiam e abrem de novo', () => {
    let t: Tree = [drawLayer(1, 'Boca', { part: 'boca' })];
    t = colorLook(addLook(t, 1, 'A', 5), 1, 'A', 6);
    expect(allIds(t).sort()).toEqual([1, 5, 6]);
    expect(engineIds(t[0])).toEqual([1, 5, 6]);
    expect(duplicate(t, 1, 10)?.copies).toEqual([[1, 10], [5, 11], [6, 12]]);
    expect(sanitizeTree(JSON.parse(JSON.stringify([...t, face])))).toMatchObject([{ looks: [{ key: 'A', id: 5, color: 6 }] }, { type: 'face', mouths: face.mouths }]);
    expect(sanitizeTree([{ ...t[0], looks: [{ key: 'A', id: 1 }] }])).toBeNull();
    expect(sanitizeFace(1, { mouths: [{ at: -1, len: 2, k: 'A' }, { at: 0, len: 2, k: 'Z' }, { at: 0, len: 2, k: 'U' }], voice: { key: 'v', dur: -1 } })).toMatchObject({ mouths: B([0, 2, 'U']) });
  });
});

describe('cabeça', () => {
  it('balança pouco, só com voz, e volta ao lugar', () => {
    const face = faceLayer(1, { voice: { key: 'v', name: 'v', dur: 4, loud: Array(96).fill(7) } });
    const a = Array.from({ length: 96 }, (_, f) => nodAngle(face, f, 24));
    expect(Math.max(...a.map(Math.abs))).toBeGreaterThan(0.02);
    expect(Math.max(...a.map(Math.abs))).toBeLessThan(0.06);
    expect(nodAngle(face, 200, 24)).toBe(0);
    expect(withNod(null, 'bipede', faceLayer(1), 3, 24)).toBeNull();
    expect(withNod(REST_POSE, 'bipede', face, 30, 24)?.rot.cabeca).toBeCloseTo(a[30]);
  });
});

describe('do texto e do som para as bocas', () => {
  it('lê o português', () => {
    const w = (s: string) => wordMouths(s).join('');
    expect(w('mamãe')).toBe('MAMAE');
    expect(w('fubá')).toBe('FUMA');
    expect(w('bolo')).toBe('MOLU');
    expect(w('você')).toBe('FOE');
    expect(w('que')).toBe('E');
    expect(w('alto')).toBe('AULU');
    expect(textMouths('Oi, tudo bem?').map((x) => [x.mouths.join(''), x.pause])).toEqual([['OE', true], ['LULU', false], ['ME', true]]);
    expect(textMouths('tenho 2').map((x) => x.mouths.join(''))).toEqual(['LELU', 'LOE']);
  });
  const rate = 48000;
  /** Um tom com volume `v` em cada trecho de `s` segundos. */
  const tone = (...parts: [number, number][]) => {
    const out: number[] = [];
    for (const [s, v] of parts) for (let i = 0; i < s * rate; i++) out.push(v * Math.sin(i / 20));
    return Float32Array.from(out);
  };
  const pcm = (x: Float32Array) => Int16Array.from(x, (v) => v * 32767);
  it('acha a fala no meio do silêncio e corta as pontas', () => {
    const x = tone([1, 0.0005], [1, 0.1], [1, 0.0005]);
    const r = speechRange(loudness(pcm(x), rate))!;
    expect(r.start).toBeCloseTo(0.88, 1);
    expect(r.end).toBeCloseTo(2.12, 1);
    const t = trimTake(x);
    expect(t.dur).toBeCloseTo(1.24, 1);
    expect(Math.max(...t.pcm.subarray(20000, 21000))).toBeGreaterThan(25000);
    expect(() => trimTake(tone([1, 0]))).toThrow('voz');
  });
  it('encaixa o texto na ordem, com silêncio nas pausas', () => {
    const loud = loudness(pcm(tone([0.3, 0.3], [0.4, 0.0003], [0.3, 0.3])), rate);
    const s = alignSpans('pá, pó', [], loud)!;
    expect(s.map((x) => x.mouth).filter((m, i, a) => m !== a[i - 1]).join('')).toBe('MAXMO');
    const gap = s.find((x) => x.mouth === 'X')!;
    expect(gap.start).toBeCloseTo(0.3, 1);
    expect(gap.end).toBeCloseTo(0.7, 1);
    expect(alignSpans('uma frase enorme que não cabe de jeito nenhum em um segundo de som gravado aqui nem se falar muito rápido mesmo', [], loud)).toBeNull();
  });
  it('sem texto usa o som; M e F ganham pelo menos um tique', () => {
    const loud = loudness(pcm(tone([1, 0.3])), rate);
    const spans = soundSpans([{ start: 0, end: 0.5, value: 'D' }, { start: 0.5, end: 0.54, value: 'A' }, { start: 0.54, end: 1, value: 'E' }], loud);
    const b = blocksFrom(spans, 4, 1);
    expect(b.map((x) => x.k).join('')).toBe('AMO');
    expect(b[0].at).toBe(4);
    expect(b[2].at + b[2].len).toBe(28);
  });
  it('WAV vai e volta, e a trilha do vídeo tem o tamanho do vídeo', () => {
    const p = Int16Array.of(1, -2, 32767, -32767);
    expect(wavSamples(wavBytes(p))).toEqual(p);
    expect(wavSamples(new Uint8Array(60))).toBeNull();
    const t = soundTrack({ pcm: Int16Array.of(16384, 16384, 16384), rate: 4, at: 0.5 }, 1);
    expect([...t]).toEqual([0, 0, 0.5, 0.5]);
  });
});

describe('sugestões', () => {
  const box = { x: 100, y: 100, w: 80, h: 10 };
  it('todas as bocas e expressões têm desenho no lugar da base', () => {
    for (const k of ['A', 'E', 'O', 'U', 'M', 'F', 'L', 'feliz', 'triste', 'bravo', 'surpreso'] as const) {
      const s = sketch(k, 'boca', box)!;
      const xs = s.lines.flat().map((p) => p.x);
      expect(Math.min(...xs)).toBeGreaterThan(90);
      expect(Math.max(...xs)).toBeLessThan(190);
    }
    for (const k of ['feliz', 'triste', 'bravo', 'surpreso', 'piscar'] as const) for (const p of s0(k)) expect(Number.isFinite(p.x + p.y)).toBe(true);
    expect(sketch('piscar', 'boca', box)).toBeNull();
  });
  const s0 = (k: 'feliz' | 'triste' | 'bravo' | 'surpreso' | 'piscar') => [...sketch(k, 'olho-esq', { x: 0, y: 0, w: 40, h: 50 })!.lines.flat(), ...sketch(k, 'olho-dir', { x: 0, y: 0, w: 40, h: 50 })!.lines.flat()];
  it('pinta um polígono em trechos de linha', () => {
    const sq = [{ x: 2, y: 1 }, { x: 5, y: 1 }, { x: 5, y: 3 }, { x: 2, y: 3 }];
    expect([...polygonRuns(sq, 10, 10)]).toEqual([1, 2, 5, 2, 2, 5]);
    expect([...polygonRuns(sq, 4, 2)]).toEqual([1, 2, 4]);
  });
});
