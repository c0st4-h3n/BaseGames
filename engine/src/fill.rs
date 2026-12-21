//! O balde. Quatro ajustes:
//! - tolerância: quanto a cor pode variar e ainda entrar (0 = só a cor exata);
//! - fechar falhas: aberturas no contorno até esse tamanho não deixam a cor vazar;
//! - expandir: empurra a cor alguns px para baixo da linha (sem borda branca);
//! - o que o balde enxerga (esta camada ou todas): o app manda a imagem certa.
//!
//! Fechar falhas, do jeito clássico: engrossa as paredes (tudo que não é da cor
//! tocada) pela metade da falha, enche a partir do toque e depois devolve a
//! margem que o engrossamento comeu. As distâncias vêm da transformada de
//! distância exata (Felzenszwalb), linear no número de pixels.

use crate::raster::Rect;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct FillOpts {
    /// 0..1
    pub tolerance: f32,
    /// px
    pub gap: f32,
    /// px
    pub expand: f32,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct FillInfo {
    pub rect: Rect,
    pub area: usize,
    /// A cor encostou na borda da folha (provável vazamento).
    pub border: bool,
}

const INF: f32 = 1e20;

/// Cor pré-multiplicada, para comparar pixels transparentes como iguais.
#[inline]
fn premul(p: &[u8]) -> [f32; 4] {
    let a = p[3] as f32 / 255.0;
    [p[0] as f32 * a, p[1] as f32 * a, p[2] as f32 * a, p[3] as f32]
}

/// Pixels "livres": parecidos o bastante com a cor do toque.
pub fn similar(img: &[u8], w: usize, h: usize, sx: usize, sy: usize, tolerance: f32) -> Vec<bool> {
    let s = premul(&img[(sy * w + sx) * 4..(sy * w + sx) * 4 + 4]);
    // Tolerância 0 ainda aceita um arredondamento (antisserrilhado de 1 nível).
    let lim = tolerance.clamp(0.0, 1.0) * 255.0 + 0.5;
    (0..w * h)
        .map(|i| {
            let p = premul(&img[i * 4..i * 4 + 4]);
            (0..4).all(|c| (p[c] - s[c]).abs() <= lim)
        })
        .collect()
}

/// Transformada de distância 1D (Felzenszwalb & Huttenlocher): d[i] = min_j (f[j] + (i-j)²).
/// Só os pontos finitos entram no envelope; sem nenhum, tudo fica INF.
fn edt_1d(f: &[f32], d: &mut [f32], v: &mut [usize], z: &mut [f32]) {
    let n = f.len();
    let mut k: isize = -1;
    for q in 0..n {
        if f[q] >= INF {
            continue;
        }
        if k < 0 {
            k = 0;
            v[0] = q;
            z[0] = -INF;
            z[1] = INF;
            continue;
        }
        loop {
            let ku = k as usize;
            let p = v[ku];
            let s = ((f[q] + (q * q) as f32) - (f[p] + (p * p) as f32)) / (2.0 * (q as f32 - p as f32));
            if s <= z[ku] && k > 0 {
                k -= 1;
                continue;
            }
            k += 1;
            let ku = k as usize;
            v[ku] = q;
            z[ku] = s;
            z[ku + 1] = INF;
            break;
        }
    }
    if k < 0 {
        d.fill(INF);
        return;
    }
    let mut j = 0usize;
    for q in 0..n {
        while j < k as usize && z[j + 1] < q as f32 {
            j += 1;
        }
        let p = v[j];
        let dq = q as f32 - p as f32;
        d[q] = dq * dq + f[p];
    }
}

/// Distância ao quadrado de cada pixel até o pixel marcado mais próximo, num retângulo.
pub fn edt(marked: &dyn Fn(usize, usize) -> bool, r: Rect) -> Vec<f32> {
    let (x0, y0) = (r.x0 as usize, r.y0 as usize);
    let (w, h) = ((r.x1 - r.x0) as usize, (r.y1 - r.y0) as usize);
    let n = w.max(h);
    let mut out = vec![INF; w * h];
    let (mut f, mut d) = (vec![0f32; n], vec![0f32; n]);
    let (mut v, mut z) = (vec![0usize; n], vec![0f32; n + 1]);
    // Colunas.
    for x in 0..w {
        for y in 0..h {
            f[y] = if marked(x0 + x, y0 + y) { 0.0 } else { INF };
        }
        edt_1d(&f[..h], &mut d[..h], &mut v, &mut z);
        for y in 0..h {
            out[y * w + x] = d[y];
        }
    }
    // Linhas.
    for y in 0..h {
        f[..w].copy_from_slice(&out[y * w..y * w + w]);
        edt_1d(&f[..w], &mut d[..w], &mut v, &mut z);
        out[y * w..y * w + w].copy_from_slice(&d[..w]);
    }
    out
}

/// Enche a partir de (sx, sy) pelos pixels `free` (vizinhança de 4). Marca `out` com 1.
fn flood(free: &[bool], w: usize, h: usize, sx: usize, sy: usize, out: &mut [u8]) -> Rect {
    let mut r = Rect::EMPTY;
    if !free[sy * w + sx] {
        return r;
    }
    let mut stack = vec![(sx, sy)];
    while let Some((x, y)) = stack.pop() {
        let row = y * w;
        if out[row + x] != 0 || !free[row + x] {
            continue;
        }
        let mut a = x;
        while a > 0 && free[row + a - 1] && out[row + a - 1] == 0 {
            a -= 1;
        }
        let mut b = x;
        while b + 1 < w && free[row + b + 1] && out[row + b + 1] == 0 {
            b += 1;
        }
        for i in a..=b {
            out[row + i] = 1;
        }
        r = r.union(&Rect { x0: a as i32, y0: y as i32, x1: b as i32 + 1, y1: y as i32 + 1 });
        for ny in [y.wrapping_sub(1), y + 1] {
            if ny >= h {
                continue;
            }
            let nrow = ny * w;
            let mut i = a;
            while i <= b {
                if free[nrow + i] && out[nrow + i] == 0 {
                    stack.push((i, ny));
                    // Pula o resto deste trecho livre: o pop vai expandir para os lados.
                    while i <= b && free[nrow + i] {
                        i += 1;
                    }
                } else {
                    i += 1;
                }
            }
        }
    }
    r
}

/// Calcula a área do balde. `out` (w×h) sai com 1 onde a cor entra.
/// Tolerância usada só para achar as paredes ao fechar falhas.
const WALL_TOLERANCE: f32 = 0.05;

pub fn region(img: &[u8], w: usize, h: usize, sx: usize, sy: usize, o: FillOpts, out: &mut [u8]) -> Option<FillInfo> {
    if sx >= w || sy >= h {
        return None;
    }
    out.fill(0);
    let free = similar(img, w, h, sx, sy, o.tolerance);
    if !free[sy * w + sx] {
        return None;
    }
    let full = Rect::full(w, h);
    let half = (o.gap.max(0.0) / 2.0).round();
    let mut rect;
    if half >= 1.0 {
        // Para fechar falhas, até o traço fraquinho conta como parede (as pontas
        // afinadas de um contorno se encontram com alfa baixo e deixariam um furo).
        let faint = if o.tolerance > WALL_TOLERANCE { Some(similar(img, w, h, sx, sy, WALL_TOLERANCE)) } else { None };
        let wall_free = faint.as_deref().unwrap_or(&free);
        let walls = edt(&|x, y| !wall_free[y * w + x], full);
        let r2 = half * half;
        let closed: Vec<bool> = (0..w * h).map(|i| free[i] && walls[i] > r2).collect();
        // Tocou perto demais da linha: procura o ponto livre mais próximo.
        let seed = nearest(&closed, w, h, sx, sy, (half as usize) * 2 + 2);
        match seed {
            Some((x, y)) => {
                rect = flood(&closed, w, h, x, y, out);
                // Devolve a margem que as paredes engrossadas comeram (só em pixels livres).
                let area = rect.grow(half as i32 + 1).clamp(w as i32, h as i32);
                let near = edt(&|x, y| out[y * w + x] != 0, area);
                let aw = (area.x1 - area.x0) as usize;
                let lim = (half + 1.0) * (half + 1.0);
                for y in area.y0 as usize..area.y1 as usize {
                    for x in area.x0 as usize..area.x1 as usize {
                        let i = y * w + x;
                        if out[i] == 0 && free[i] && near[(y - area.y0 as usize) * aw + x - area.x0 as usize] <= lim {
                            out[i] = 1;
                        }
                    }
                }
                rect = area;
            }
            None => rect = flood(&free, w, h, sx, sy, out),
        }
    } else {
        rect = flood(&free, w, h, sx, sy, out);
    }
    let e = o.expand.max(0.0);
    if e > 0.0 {
        let area = rect.grow(e.ceil() as i32).clamp(w as i32, h as i32);
        let near = edt(&|x, y| out[y * w + x] != 0, area);
        let aw = (area.x1 - area.x0) as usize;
        let lim = e * e + 0.01;
        for y in area.y0 as usize..area.y1 as usize {
            for x in area.x0 as usize..area.x1 as usize {
                if near[(y - area.y0 as usize) * aw + x - area.x0 as usize] <= lim {
                    out[y * w + x] = 1;
                }
            }
        }
        rect = area;
    }
    // Aperta o retângulo e conta.
    let mut tight = Rect::EMPTY;
    let mut count = 0;
    for y in rect.y0.max(0) as usize..rect.y1.min(h as i32) as usize {
        for x in rect.x0.max(0) as usize..rect.x1.min(w as i32) as usize {
            if out[y * w + x] != 0 {
                count += 1;
                tight = tight.union(&Rect { x0: x as i32, y0: y as i32, x1: x as i32 + 1, y1: y as i32 + 1 });
            }
        }
    }
    if count == 0 {
        return None;
    }
    let border = tight.x0 == 0 || tight.y0 == 0 || tight.x1 == w as i32 || tight.y1 == h as i32;
    Some(FillInfo { rect: tight, area: count, border })
}

fn nearest(free: &[bool], w: usize, h: usize, sx: usize, sy: usize, radius: usize) -> Option<(usize, usize)> {
    if free[sy * w + sx] {
        return Some((sx, sy));
    }
    let mut best: Option<(usize, usize, usize)> = None;
    for y in sy.saturating_sub(radius)..(sy + radius + 1).min(h) {
        for x in sx.saturating_sub(radius)..(sx + radius + 1).min(w) {
            if free[y * w + x] {
                let d = (x as isize - sx as isize).pow(2) as usize + (y as isize - sy as isize).pow(2) as usize;
                if best.is_none_or(|b| d < b.2) {
                    best = Some((x, y, d));
                }
            }
        }
    }
    best.map(|b| (b.0, b.1))
}

/// Máscara → trechos [y, x0, x1) por linha, para salvar o balde em pouco espaço.
pub fn to_runs(mask: &[u8], w: usize, r: Rect) -> Vec<u32> {
    let mut out = Vec::new();
    if r.is_empty() {
        return out;
    }
    for y in r.y0 as usize..r.y1 as usize {
        let mut x = r.x0 as usize;
        while x < r.x1 as usize {
            if mask[y * w + x] != 0 {
                let a = x;
                while x < r.x1 as usize && mask[y * w + x] != 0 {
                    x += 1;
                }
                out.extend_from_slice(&[y as u32, a as u32, x as u32]);
            } else {
                x += 1;
            }
        }
    }
    out
}

/// Trechos → máscara. Devolve o retângulo coberto.
pub fn from_runs(runs: &[u32], w: usize, h: usize, mask: &mut [u8]) -> Rect {
    let mut r = Rect::EMPTY;
    for c in runs.chunks_exact(3) {
        let (y, a, b) = (c[0] as usize, c[1] as usize, (c[2] as usize).min(w));
        if y >= h || a >= b {
            continue;
        }
        mask[y * w + a..y * w + b].fill(1);
        r = r.union(&Rect { x0: a as i32, y0: y as i32, x1: b as i32, y1: y as i32 + 1 });
    }
    r
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Folha transparente com um quadrado de contorno preto (com uma falha de `gap` px no topo).
    fn square(w: usize, h: usize, gap: usize) -> Vec<u8> {
        let mut img = vec![0u8; w * h * 4];
        let mut put = |x: usize, y: usize| img[(y * w + x) * 4 + 3] = 255;
        let (a, b) = (20, 80);
        for t in 0..3 {
            for i in a..=b {
                let mid = (a + b) / 2;
                if !(i >= mid - gap / 2 && i < mid - gap / 2 + gap) {
                    put(i, a + t);
                }
                put(i, b - t);
                put(a + t, i);
                put(b - t, i);
            }
        }
        img
    }

    fn opts(gap: f32, expand: f32) -> FillOpts {
        FillOpts { tolerance: 0.2, gap, expand }
    }

    #[test]
    fn enche_so_dentro_do_contorno() {
        let (w, h) = (100, 100);
        let img = square(w, h, 0);
        let mut m = vec![0u8; w * h];
        let info = region(&img, w, h, 50, 50, opts(0.0, 0.0), &mut m).unwrap();
        assert!(!info.border);
        assert_eq!(m[50 * w + 50], 1);
        assert_eq!(m[5 * w + 5], 0);
        assert_eq!(info.area, 55 * 55);
    }

    #[test]
    fn falha_vaza_sem_fechar() {
        let (w, h) = (100, 100);
        let img = square(w, h, 6);
        let mut m = vec![0u8; w * h];
        let info = region(&img, w, h, 50, 50, opts(0.0, 0.0), &mut m).unwrap();
        assert!(info.border, "sem fechar falhas a cor vaza");
        assert_eq!(m[5 * w + 5], 1);
    }

    #[test]
    fn fechar_falhas_segura_a_cor() {
        let (w, h) = (100, 100);
        let img = square(w, h, 6);
        let mut m = vec![0u8; w * h];
        let info = region(&img, w, h, 50, 50, opts(8.0, 0.0), &mut m).unwrap();
        assert!(!info.border);
        assert_eq!(m[5 * w + 5], 0);
        // A margem perto da parede voltou: o pixel logo ao lado da linha está pintado.
        assert_eq!(m[50 * w + 23], 1);
        assert_eq!(m[60 * w + 77], 1);
    }

    #[test]
    fn expandir_entra_por_baixo_da_linha() {
        let (w, h) = (100, 100);
        let img = square(w, h, 0);
        let mut m = vec![0u8; w * h];
        region(&img, w, h, 50, 50, opts(0.0, 2.0), &mut m).unwrap();
        assert_eq!(m[50 * w + 21], 1, "2 px por baixo da linha de 3 px");
        assert_eq!(m[50 * w + 19], 0);
    }

    #[test]
    fn tocar_na_linha_nao_enche() {
        let (w, h) = (100, 100);
        let img = square(w, h, 0);
        let mut m = vec![0u8; w * h];
        // Na linha preta enche só a linha (cor parecida), não o fundo.
        let info = region(&img, w, h, 21, 50, opts(0.0, 0.0), &mut m).unwrap();
        assert_eq!(m[50 * w + 50], 0);
        assert!(info.area < 2000);
    }

    #[test]
    fn trechos_ida_e_volta() {
        let (w, h) = (100, 100);
        let img = square(w, h, 0);
        let mut m = vec![0u8; w * h];
        let info = region(&img, w, h, 50, 50, opts(4.0, 1.0), &mut m).unwrap();
        let runs = to_runs(&m, w, info.rect);
        let mut back = vec![0u8; w * h];
        let r = from_runs(&runs, w, h, &mut back);
        assert_eq!(back, m);
        assert_eq!(r, info.rect);
        assert!(runs.len() < 3 * 100, "um trecho por linha");
    }

    #[test]
    fn distancia_exata() {
        let r = Rect::full(9, 9);
        let d = edt(&|x, y| x == 4 && y == 4, r);
        assert_eq!(d[4 * 9 + 4], 0.0);
        assert_eq!(d[4 * 9 + 7], 9.0);
        assert_eq!(d[0], 32.0);
    }
}
