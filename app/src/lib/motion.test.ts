import { describe, expect, it } from 'vitest';
import { rigLayer, sanitizeTree } from './layers';
import { applyMotion, canTravel, legSize, motionFrames, motionPose, motionsOf, previewMotion, type MotionTarget } from './motion';
import { RIG_KINDS, RIGS, VIEWS, VIEW_TEMPLATE, poseAt, removeKey, sanitizeKeys, setKey, solve, type Facing, type PoseKey, type Rest, type RigKind, type View } from './rig';

/** O esqueleto de costume, esticado: baixinho (pernas curtas) ou alto (pernas compridas), olhando para um lado. */
function make(kind: RigKind, view: View, leg: number, face: Facing = 1): MotionTarget {
  const hip = VIEW_TEMPLATE[kind][view].quadril.y;
  const rest: Rest = {};
  for (const [id, p] of Object.entries(VIEW_TEMPLATE[kind][view])) {
    const y = p.y <= hip ? p.y : hip + (p.y - hip) * leg;
    rest[id] = { x: 400 + (p.x - 50) * 5 * face, y: 100 + y * 5 };
  }
  return { kind, view, face, rest };
}
const all = RIG_KINDS.flatMap((kind) => VIEWS.flatMap((view) => [0.5, 1, 1.7].map((leg) => ({ kind, view, leg }))));
const o = { fps: 24, times: 2, travel: false };
const find = (kind: RigKind, id: string) => motionsOf(kind).find((m) => m.id === id)!;
const at = (t: MotionTarget, keys: PoseKey[], f: number) => solve(t.kind, t.rest, poseAt(keys, f)).at;
const d = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.hypot(a.x - b.x, a.y - b.y);

describe('projetos de antes da vista', () => {
  it('abrem com a vista de costume, e uma vista estragada não derruba', () => {
    const { view: _v, face: _f, ...old } = rigLayer(1, 'bipede', VIEW_TEMPLATE.bipede.frente, [], [{ at: 3, pose: { dx: 1, dy: 2, rot: { cabeca: 0.1 } } }]);
    const [rig] = sanitizeTree([old])!;
    expect(rig).toMatchObject({ type: 'rig', view: 'frente', poses: old.poses });
    expect(sanitizeTree([{ ...old, view: 'cima', face: 7 }])![0]).toMatchObject({ view: 'frente' });
    expect(sanitizeTree([{ ...old, view: 'lado', face: -1 }])![0]).toMatchObject({ view: 'lado', face: -1 });
    const { view: _w, ...cat } = rigLayer(1, 'quadrupede', VIEW_TEMPLATE.quadrupede.lado);
    expect(sanitizeTree([cat])![0]).toMatchObject({ view: 'lado', face: 1 });
  });
});

describe('movimentos prontos', () => {
  it('cada tipo tem os seus, em todas as vistas, sem número quebrado nem salto', () => {
    expect(motionsOf('bipede').map((m) => m.name)).toEqual(['Andar', 'Correr', 'Pular', 'Acenar', 'Sentar', 'Dançar', 'Parado', 'Comemorar', 'Triste']);
    expect(motionsOf('quadrupede').map((m) => m.name)).toEqual(['Andar', 'Trotar', 'Correr', 'Sentar']);
    expect(motionsOf('voador').slice(0, 3).map((m) => m.name)).toEqual(['Bater asas', 'Planar', 'Pousar']);
    for (const { kind, view, leg } of all) {
      const t = make(kind, view, leg, leg === 1 ? -1 : 1);
      const L = legSize(t.rest);
      for (const m of motionsOf(kind)) {
        const { keys } = previewMotion(t, m, o);
        let was = at(t, keys, 0);
        for (let f = 1; f <= keys[keys.length - 1].at; f++) {
          const now = at(t, keys, f);
          for (const j of RIGS[kind].joints) {
            expect(Number.isFinite(now[j.id].x + now[j.id].y)).toBe(true);
            expect(d(now[j.id], was[j.id]), `${kind} ${view} ${leg} ${m.id} ${j.id} quadro ${f}`).toBeLessThan(L * 0.42 + 115);
          }
          was = now;
        }
      }
    }
  });

  it('os ossos não esticam: de lado as pernas têm o tamanho do desenho', () => {
    for (const { kind, view, leg } of all) {
      const t = make(kind, view, leg);
      for (const m of motionsOf(kind)) for (const k of previewMotion(t, m, o).keys) {
        for (const [id, v] of Object.entries(k.pose.len ?? {})) {
          expect(v, `${kind} ${view} ${leg} ${m.id} ${id}`).toBeLessThan(1.16);
          if (view === 'lado' && /^(coxa|canela)/.test(id)) expect(v, `${kind} ${leg} ${m.id} ${id}`).toBeGreaterThan(0.84);
        }
      }
    }
  });

  it('andando pela folha, o pé no chão fica parado (baixinho e alto)', () => {
    for (const kind of ['bipede', 'quadrupede'] as const) for (const leg of [0.5, 1, 1.7]) for (const face of [1, -1] as const) for (const fps of [12, 24]) {
      const t = make(kind, 'lado', leg, face);
      const m = motionsOf(kind).find((x) => x.name === 'Andar')!;
      const L = legSize(t.rest);
      const { keys } = previewMotion(t, m, { fps, times: 3, travel: true });
      const end = keys[keys.length - 1].at;
      const cycle = Math.round(m.main.secs * fps);
      const duty = kind === 'bipede' ? 0.6 : 0.66;
      // O apoio do pé "esq" de trás começa no quadro 0 de cada volta.
      const from = Math.ceil(cycle * 0.06);
      const to = Math.floor(cycle * duty * 0.62);
      for (let f = from; f <= to; f++) expect(d(at(t, keys, f)['tornozelo-esq'], at(t, keys, from)['tornozelo-esq']) / L, `${kind} ${leg} ${fps} quadro ${f}`).toBeLessThan(0.035);
      // E ele avança para onde olha.
      expect(((at(t, keys, end).quadril.x - at(t, keys, 0).quadril.x) * face) / L).toBeGreaterThan(m.travel! * 2.4);
      expect(canTravel(m, 'frente')).toBe(false);
    }
  });

  it('ninguém afunda no chão', () => {
    for (const { kind, view, leg } of all) {
      const t = make(kind, view, leg);
      const feet = ['ponta-esq', 'ponta-dir', 'tornozelo-esq', 'tornozelo-dir', ...(kind === 'quadrupede' ? ['pulso-esq', 'pulso-dir'] : [])];
      const floor = Math.max(...feet.map((j) => t.rest[j].y));
      for (const m of motionsOf(kind)) {
        const { keys } = previewMotion(t, m, o);
        for (let f = 0; f <= keys[keys.length - 1].at; f++) for (const j of feet) expect(at(t, keys, f)[j].y - floor, `${kind} ${view} ${m.id} ${j} ${f}`).toBeLessThan(legSize(t.rest) * 0.075);
      }
    }
  });

  it('de lado a perna gira; de frente e de costas ela encurta', () => {
    const walk = find('bipede', 'andar');
    const spread = (view: View) => {
      const t = make('bipede', view, 1);
      const { keys } = previewMotion(t, walk, o);
      const xs = Array.from({ length: 24 }, (_, f) => at(t, keys, f)['tornozelo-esq'].x - at(t, keys, f)['perna-esq'].x);
      const ys = Array.from({ length: 24 }, (_, f) => at(t, keys, f)['tornozelo-esq'].y);
      const L = legSize(t.rest);
      return { x: (Math.max(...xs) - Math.min(...xs)) / L, y: (Math.max(...ys) - Math.min(...ys)) / L };
    };
    expect(spread('lado').x).toBeGreaterThan(0.5);
    expect(spread('frente').x).toBeLessThan(0.15);
    expect(spread('frente').y).toBeGreaterThan(0.22);
    expect(spread('costas').x).toBeLessThan(0.15);
    // A perna da frente desce na folha de frente e sobe de costas (vai para longe).
    const y = (view: View) => solve('bipede', make('bipede', view, 1).rest, motionPose(make('bipede', view, 1), walk, 0)).at;
    expect(y('frente')['tornozelo-esq'].y).toBeGreaterThan(y('frente')['tornozelo-dir'].y);
    expect(y('costas')['tornozelo-esq'].y).toBeLessThan(y('costas')['tornozelo-dir'].y + 40);
  });

  it('a volta emenda: o último quadro leva ao primeiro', () => {
    for (const { kind, view } of all.filter((x) => x.leg === 1)) for (const m of motionsOf(kind).filter((x) => x.loop && !x.outro)) {
      const t = make(kind, view, 1);
      const { keys, frames } = previewMotion(t, m, o);
      expect(frames).toBe(motionFrames(m, o));
      const a = at(t, keys, frames - 1);
      const b = at(t, keys, 0);
      const c = at(t, keys, 1);
      for (const j of RIGS[kind].joints) expect(d(a[j.id], b[j.id]), `${kind} ${view} ${m.id} ${j.id}`).toBeLessThan(d(b[j.id], c[j.id]) * 2 + 32);
    }
  });

  it('aplicar vira poses comuns: dá para mexer numa, salvar, trocar e continuar', () => {
    const t = make('bipede', 'lado', 1);
    const walk = find('bipede', 'andar');
    const one = applyMotion([], 0, t, walk, { fps: 24, times: 2, travel: true });
    expect(one.to).toBe(47);
    expect(sanitizeKeys('bipede', JSON.parse(JSON.stringify(one.keys)))).toEqual(one.keys);
    // Mexer num quadro muda só perto dele.
    const pose = one.keys[4].pose;
    const edited = setKey(one.keys, one.keys[4].at, { ...pose, rot: { ...pose.rot, cabeca: 0.5 } });
    expect(edited).toHaveLength(one.keys.length);
    expect(edited[4].move).toEqual(one.keys[4].move);
    expect(poseAt(edited, 30)).toEqual(poseAt(one.keys, 30));
    // Trocar de movimento no mesmo quadro não deixa sobra do anterior.
    const run = applyMotion(one.keys, 0, t, find('bipede', 'correr'), { fps: 24, times: 1, travel: false });
    expect(run.keys.every((k) => k.at <= run.to)).toBe(true);
    // Continuar depois: sai do lugar aonde chegou, com uma passagem.
    const next = applyMotion(one.keys, 48, t, find('bipede', 'acenar'), { fps: 24, times: 1, travel: false });
    expect(next.keys.slice(0, one.keys.length)).toEqual(one.keys);
    expect(next.from).toBeGreaterThan(48);
    const x = (f: number) => at(t, next.keys, f).quadril.x;
    expect(Math.abs(x(next.from) - x(47))).toBeLessThan(legSize(t.rest) * 0.1);
    // Uma pose da pessoa depois do movimento fica.
    const mine = setKey([], 200, { dx: 5, dy: 0, rot: {} });
    expect(applyMotion(mine, 0, t, walk, o).keys.some((k) => k.at === 200)).toBe(true);
    expect(removeKey(one.keys, 0)).toHaveLength(one.keys.length - 1);
  });

  it('no ar não decola de novo, e do chão decola antes de bater as asas', () => {
    const t = make('voador', 'frente', 1);
    const fly = find('voador', 'bater-asas');
    const alone = applyMotion([], 0, t, fly, o);
    expect(alone.keys[0].pose.dy).toBeLessThan(0);
    const stand = setKey([], 0, { dx: 0, dy: 0, rot: {} });
    const off = applyMotion(stand, 6, t, fly, o);
    expect(off.to - off.from).toBeGreaterThan(alone.to);
    const glide = applyMotion(off.keys, off.to + 1, t, find('voador', 'planar'), o);
    const land = applyMotion(glide.keys, glide.to + 1, t, find('voador', 'pousar'), o);
    expect(Math.abs(poseAt(land.keys, land.to).dy)).toBeLessThan(1);
  });
});
