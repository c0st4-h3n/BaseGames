import { describe, expect, it } from 'vitest';
import { fit, pinch, snapRotation, tapEnd, tapMove, tapStart, toScreen, toSheet, zoomAt, type View } from './view';

const close = (a: number, b: number) => expect(Math.abs(a - b)).toBeLessThan(1e-6);

describe('vista da folha', () => {
  it('tela e folha são inversas, com giro e zoom', () => {
    const v: View = { tx: 120, ty: -40, scale: 2.5, rot: 0.7 };
    const p = { x: 333, y: 21 };
    const back = toSheet(v, toScreen(v, p));
    close(back.x, p.x);
    close(back.y, p.y);
  });

  it('ajusta a folha 1920×1080 no palco do tablet', () => {
    const v = fit(1920, 1080, 1000, 700);
    expect(v.scale).toBeCloseTo((1000 - 48) / 1920);
    const center = toScreen(v, { x: 960, y: 540 });
    close(center.x, 500);
    close(center.y, 350);
  });

  it('pinça mantém a folha presa aos dois dedos', () => {
    const v0: View = { tx: 10, ty: 20, scale: 1, rot: 0 };
    const a0 = { x: 100, y: 100 };
    const b0 = { x: 200, y: 100 };
    const a1 = { x: 50, y: 80 };
    const b1 = { x: 50, y: 280 }; // afastou e girou 90°
    const v1 = pinch(v0, a0, b0, a1, b1);
    expect(v1.scale).toBeCloseTo(2);
    expect(v1.rot).toBeCloseTo(Math.PI / 2);
    // O ponto da folha que estava sob cada dedo continua sob ele.
    const sa = toSheet(v0, a0);
    const sb = toSheet(v0, b0);
    const na = toScreen(v1, sa);
    const nb = toScreen(v1, sb);
    close(na.x, a1.x);
    close(na.y, a1.y);
    close(nb.x, b1.x);
    close(nb.y, b1.y);
  });

  it('zoom tem limite', () => {
    const v = zoomAt({ tx: 0, ty: 0, scale: 10, rot: 0 }, { x: 0, y: 0 }, 100);
    expect(v.scale).toBe(16);
  });

  it('endireita a folha quando quase reta, sem mexer o ponto do meio', () => {
    const pivot = { x: 400, y: 300 };
    const v: View = { tx: 50, ty: 60, scale: 1.3, rot: 0.05 };
    const s = snapRotation(v, pivot);
    expect(s.rot).toBe(0);
    const before = toSheet(v, pivot);
    const after = toSheet(s, pivot);
    close(before.x, after.x);
    close(before.y, after.y);
    expect(snapRotation({ ...v, rot: 0.5 }, pivot).rot).toBe(0.5);
  });
});

describe('toques com vários dedos', () => {
  it('dois dedos rápidos = desfazer', () => {
    let t = tapStart(null, 1, { x: 0, y: 0 }, 0);
    t = tapStart(t, 2, { x: 50, y: 0 }, 20);
    tapMove(t, 1, { x: 3, y: 2 });
    expect(tapEnd(t, 1, 150, 1)).toEqual({ fingers: 0, done: false });
    expect(tapEnd(t, 2, 160, 0)).toEqual({ fingers: 2, done: true });
  });

  it('três dedos = refazer', () => {
    let t = tapStart(null, 1, { x: 0, y: 0 }, 0);
    t = tapStart(t, 2, { x: 50, y: 0 }, 10);
    t = tapStart(t, 3, { x: 90, y: 0 }, 30);
    tapEnd(t, 1, 100, 2);
    tapEnd(t, 2, 110, 1);
    expect(tapEnd(t, 3, 120, 0).fingers).toBe(3);
  });

  it('pinça ou toque demorado não desfaz', () => {
    let t = tapStart(null, 1, { x: 0, y: 0 }, 0);
    t = tapStart(t, 2, { x: 50, y: 0 }, 10);
    tapMove(t, 2, { x: 120, y: 0 });
    tapEnd(t, 1, 100, 1);
    expect(tapEnd(t, 2, 110, 0).fingers).toBe(0);

    let slow = tapStart(null, 1, { x: 0, y: 0 }, 0);
    slow = tapStart(slow, 2, { x: 50, y: 0 }, 10);
    tapEnd(slow, 1, 600, 1);
    expect(tapEnd(slow, 2, 610, 0).fingers).toBe(0);
  });
});
