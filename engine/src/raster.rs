//! Pixels: retângulos, carimbo do pincel na máscara de cobertura e a mistura
//! de uma cor (ou da borracha) sobre um pixel RGBA sem pré-multiplicar, como
//! o ImageData do navegador espera.

use crate::stroke::Dab;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Rect {
    pub x0: i32,
    pub y0: i32,
    pub x1: i32,
    pub y1: i32,
}

impl Rect {
    pub const EMPTY: Rect = Rect { x0: i32::MAX, y0: i32::MAX, x1: i32::MIN, y1: i32::MIN };

    pub fn full(w: usize, h: usize) -> Rect {
        Rect { x0: 0, y0: 0, x1: w as i32, y1: h as i32 }
    }

    pub fn is_empty(&self) -> bool {
        self.x0 >= self.x1 || self.y0 >= self.y1
    }

    pub fn union(&self, o: &Rect) -> Rect {
        if self.is_empty() {
            return *o;
        }
        if o.is_empty() {
            return *self;
        }
        Rect { x0: self.x0.min(o.x0), y0: self.y0.min(o.y0), x1: self.x1.max(o.x1), y1: self.y1.max(o.y1) }
    }

    pub fn intersect(&self, o: &Rect) -> Rect {
        Rect { x0: self.x0.max(o.x0), y0: self.y0.max(o.y0), x1: self.x1.min(o.x1), y1: self.y1.min(o.y1) }
    }

    pub fn clamp(&self, w: i32, h: i32) -> Rect {
        Rect { x0: self.x0.clamp(0, w), y0: self.y0.clamp(0, h), x1: self.x1.clamp(0, w), y1: self.y1.clamp(0, h) }
    }

    pub fn grow(&self, by: i32) -> Rect {
        if self.is_empty() {
            return *self;
        }
        Rect { x0: self.x0 - by, y0: self.y0 - by, x1: self.x1 + by, y1: self.y1 + by }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    Paint,
    Erase,
}

/// Carimba um círculo do pincel na máscara (fica o maior valor de cada pixel).
/// Devolve a área tocada.
pub fn stamp_mask(mask: &mut [u16], w: usize, h: usize, d: &Dab, hardness: f32) -> Rect {
    let r = d.radius.max(0.25);
    // Raio menor que 1 px: desenha com 1 px e compensa na opacidade, para a linha fina não sumir.
    let (draw_r, thin) = if r < 1.0 { (1.0, r) } else { (r, 1.0) };
    let alpha = d.alpha * thin;
    if alpha <= 0.0 {
        return Rect::EMPTY;
    }
    let edge = (draw_r * (1.0 - hardness)).max(1.0);
    let solid = draw_r - edge;
    let rect = Rect {
        x0: (d.x - draw_r - 1.0).floor() as i32,
        y0: (d.y - draw_r - 1.0).floor() as i32,
        x1: (d.x + draw_r + 1.0).ceil() as i32 + 1,
        y1: (d.y + draw_r + 1.0).ceil() as i32 + 1,
    }
    .clamp(w as i32, h as i32);
    if rect.is_empty() {
        return rect;
    }
    let a = alpha * 65535.0;
    for py in rect.y0..rect.y1 {
        let dy = py as f32 + 0.5 - d.y;
        let row = py as usize * w;
        for px in rect.x0..rect.x1 {
            let dx = px as f32 + 0.5 - d.x;
            let dist = (dx * dx + dy * dy).sqrt();
            if dist >= draw_r {
                continue;
            }
            let cover = if dist <= solid { 1.0 } else { 1.0 - (dist - solid) / edge };
            let v = (a * cover) as u16;
            let m = &mut mask[row + px as usize];
            if v > *m {
                *m = v;
            }
        }
    }
    rect
}

/// Pinta (ou apaga) com cobertura `m` (0..65535) sobre o pixel `l`, escrevendo em `p`.
#[inline]
pub fn blend(l: &[u8], p: &mut [u8], m: u16, color: [u8; 3], mode: Mode) {
    if m == 0 {
        p.copy_from_slice(l);
        return;
    }
    let sa = m as f32 / 65535.0;
    let da = l[3] as f32 / 255.0;
    match mode {
        Mode::Paint => {
            let oa = sa + da * (1.0 - sa);
            let mix = |s: u8, d: u8| ((s as f32 * sa + d as f32 * da * (1.0 - sa)) / oa).round() as u8;
            p[0] = mix(color[0], l[0]);
            p[1] = mix(color[1], l[1]);
            p[2] = mix(color[2], l[2]);
            p[3] = (oa * 255.0).round() as u8;
        }
        Mode::Erase => {
            p[0] = l[0];
            p[1] = l[1];
            p[2] = l[2];
            p[3] = (da * (1.0 - sa) * 255.0).round() as u8;
        }
    }
}

/// Mistura `src` (não pré-multiplicado) por cima de `dst`, no lugar.
#[inline]
pub fn over(dst: &mut [u8], src: &[u8]) {
    let sa = src[3] as f32 / 255.0;
    if sa <= 0.0 {
        return;
    }
    if sa >= 1.0 {
        dst.copy_from_slice(src);
        return;
    }
    let da = dst[3] as f32 / 255.0;
    let oa = sa + da * (1.0 - sa);
    for c in 0..3 {
        dst[c] = ((src[c] as f32 * sa + dst[c] as f32 * da * (1.0 - sa)) / oa).round() as u8;
    }
    dst[3] = (oa * 255.0).round() as u8;
}

#[cfg(test)]
mod tests {
    use super::*;

    fn dab(x: f32, y: f32, radius: f32, alpha: f32) -> Dab {
        Dab { x, y, radius, alpha, arc: 0.0 }
    }

    #[test]
    fn carimbo_fica_dentro_da_folha() {
        let mut m = vec![0u16; 20 * 10];
        let r = stamp_mask(&mut m, 20, 10, &dab(0.0, 0.0, 5.0, 1.0), 1.0);
        assert_eq!((r.x0, r.y0), (0, 0));
        assert!(r.x1 <= 20 && r.y1 <= 10);
        assert!(m[0] > 60000);
    }

    #[test]
    fn cobertura_e_o_maximo() {
        let mut m = vec![0u16; 20 * 20];
        stamp_mask(&mut m, 20, 20, &dab(10.0, 10.0, 4.0, 0.5), 1.0);
        let half = m[10 * 20 + 10];
        stamp_mask(&mut m, 20, 20, &dab(10.0, 10.0, 4.0, 0.5), 1.0);
        assert_eq!(m[10 * 20 + 10], half, "o mesmo carimbo duas vezes não escurece");
    }

    #[test]
    fn linha_fina_nao_some() {
        let mut m = vec![0u16; 10 * 10];
        let r = stamp_mask(&mut m, 10, 10, &dab(5.0, 5.0, 0.3, 1.0), 1.0);
        assert!(!r.is_empty());
        assert!(m.iter().any(|&v| v > 0));
    }

    #[test]
    fn pintar_e_apagar() {
        let l = [0u8, 0, 0, 0];
        let mut p = [0u8; 4];
        blend(&l, &mut p, 65535, [200, 10, 10], Mode::Paint);
        assert_eq!(p, [200, 10, 10, 255]);
        let mut e = [0u8; 4];
        blend(&p, &mut e, 65535, [0, 0, 0], Mode::Erase);
        assert_eq!(e[3], 0);
    }

    #[test]
    fn por_cima() {
        let mut d = [0u8, 0, 255, 255];
        over(&mut d, &[255, 0, 0, 128]);
        assert!(d[0] > 120 && d[2] > 120 && d[3] == 255);
        let mut t = [0u8; 4];
        over(&mut t, &[10, 20, 30, 255]);
        assert_eq!(t, [10, 20, 30, 255]);
    }
}
