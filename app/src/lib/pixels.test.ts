import { describe, expect, it } from 'vitest';
import { cutout, findMouth, type Img } from './pixels';

const paint = (w: number, h: number, at: (x: number, y: number) => number[]): Img => {
  const px = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) px.set([...at(x, y), 255].slice(0, 4), (y * w + x) * 4);
  return { w, h, px };
};
const at = (im: { w: number; px: ArrayLike<number> }, x: number, y: number) => Array.from({ length: 4 }, (_, c) => im.px[(y * im.w + x) * 4 + c]);

describe('tirar o fundo', () => {
  // Papel com sombra que muda devagar e um pouco de ruído.
  const paper = (x: number, y: number) => 238 - x * 0.2 - y * 0.1 + ((x * 7 + y * 13) % 5);
  it('acha a figura num papel com sombra, sem furar o branco de dentro', () => {
    const cut = cutout(paint(200, 260, (x, y) => {
      const d = Math.hypot((x - 100) / 40, (y - 130) / 90);
      const v = paper(x, y);
      return d < 1 && d > 0.93 ? [30, 30, 30] : [v, v, v];
    }))!;
    expect(cut.w).toBeGreaterThan(76);
    expect(cut.w).toBeLessThan(84);
    expect(cut.h).toBeGreaterThan(176);
    // O papel de dentro fica branco de verdade.
    expect(Math.min(...at(cut, Math.round(cut.w / 2), Math.round(cut.h / 2)))).toBeGreaterThan(251);
    expect(at(cut, 0, 0)[3]).toBe(0);
  });
  it('tira cisco longe do corpo e respeita imagem já recortada', () => {
    const cut = cutout(paint(200, 200, (x, y) => (x > 60 && x < 140 && y > 30 && y < 190 ? [200, 60, 40] : x > 4 && x < 8 && y > 4 && y < 8 ? [0, 0, 0] : [250, 250, 250])))!;
    expect([cut.w, cut.h]).toEqual([79, 159]);
    const clear = paint(100, 100, (x, y) => (Math.hypot(x - 50, y - 50) < 30 ? [255, 255, 255, 255] : [0, 0, 0, 0]));
    expect(cutout(clear)!.w).toBe(59);
  });
  it('fundo bagunçado ou foto vazia: diz que não achou', () => {
    expect(cutout(paint(100, 100, () => [240, 240, 240]))).toBeNull();
    expect(cutout(paint(100, 100, (x, y) => ((x >> 3) + (y >> 3)) % 2 ? [20, 90, 30] : [200, 180, 40]))).toBeNull();
  });
});

describe('achar a boca', () => {
  const skin = [240, 195, 160];
  const face = (mouth: (x: number, y: number) => number[] | null) =>
    paint(240, 240, (x, y) => {
      const d = Math.hypot(x - 120, y - 110);
      if (d > 90) return [255, 255, 255];
      if (d > 86) return [26, 26, 26];
      if (Math.hypot(x - 90, y - 95) < 8 || Math.hypot(x - 150, y - 95) < 8) return [26, 26, 26];
      return mouth(x, y) ?? skin;
    });
  it('acha o sorriso, não os olhos nem o contorno, e cobre com a pele', () => {
    const im = face((x, y) => (Math.abs(y - (155 + 8 * (1 - ((x - 120) / 22) ** 2))) < 2 && Math.abs(x - 120) < 22 ? [26, 26, 26] : null));
    const m = findMouth(im, 118, 150, 180)!;
    expect(m.box.x).toBeGreaterThan(94);
    expect(m.box.x + m.box.w).toBeLessThan(146);
    expect(m.box.y).toBeGreaterThan(148);
    const p = m.patch;
    const [r, g, b, a] = at(p, 120 - p.x, 162 - p.y);
    expect(a).toBe(255);
    expect(Math.max(Math.abs(r - skin[0]), Math.abs(g - skin[1]), Math.abs(b - skin[2]))).toBeLessThan(6);
  });
  it('uma boca aberta com dentes some inteira', () => {
    const im = face((x, y) => {
      const d = Math.hypot((x - 120) / 20, (y - 158) / 12);
      return d < 1 ? (d > 0.8 ? [26, 26, 26] : y < 155 ? [255, 255, 255] : [120, 20, 30]) : null;
    });
    const p = findMouth(im, 120, 156, 180)!.patch;
    expect(at(p, 120 - p.x, 152 - p.y)[3]).toBe(255);
    expect(at(p, 120 - p.x, 162 - p.y)[3]).toBe(255);
  });
  it('sem boca desenhada: nada', () => expect(findMouth(face(() => null), 120, 155, 180)).toBeNull());
});
