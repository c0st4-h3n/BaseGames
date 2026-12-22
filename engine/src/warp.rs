//! A malha dos ossos: pinta o desenho de uma camada esticado por triângulos
//! (o braço que dobra no cotovelo). Só lê a camada: o resultado vai para uma
//! imagem à parte, do tamanho da área que ele ocupa.

use crate::raster::Rect;

/// Pinta `src` (RGBA, `w`×`h`) com cada triângulo levado de `from` para `to`
/// ([x, y, …] por canto). Devolve a área e os pixels RGBA dela.
pub fn warp(src: &[u8], w: usize, h: usize, from: &[f32], to: &[f32], tris: &[u32], out: &mut Vec<u8>) -> Rect {
    out.clear();
    let n = from.len().min(to.len()) / 2;
    if src.len() < w * h * 4 || !to.iter().all(|v| v.is_finite()) {
        return Rect::EMPTY;
    }
    let mut r = Rect::EMPTY;
    for t in tris.chunks_exact(3) {
        for &i in t {
            let i = i as usize;
            if i >= n {
                return Rect::EMPTY;
            }
            let (x, y) = (to[i * 2].floor() as i32, to[i * 2 + 1].floor() as i32);
            r = r.union(&Rect { x0: x, y0: y, x1: x + 1, y1: y + 1 });
        }
    }
    let r = r.clamp(w as i32, h as i32);
    if r.is_empty() {
        return Rect::EMPTY;
    }
    let (rw, rh) = ((r.x1 - r.x0) as usize, (r.y1 - r.y0) as usize);
    out.resize(rw * rh * 4, 0);

    for t in tris.chunks_exact(3) {
        let p = |v: &[f32], i: u32| (v[i as usize * 2], v[i as usize * 2 + 1]);
        let (a, b, c) = (p(to, t[0]), p(to, t[1]), p(to, t[2]));
        let (sa, sb, sc) = (p(from, t[0]), p(from, t[1]), p(from, t[2]));
        let det = (b.0 - a.0) * (c.1 - a.1) - (c.0 - a.0) * (b.1 - a.1);
        if det.abs() < 1e-4 {
            continue;
        }
        // Pedaço vazio não pinta nada; pedaço de uma cor lisa só preenche. Sobra
        // calcular pixel por pixel nas bordas do desenho.
        let flat = uniform(src, w, h, sa, sb, sc);
        if flat == Some(0) {
            continue;
        }
        // Do pixel na tela para o ponto no desenho (afim em cada triângulo).
        let (ux, uy) = ((c.1 - a.1) / det, -(c.0 - a.0) / det);
        let (vx, vy) = (-(b.1 - a.1) / det, (b.0 - a.0) / det);
        let sxx = ux * (sb.0 - sa.0) + vx * (sc.0 - sa.0);
        let sxy = uy * (sb.0 - sa.0) + vy * (sc.0 - sa.0);
        let syx = ux * (sb.1 - sa.1) + vx * (sc.1 - sa.1);
        let syy = uy * (sb.1 - sa.1) + vy * (sc.1 - sa.1);

        let y0 = ((a.1.min(b.1).min(c.1) - 0.5).ceil() as i32).max(r.y0);
        let y1 = ((a.1.max(b.1).max(c.1) - 0.5).ceil() as i32).min(r.y1);
        for y in y0..y1 {
            let yc = y as f32 + 0.5;
            let (mut lo, mut hi) = (f32::INFINITY, f32::NEG_INFINITY);
            for (p, q) in [(a, b), (b, c), (c, a)] {
                // Mesma conta para a aresta dos dois triângulos vizinhos: nem fresta, nem pixel em dobro.
                let (p, q) = if p.1 <= q.1 { (p, q) } else { (q, p) };
                if yc >= p.1 && yc < q.1 {
                    let x = p.0 + (q.0 - p.0) * ((yc - p.1) / (q.1 - p.1));
                    lo = lo.min(x);
                    hi = hi.max(x);
                }
            }
            if lo > hi {
                continue;
            }
            let x0 = ((lo - 0.5).ceil() as i32).max(r.x0);
            let x1 = ((hi - 0.5).ceil() as i32).min(r.x1);
            if let Some(c) = flat {
                let o = ((y - r.y0) as usize * rw + (x0 - r.x0) as usize) * 4;
                for px in out[o..o + (x1 - x0).max(0) as usize * 4].chunks_exact_mut(4) {
                    px.copy_from_slice(&c.to_le_bytes());
                }
                continue;
            }
            let mut sx = sa.0 + sxx * (x0 as f32 + 0.5 - a.0) + sxy * (yc - a.1) - 0.5;
            let mut sy = sa.1 + syx * (x0 as f32 + 0.5 - a.0) + syy * (yc - a.1) - 0.5;
            let mut o = ((y - r.y0) as usize * rw + (x0.max(r.x0) - r.x0) as usize) * 4;
            for _ in x0..x1 {
                paint(&mut out[o..o + 4], src, w, h, sx, sy);
                sx += sxx;
                sy += syx;
                o += 4;
            }
        }
    }
    // Volta de pré-multiplicado para o formato das camadas.
    for px in out.chunks_exact_mut(4) {
        let a = px[3] as u32;
        if a > 0 && a < 255 {
            for v in px.iter_mut().take(3) {
                *v = ((*v as u32 * 255 + a / 2) / a).min(255) as u8;
            }
        }
    }
    r
}

/// A área do triângulo no desenho (com a borda que a mistura alcança) é toda
/// vazia (`Some(0)`) ou toda de uma cor opaca? Senão, `None`.
fn uniform(src: &[u8], w: usize, h: usize, a: (f32, f32), b: (f32, f32), c: (f32, f32)) -> Option<u32> {
    let lo = |p: f32, q: f32, r: f32| (p.min(q).min(r) - 1.0).floor() as i32;
    let hi = |p: f32, q: f32, r: f32| (p.max(q).max(r) + 1.0).ceil() as i32;
    let (x0, x1) = (lo(a.0, b.0, c.0), hi(a.0, b.0, c.0));
    let (y0, y1) = (lo(a.1, b.1, c.1), hi(a.1, b.1, c.1));
    let area = Rect { x0, y0, x1, y1 }.clamp(w as i32, h as i32);
    if area.is_empty() {
        return Some(0);
    }
    // O lado de fora da folha é vazio.
    let cut = area.x0 != x0 || area.y0 != y0 || area.x1 != x1 || area.y1 != y1;
    let row = |y: i32| &src[(y as usize * w + area.x0 as usize) * 4..(y as usize * w + area.x1 as usize) * 4];
    let first = <[u8; 4]>::try_from(&row(area.y0)[..4]).ok()?;
    let empty = first[3] == 0;
    if !empty && (first[3] != 255 || cut) {
        return None;
    }
    for y in area.y0..area.y1 {
        let same = if empty { row(y).chunks_exact(4).all(|p| p[3] == 0) } else { row(y).chunks_exact(4).all(|p| p == first) };
        if !same {
            return None;
        }
    }
    Some(if empty { 0 } else { u32::from_le_bytes(first) })
}

/// Um pixel da malha. Quase todo pixel cai no vazio ou no meio de uma cor
/// lisa: esses dois casos não precisam misturar nada.
#[inline]
fn paint(d: &mut [u8], src: &[u8], w: usize, h: usize, x: f32, y: f32) {
    let (x0, y0) = (x.floor() as i32, y.floor() as i32);
    if x0 >= 0 && y0 >= 0 && x0 + 1 < w as i32 && y0 + 1 < h as i32 {
        let i = (y0 as usize * w + x0 as usize) * 4;
        let at = |i: usize| u32::from_le_bytes([src[i], src[i + 1], src[i + 2], src[i + 3]]);
        let (a, b, c, e) = (at(i), at(i + 4), at(i + w * 4), at(i + w * 4 + 4));
        if (a | b | c | e) >> 24 == 0 {
            return;
        }
        if a >> 24 == 255 && a == b && a == c && a == e {
            d.copy_from_slice(&a.to_le_bytes());
            return;
        }
    }
    blend(d, sample(src, w, h, x, y));
}

/// Cor pré-multiplicada em (x, y), misturando os 4 pixels em volta.
#[inline]
fn sample(src: &[u8], w: usize, h: usize, x: f32, y: f32) -> [f32; 4] {
    let (x0, y0) = (x.floor(), y.floor());
    let (fx, fy) = (x - x0, y - y0);
    let (x0, y0) = (x0 as i32, y0 as i32);
    let mut acc = [0f32; 4];
    for (dx, dy, k) in [(0, 0, (1.0 - fx) * (1.0 - fy)), (1, 0, fx * (1.0 - fy)), (0, 1, (1.0 - fx) * fy), (1, 1, fx * fy)] {
        let (px, py) = (x0 + dx, y0 + dy);
        if px < 0 || py < 0 || px >= w as i32 || py >= h as i32 {
            continue;
        }
        let i = (py as usize * w + px as usize) * 4;
        let al = src[i + 3];
        if al == 0 {
            continue;
        }
        let q = k * al as f32 / 255.0;
        acc[0] += src[i] as f32 * q;
        acc[1] += src[i + 1] as f32 * q;
        acc[2] += src[i + 2] as f32 * q;
        acc[3] += 255.0 * q;
    }
    acc
}

/// Põe por cima (onde a malha dobra sobre ela mesma, os dois lados aparecem).
#[inline]
fn blend(d: &mut [u8], s: [f32; 4]) {
    if s[3] < 0.5 {
        return;
    }
    let k = 1.0 - s[3] / 255.0;
    for i in 0..4 {
        d[i] = (s[i] + d[i] as f32 * k).round().clamp(0.0, 255.0) as u8;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Uma folha 40×20 com um retângulo vermelho de (4,4) a (36,16).
    fn sheet() -> Vec<u8> {
        let mut v = vec![0u8; 40 * 20 * 4];
        for y in 4..16 {
            for x in 4..36 {
                v[(y * 40 + x) * 4..(y * 40 + x) * 4 + 4].copy_from_slice(&[200, 30, 10, 255]);
            }
        }
        v
    }

    /// Malha de 4×2 quadrados cobrindo a folha.
    fn grid() -> (Vec<f32>, Vec<u32>) {
        let mut xy = vec![];
        let mut t = vec![];
        for y in 0..3 {
            for x in 0..5 {
                xy.extend([x as f32 * 10.0, y as f32 * 10.0]);
            }
        }
        for y in 0..2u32 {
            for x in 0..4u32 {
                let i = y * 5 + x;
                t.extend([i, i + 1, i + 6, i, i + 6, i + 5]);
            }
        }
        (xy, t)
    }

    #[test]
    fn parada_fica_igual() {
        let (xy, t) = grid();
        let src = sheet();
        let mut out = vec![];
        let r = warp(&src, 40, 20, &xy, &xy, &t, &mut out);
        assert_eq!((r.x0, r.y0, r.x1, r.y1), (0, 0, 40, 20));
        assert_eq!(out, src);
    }

    #[test]
    fn atalhos_dao_o_mesmo_que_a_conta_inteira() {
        // Cor lisa, borda macia e vazio, com a malha inclinada.
        let (w, h) = (120usize, 80usize);
        let mut src = vec![0u8; w * h * 4];
        for y in 0..h {
            for x in 0..w {
                let d = 30.0 - (((x as f32 - 60.0).powi(2) + (y as f32 - 40.0).powi(2)).sqrt());
                let a = (d.clamp(0.0, 1.0) * 255.0) as u8;
                if a > 0 {
                    src[(y * w + x) * 4..(y * w + x) * 4 + 4].copy_from_slice(&[200, 30, 10, a]);
                }
            }
        }
        let (mut from, mut tris) = (vec![], vec![]);
        for y in 0..=8 {
            for x in 0..=12 {
                from.extend([x as f32 * 10.0, y as f32 * 10.0]);
            }
        }
        for y in 0..8u32 {
            for x in 0..12u32 {
                let i = y * 13 + x;
                tris.extend([i, i + 1, i + 14, i, i + 14, i + 13]);
            }
        }
        let (s, c) = 0.3f32.sin_cos();
        let turn = |x: f32, y: f32| (60.0 + (x - 60.0) * c - (y - 40.0) * s, 40.0 + (x - 60.0) * s + (y - 40.0) * c);
        let to: Vec<f32> = from.chunks_exact(2).flat_map(|p| <[f32; 2]>::from(turn(p[0], p[1]))).collect();
        let mut out = vec![];
        let r = warp(&src, w, h, &from, &to, &tris, &mut out);
        let rw = (r.x1 - r.x0) as usize;
        for y in r.y0..r.y1 {
            for x in r.x0..r.x1 {
                let (dx, dy) = (x as f32 + 0.5 - 60.0, y as f32 + 0.5 - 40.0);
                let want = sample(&src, w, h, 60.0 + dx * c + dy * s - 0.5, 40.0 - dx * s + dy * c - 0.5);
                let got = out[((y - r.y0) as usize * rw + (x - r.x0) as usize) * 4 + 3] as f32;
                assert!((got - want[3]).abs() <= 2.0, "{x},{y}: {got} em vez de {}", want[3]);
            }
        }
    }

    #[test]
    fn mover_sem_frestas() {
        let (xy, t) = grid();
        let to: Vec<f32> = xy.iter().enumerate().map(|(i, v)| if i % 2 == 0 { v + 3.5 } else { v + 0.25 }).collect();
        let mut out = vec![];
        let r = warp(&sheet(), 40, 20, &xy, &to, &t, &mut out);
        let w = (r.x1 - r.x0) as usize;
        for y in 6..14 {
            for x in 9..38 {
                let i = ((y - r.y0 as usize) * w + x - r.x0 as usize) * 4;
                assert_eq!(&out[i..i + 4], &[200, 30, 10, 255], "fresta em {x},{y}");
            }
        }
    }

    #[test]
    fn dobra_ao_meio_e_numeros_ruins() {
        let (xy, t) = grid();
        // A metade direita desce 90° em volta de (20, 10).
        let to: Vec<f32> = xy.chunks_exact(2).flat_map(|p| if p[0] <= 20.0 { [p[0], p[1]] } else { [20.0 - (p[1] - 10.0), 10.0 + (p[0] - 20.0)] }).collect();
        let mut big = vec![0u8; 40 * 40 * 4];
        big[..40 * 20 * 4].copy_from_slice(&sheet());
        let mut out = vec![];
        let r = warp(&big, 40, 40, &xy, &to, &t, &mut out);
        assert!(r.y1 >= 30, "a ponta desceu");
        let w = (r.x1 - r.x0) as usize;
        let i = ((22 - r.y0) as usize * w + (20 - r.x0) as usize) * 4;
        assert_eq!(out[i + 3], 255);
        let bad = vec![f32::NAN; xy.len()];
        assert!(warp(&big, 40, 40, &xy, &bad, &t, &mut out).is_empty());
        assert!(warp(&big, 40, 40, &xy, &xy, &[0, 1, 99], &mut out).is_empty());
    }
}
