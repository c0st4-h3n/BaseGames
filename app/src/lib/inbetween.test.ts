import { describe, expect, it } from 'vitest';
import { assign, lengthOf, lineNear, planTween, readDrawing, setLink, steps, tweenAt, unsure, type TP, type TweenFrame } from './inbetween';
import type { Op } from './ops';
import { polygonRuns } from './suggest';

const W = 800;
const H = 600;
type XY = [number, number];
let seq = 0;
const PARAMS = [4, 0.9, 1, 0.3, 1, 0, 0, 0.12];
const dense = (pts: XY[], step = 6): XY[] =>
  pts.flatMap((p, i) => {
    if (!i) return [p];
    const a = pts[i - 1];
    const n = Math.max(1, Math.round(Math.hypot(p[0] - a[0], p[1] - a[1]) / step));
    return Array.from({ length: n }, (_, k): XY => [a[0] + ((p[0] - a[0]) * (k + 1)) / n, a[1] + ((p[1] - a[1]) * (k + 1)) / n]);
  });
const stroke = (pts: XY[], o: { color?: string; erase?: boolean; r?: number; wob?: number } = {}): Op => {
  const w = o.wob ?? 0;
  const points = Float32Array.from(dense(pts).flatMap(([x, y], i) => [x + w * Math.sin(i * 1.7), y + w * Math.cos(i * 2.3), 0.5]));
  return { kind: 'stroke', seq: seq++, brush: 'lapis', color: o.color ?? '#1a1a1a', erase: !!o.erase, params: [o.r ?? 4, ...PARAMS.slice(1)], points };
};
const fill = (poly: XY[], color: string): Op => ({ kind: 'fill', seq: seq++, color, runs: polygonRuns(poly.map(([x, y]) => ({ x, y })), W, H) });
const ring = (cx: number, cy: number, r: number, from = 0, dir = 1): XY[] => Array.from({ length: 41 }, (_, i) => [cx + r * Math.cos(from + (dir * i * Math.PI * 2) / 40), cy + r * Math.sin(from + (dir * i * Math.PI * 2) / 40)]);
const turn = (pts: XY[], [cx, cy]: XY, a: number): XY[] => pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]);
const plan = (a: Op[], b: Op[], links = [] as [string | null, string | null][], ca: Op[] = [], cb: Op[] = []) => planTween({ line: a, color: ca }, { line: b, color: cb }, W, H, links);
const mean = (p: TP[]) => ({ x: p.reduce((s, q) => s + q.x, 0) / p.length, y: p.reduce((s, q) => s + q.y, 0) / p.length });
const pairsOf = (t: { pairs: { a: string; b: string }[] }) => Object.fromEntries(t.pairs.map((p) => [p.a, p.b]));
const jump = (f: TweenFrame) => Math.max(...f.lines.map((l) => Math.max(...l.pts.slice(1).map((p, i) => Math.hypot(p.x - l.pts[i].x, p.y - l.pts[i].y)))));

describe('casar traços', () => {
  it('húngaro acha o menor custo', () => {
    expect(assign([[4, 1, 3], [2, 0, 5], [3, 2, 2]])).toEqual([1, 0, 2]);
    expect(assign([[1, 9], [9, 9], [9, 1]])).toEqual([0, -1, 1]);
  });

  it('acha o mesmo traço, desenhado de novo em outra ordem, sentido e lugar', () => {
    const body = ring(400, 350, 90);
    const head = ring(400, 200, 50);
    const arm: XY[] = [[470, 300], [600, 380]];
    const leg: XY[] = [[380, 440], [370, 560]];
    const a = [stroke(body), stroke(head), stroke(arm), stroke(leg)];
    const b = [stroke(ring(405, 352, 88, 2, -1), { wob: 1 }), stroke([[600, 240], [472, 302]], { wob: 1 }), stroke(ring(410, 203, 51, 1), { wob: 1 }), stroke([[382, 441], [360, 558]], { wob: 1 })];
    const t = plan(a, b);
    expect(pairsOf(t)).toEqual({ l0: 'l0', l1: 'l2', l2: 'l1', l3: 'l3' });
    expect(t.pairs.filter((p) => p.doubt)).toEqual([]);
  });

  it('marca dúvida quando dois pares servem, e a pessoa troca', () => {
    // Dois pontos iguais que andaram o mesmo tanto, um para o lugar do outro.
    const a = [stroke([[300, 300], [300, 340]]), stroke([[400, 300], [400, 340]])];
    const b = [stroke([[350, 200], [350, 240]]), stroke([[350, 400], [350, 440]])];
    const t = plan(a, b);
    expect(t.pairs.some((p) => p.doubt)).toBe(true);
    // Confirmar um responde pelo outro: a dúvida era só trocar os dois.
    expect(unsure(t.pairs, [])).toHaveLength(2);
    expect(unsure(t.pairs, [`${t.pairs[0].a}|${t.pairs[0].b}`])).toEqual([]);
    const l0 = pairsOf(t).l0;
    const other = l0 === 'l0' ? 'l1' : 'l0';
    const t2 = plan(a, b, setLink([], 'l0', other));
    expect(pairsOf(t2)).toEqual({ l0: other, l1: l0 });
    expect(t2.pairs.find((p) => p.a === 'l0')).toMatchObject({ fixed: true, doubt: false });
    const t3 = plan(a, b, setLink([], 'l0', null));
    expect(t3.loneA).toEqual(['l0']);
    expect(t3.pairs).toHaveLength(1);
  });

  it('a borracha parte o traço, e o apagado inteiro some', () => {
    const d = readDrawing([stroke([[100, 100], [500, 100]]), stroke([[100, 300], [130, 300]]), stroke([[300, 60], [300, 140]], { erase: true, r: 20 }), stroke([[90, 300], [140, 300]], { erase: true, r: 20 })], [], W, H);
    expect(d.lines).toHaveLength(2);
    expect(d.lines[0].pts.at(-1)!.x).toBeLessThan(290);
    expect(d.lines[1].pts[0].x).toBeGreaterThan(310);
  });

  it('um traço só de um lado e dois do outro: parte no lugar certo', () => {
    const a = [stroke([[200, 300], [300, 300], [400, 300]]), stroke(ring(150, 300, 40))];
    const b = [stroke([[200, 300], [300, 300]]), stroke([[302, 300], [302, 400]]), stroke(ring(150, 300, 40, 1))];
    const t = plan(a, b);
    expect(t.pairs).toHaveLength(3);
    expect(t.loneB).toEqual([]);
    expect(pairsOf(t)).toMatchObject({ 'l0/1': 'l0', 'l0/2': 'l1' });
    // O pedaço do antebraço continua preso no braço no meio do caminho.
    const f = tweenAt(t, 0.5);
    const [up, low] = [f.lines.find((l) => Math.abs(l.pts[0].x - 200) < 3)!, f.lines.find((l) => l.pts.some((p) => p.y > 340 && p.x > 300))!];
    expect(Math.min(...low.pts.map((p) => Math.hypot(p.x - up.pts.at(-1)!.x, p.y - up.pts.at(-1)!.y)))).toBeLessThan(6);
    expect(lengthOf(low.pts)).toBeGreaterThan(92);
  });
});

describe('desenhar o meio', () => {
  it('nas pontas é o próprio desenho', () => {
    const a = [stroke([[200, 200], [300, 260], [420, 220]])];
    const b = [stroke([[220, 400], [330, 380], [430, 460]])];
    const t = plan(a, b);
    expect(tweenAt(t, 0).lines[0].pts[0]).toMatchObject({ x: 200, y: 200 });
    expect(tweenAt(t, 1).lines[0].pts.at(-1)!.x).toBeCloseTo(430);
    // Bem perto das pontas também: nada pula.
    const near = tweenAt(t, 0.999).lines[0].pts;
    const end = tweenAt(t, 1).lines[0].pts;
    expect(Math.max(...near.map((p, i) => Math.hypot(p.x - end[i].x, p.y - end[i].y)))).toBeLessThan(2);
  });

  it('o braço que gira 100° faz arco: não encolhe e fica no ombro', () => {
    const arm: XY[] = [[300, 300], [500, 300]];
    const t = plan([stroke(arm)], [stroke(turn(arm, [300, 300], (-100 * Math.PI) / 180), { wob: 0.6 })]);
    for (const k of steps(4, 'igual')) {
      const p = tweenAt(t, k).lines[0].pts;
      expect(lengthOf(p)).toBeGreaterThan(194);
      expect(Math.hypot(p[0].x - 300, p[0].y - 300)).toBeLessThan(6);
      expect(Math.hypot(p.at(-1)!.x - 300, p.at(-1)!.y - 300)).toBeGreaterThan(192);
    }
    const a = steps(4, 'igual').map((k) => { const p = tweenAt(t, k).lines[0].pts.at(-1)!; return (Math.atan2(300 - p.y, p.x - 300) * 180) / Math.PI; });
    a.forEach((v, i) => expect(Math.abs(v - 20 * (i + 1))).toBeLessThan(3));
  });

  it('a mão redonda vai no arco do braço', () => {
    const arm: XY[] = [[300, 300], [480, 300]];
    const g = -Math.PI / 2;
    const t = plan([stroke(arm), stroke(ring(500, 300, 20))], [stroke(turn(arm, [300, 300], g)), stroke(turn(ring(500, 300, 20, 1), [300, 300], g))]);
    const c = mean(tweenAt(t, 0.5).lines[1].pts.slice(1));
    expect(Math.hypot(c.x - 300, c.y - 300)).toBeGreaterThan(192);
    expect(Math.abs(c.x - 300 - (300 - c.y))).toBeLessThan(10);
  });

  it('o cotovelo dobra sem achatar o antebraço', () => {
    const t = plan([stroke([[300, 300], [400, 300], [500, 300]])], [stroke([[300, 300], [400, 300], [400, 200]])]);
    const p = tweenAt(t, 0.5).lines[0].pts;
    expect(lengthOf(p)).toBeGreaterThan(194);
    const e = p.at(-1)!;
    const m = p[Math.round(p.length / 2)];
    // No meio do caminho o antebraço está a 45°.
    expect(Math.abs((Math.atan2(m.y - e.y, e.x - m.x) * 180) / Math.PI - 45)).toBeLessThan(6);
  });

  it('círculo começado em outro lugar continua círculo', () => {
    const t = plan([stroke(ring(300, 300, 60))], [stroke(ring(420, 260, 70, 2.4, -1))]);
    const p = tweenAt(t, 0.5).lines[0].pts;
    const c = mean(p.slice(1));
    expect(c.x).toBeCloseTo(360, -1);
    p.forEach((q) => expect(Math.abs(Math.hypot(q.x - c.x, q.y - c.y) - 65)).toBeLessThan(4));
    expect(Math.hypot(p[0].x - p.at(-1)!.x, p[0].y - p.at(-1)!.y)).toBeLessThan(2);
  });

  it('rabisco com voltas diferentes não dá nó nem dispara', () => {
    const scrib = (k: number, x: number): XY[] => Array.from({ length: 90 }, (_, i) => [x + i * 1.5 + 30 * Math.cos((i / 90) * k * 6.28), 300 + 30 * Math.sin((i / 90) * k * 6.28)]);
    const t = plan([stroke(scrib(5, 200))], [stroke(scrib(3, 260))]);
    for (const k of [0.25, 0.5, 0.75]) {
      const f = tweenAt(t, k);
      expect(jump(f)).toBeLessThan(20);
      f.lines[0].pts.forEach((p) => expect(p.x > 120 && p.x < 480 && p.y > 220 && p.y < 380).toBe(true));
    }
  });

  it('sem par: some e aparece no meio, indo junto com o vizinho', () => {
    const t = plan([stroke(ring(300, 300, 60)), stroke([[290, 240], [290, 180]], { color: '#d62d12' })], [stroke(ring(500, 300, 60))]);
    expect(t.loneA).toEqual(['l1']);
    expect(tweenAt(t, 0.4).lines).toHaveLength(2);
    expect(mean(tweenAt(t, 0.4).lines[1].pts).x).toBeCloseTo(370, -1);
    expect(tweenAt(t, 0.6).lines).toHaveLength(1);
  });

  it('a pintura vai junto, com a borda no lugar e a cor misturada', () => {
    const sq = (x: number, y: number): XY[] => [[x, y], [x + 100, y], [x + 100, y + 80], [x, y + 80]];
    const t = plan([stroke([...sq(200, 200), [200, 200]])], [stroke([...sq(400, 300), [400, 300]])], [], [fill(sq(200, 200), '#ff0000')], [fill(sq(400, 300), '#0000ff')]);
    const f = tweenAt(t, 0.5);
    expect(f.areas).toHaveLength(1);
    expect(f.areas[0].color).toBe('#800080');
    const xs = f.areas[0].poly.map((p) => p.x);
    const ys = f.areas[0].poly.map((p) => p.y);
    expect(Math.abs(Math.min(...xs) - 300) + Math.abs(Math.max(...xs) - 400)).toBeLessThan(6);
    expect(Math.abs(Math.min(...ys) - 250) + Math.abs(Math.max(...ys) - 330)).toBeLessThan(6);
  });

  it('girar o quadro duplicado com o Mover: gira de verdade', () => {
    const op = stroke([[300, 300], [500, 300]]);
    const g = Math.PI / 2;
    const m = [Math.cos(g), Math.sin(g), -Math.sin(g), Math.cos(g), 300 + 300, 300 - 300];
    const t = plan([op], [op, { kind: 'xform', seq: seq++, m }]);
    const p = tweenAt(t, 0.5).lines[0].pts;
    expect(p.at(-1)!.x).toBeCloseTo(300 + 200 * Math.SQRT1_2, -1);
    expect(p.at(-1)!.y).toBeCloseTo(300 + 200 * Math.SQRT1_2, -1);
    // O mesmo com pixels colados (parte separada com o Laço).
    const put: Op = { kind: 'put', seq: seq++, x: 300, y: 290, w: 200, h: 20, px: new Uint8Array(16000) };
    const s = tweenAt(plan([put], [put, { kind: 'xform', seq: seq++, m }]), 0.5).stamps[0];
    const end = [s.m[0] * 500 + s.m[2] * 300 + s.m[4], s.m[1] * 500 + s.m[3] * 300 + s.m[5]];
    expect(end[0]).toBeCloseTo(300 + 200 * Math.SQRT1_2, 0);
    expect(end[1]).toBeCloseTo(300 + 200 * Math.SQRT1_2, 0);
  });

  it('desenho parado fica parado, e quadro vazio não quebra', () => {
    const op = stroke(ring(300, 300, 60));
    const p = tweenAt(plan([op], [{ ...op }]), 0.5).lines[0].pts;
    p.forEach((q) => expect(Math.abs(Math.hypot(q.x - 300, q.y - 300) - 60)).toBeLessThan(1));
    expect(tweenAt(plan([], []), 0.5)).toEqual({ lines: [], areas: [], stamps: [] });
    expect(tweenAt(plan([op], []), 0.3).lines).toHaveLength(1);
    expect(tweenAt(plan([stroke([[50, 50]])], [stroke([[90, 50]])]), 0.5).lines[0].pts[0].x).toBeCloseTo(70, 0);
  });

  it('dá conta de um desenho com 150 traços', () => {
    const many = (dx: number) => Array.from({ length: 150 }, (_, i) => stroke([[60 + (i % 15) * 45 + dx, 60 + Math.floor(i / 15) * 50], [80 + (i % 15) * 45 + dx, 70 + Math.floor(i / 15) * 50 + (i % 3) * 8]]));
    const t0 = performance.now();
    const t = plan(many(0), many(14));
    expect(t.pairs.filter((p) => p.a === p.b).length).toBeGreaterThan(145);
    expect(performance.now() - t0).toBeLessThan(4000);
  });

  it('contorno fechado à mão (com sobra ou folga, começando em outro ponto) não encolhe no meio', () => {
    const hand = (cx: number, from: number, over: number, k: number): XY[] =>
      Array.from({ length: 36 }, (_, i): XY => {
        const a = from + (i / 35) * Math.PI * 2 * (1 + over);
        return [cx + (90 + k * i * 0.2) * Math.cos(a) + k * Math.sin(i * 1.3), 300 + 130 * Math.sin(a) + k * Math.cos(i * 1.7)];
      });
    for (const [o1, o2, s] of [[0.04, 0.05, 0], [0.05, -0.03, 0.6], [-0.02, 0.04, 2], [0.03, 0.03, -1.2], [0, 0.06, 0]]) {
      const t = plan([stroke(hand(200, -1.57, o1, 1.5))], [stroke(hand(300, -1.57 + s, o2, 1.5))]);
      const size = (u: number) => {
        const p = tweenAt(t, u).lines[0].pts;
        return [Math.max(...p.map((q) => q.x)) - Math.min(...p.map((q) => q.x)), Math.max(...p.map((q) => q.y)) - Math.min(...p.map((q) => q.y))];
      };
      for (const u of [0.2, 0.4, 0.5, 0.6, 0.8]) {
        expect(size(u)[0]).toBeGreaterThan(size(0)[0] * 0.95);
        expect(size(u)[1]).toBeGreaterThan(size(0)[1] * 0.95);
        const p = tweenAt(t, u).lines[0].pts;
        expect(Math.hypot(p[0].x - p[p.length - 1].x, p[0].y - p[p.length - 1].y)).toBeLessThan(1);
        expect(jump(tweenAt(t, u))).toBeLessThan(9);
        expect(tweenAt(t, u).lines[0].params[6]).toBe(0);
      }
    }
  });

  it('acha o traço debaixo da caneta', () => {
    const d = readDrawing([stroke([[100, 100], [500, 100]]), stroke([[100, 300], [500, 300]])], [], W, H);
    expect(lineNear(d.lines, { x: 300, y: 290 }, 24)?.id).toBe('l1');
    expect(lineNear(d.lines, { x: 300, y: 200 }, 24)).toBeNull();
  });
});
