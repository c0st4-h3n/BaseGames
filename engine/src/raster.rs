//! A folha em pixels: uma camada RGBA (sem pré-multiplicar, como o ImageData
//! do navegador espera), a máscara do traço em andamento e a imagem de prévia
//! (camada + traço) que vai para a tela.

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

    pub fn clamp(&self, w: i32, h: i32) -> Rect {
        Rect { x0: self.x0.clamp(0, w), y0: self.y0.clamp(0, h), x1: self.x1.clamp(0, w), y1: self.y1.clamp(0, h) }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    Paint,
    Erase,
}

pub struct Sheet {
    pub w: usize,
    pub h: usize,
    /// Camada já desenhada (RGBA, alfa não pré-multiplicado).
    pub layer: Vec<u8>,
    /// Máscara do traço atual: cobertura 0..65535 (o máximo dos carimbos).
    mask: Vec<u16>,
    /// O que a tela mostra: camada com o traço atual por cima.
    pub preview: Vec<u8>,
    mask_rect: Rect,
    dirty: Rect,
    color: [u8; 3],
    mode: Mode,
    hardness: f32,
}

impl Sheet {
    pub fn new(w: usize, h: usize) -> Sheet {
        let n = w * h;
        Sheet {
            w,
            h,
            layer: vec![0; n * 4],
            mask: vec![0; n],
            preview: vec![0; n * 4],
            mask_rect: Rect::EMPTY,
            dirty: Rect::EMPTY,
            color: [0, 0, 0],
            mode: Mode::Paint,
            hardness: 0.8,
        }
    }

    pub fn begin(&mut self, color: [u8; 3], mode: Mode, hardness: f32) {
        self.clear_mask();
        self.color = color;
        self.mode = mode;
        self.hardness = hardness.clamp(0.0, 1.0);
    }

    /// Carimba na máscara e atualiza a prévia só onde mexeu.
    pub fn stamp(&mut self, dabs: &[Dab]) {
        let mut touched = Rect::EMPTY;
        for d in dabs {
            touched = touched.union(&self.stamp_one(d));
        }
        if !touched.is_empty() {
            self.mask_rect = self.mask_rect.union(&touched);
            self.composite(touched);
            self.dirty = self.dirty.union(&touched);
        }
    }

    fn stamp_one(&mut self, d: &Dab) -> Rect {
        let r = d.radius.max(0.25);
        // Raio menor que 1 px: desenha com 1 px e compensa na opacidade, para a linha fina não sumir.
        let (draw_r, thin) = if r < 1.0 { (1.0, r) } else { (r, 1.0) };
        let alpha = d.alpha * thin;
        if alpha <= 0.0 {
            return Rect::EMPTY;
        }
        let edge = (draw_r * (1.0 - self.hardness)).max(1.0);
        let solid = draw_r - edge;
        let rect = Rect {
            x0: (d.x - draw_r - 1.0).floor() as i32,
            y0: (d.y - draw_r - 1.0).floor() as i32,
            x1: (d.x + draw_r + 1.0).ceil() as i32 + 1,
            y1: (d.y + draw_r + 1.0).ceil() as i32 + 1,
        }
        .clamp(self.w as i32, self.h as i32);
        if rect.is_empty() {
            return rect;
        }
        let a = (alpha * 65535.0) as f32;
        for py in rect.y0..rect.y1 {
            let dy = py as f32 + 0.5 - d.y;
            let row = py as usize * self.w;
            for px in rect.x0..rect.x1 {
                let dx = px as f32 + 0.5 - d.x;
                let dist = (dx * dx + dy * dy).sqrt();
                if dist >= draw_r {
                    continue;
                }
                let cover = if dist <= solid { 1.0 } else { 1.0 - (dist - solid) / edge };
                let v = (a * cover) as u16;
                let m = &mut self.mask[row + px as usize];
                if v > *m {
                    *m = v;
                }
            }
        }
        rect
    }

    /// Recalcula a prévia num retângulo: camada + traço atual.
    fn composite(&mut self, r: Rect) {
        let [cr, cg, cb] = self.color;
        for py in r.y0..r.y1 {
            let row = py as usize * self.w;
            for px in r.x0..r.x1 {
                let i = row + px as usize;
                let o = i * 4;
                let m = self.mask[i];
                let l = &self.layer[o..o + 4];
                let p = &mut self.preview[o..o + 4];
                if m == 0 {
                    p.copy_from_slice(l);
                    continue;
                }
                let sa = m as f32 / 65535.0;
                let da = l[3] as f32 / 255.0;
                match self.mode {
                    Mode::Paint => {
                        let oa = sa + da * (1.0 - sa);
                        let mix = |s: u8, d: u8| ((s as f32 * sa + d as f32 * da * (1.0 - sa)) / oa).round() as u8;
                        p[0] = mix(cr, l[0]);
                        p[1] = mix(cg, l[1]);
                        p[2] = mix(cb, l[2]);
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
        }
    }

    /// Grava o traço atual na camada.
    pub fn commit(&mut self) {
        let r = self.mask_rect;
        if !r.is_empty() {
            for py in r.y0..r.y1 {
                let a = (py as usize * self.w + r.x0 as usize) * 4;
                let b = (py as usize * self.w + r.x1 as usize) * 4;
                self.layer[a..b].copy_from_slice(&self.preview[a..b]);
            }
        }
        self.clear_mask();
    }

    /// Descarta o traço atual (a prévia volta a ser só a camada).
    pub fn cancel(&mut self) {
        let r = self.mask_rect;
        self.clear_mask();
        if !r.is_empty() {
            self.composite(r);
            self.dirty = self.dirty.union(&r);
        }
    }

    fn clear_mask(&mut self) {
        let r = self.mask_rect;
        if !r.is_empty() {
            for py in r.y0..r.y1 {
                let a = py as usize * self.w + r.x0 as usize;
                let b = py as usize * self.w + r.x1 as usize;
                self.mask[a..b].fill(0);
            }
        }
        self.mask_rect = Rect::EMPTY;
    }

    pub fn clear(&mut self) {
        self.clear_mask();
        self.layer.fill(0);
        self.preview.fill(0);
        self.dirty = Rect { x0: 0, y0: 0, x1: self.w as i32, y1: self.h as i32 };
    }

    /// Troca a camada inteira (voltar a uma cópia guardada).
    pub fn load_layer(&mut self, data: &[u8]) {
        if data.len() != self.layer.len() {
            return;
        }
        self.clear_mask();
        self.layer.copy_from_slice(data);
        self.preview.copy_from_slice(data);
        self.dirty = Rect { x0: 0, y0: 0, x1: self.w as i32, y1: self.h as i32 };
    }

    /// Devolve e zera a área que mudou desde a última vez.
    pub fn take_dirty(&mut self) -> Rect {
        let d = self.dirty;
        self.dirty = Rect::EMPTY;
        d
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn dab(x: f32, y: f32, radius: f32, alpha: f32) -> Dab {
        Dab { x, y, radius, alpha, arc: 0.0 }
    }

    fn px(s: &Sheet, x: usize, y: usize) -> [u8; 4] {
        let o = (y * s.w + x) * 4;
        [s.preview[o], s.preview[o + 1], s.preview[o + 2], s.preview[o + 3]]
    }

    #[test]
    fn pinta_e_grava() {
        let mut s = Sheet::new(40, 40);
        s.begin([200, 10, 20], Mode::Paint, 1.0);
        s.stamp(&[dab(20.0, 20.0, 5.0, 1.0)]);
        assert_eq!(px(&s, 20, 20), [200, 10, 20, 255]);
        assert_eq!(px(&s, 2, 2), [0, 0, 0, 0]);
        assert_eq!(s.layer[(20 * 40 + 20) * 4 + 3], 0, "a camada só muda no commit");
        s.commit();
        assert_eq!(s.layer[(20 * 40 + 20) * 4 + 3], 255);
    }

    #[test]
    fn carimbos_sobrepostos_nao_escurecem() {
        let mut s = Sheet::new(40, 40);
        s.begin([0, 0, 0], Mode::Paint, 1.0);
        s.stamp(&[dab(20.0, 20.0, 6.0, 0.5), dab(20.5, 20.0, 6.0, 0.5), dab(21.0, 20.0, 6.0, 0.5)]);
        let a = px(&s, 20, 20)[3];
        assert!((126..=129).contains(&a), "alfa {a} devia ficar em 50%");
    }

    #[test]
    fn borracha_apaga() {
        let mut s = Sheet::new(40, 40);
        s.begin([0, 0, 0], Mode::Paint, 1.0);
        s.stamp(&[dab(20.0, 20.0, 8.0, 1.0)]);
        s.commit();
        s.begin([0, 0, 0], Mode::Erase, 1.0);
        s.stamp(&[dab(20.0, 20.0, 3.0, 1.0)]);
        assert_eq!(px(&s, 20, 20)[3], 0);
        assert_eq!(px(&s, 25, 20)[3], 255, "fora da borracha continua");
        s.commit();
        assert_eq!(s.layer[(20 * 40 + 20) * 4 + 3], 0);
    }

    #[test]
    fn cancelar_volta_ao_que_era() {
        let mut s = Sheet::new(20, 20);
        s.begin([0, 0, 0], Mode::Paint, 1.0);
        s.stamp(&[dab(10.0, 10.0, 4.0, 1.0)]);
        s.cancel();
        assert_eq!(px(&s, 10, 10), [0, 0, 0, 0]);
        s.commit();
        assert!(s.layer.iter().all(|&v| v == 0));
    }

    #[test]
    fn area_suja_cobre_so_o_carimbo() {
        let mut s = Sheet::new(100, 100);
        s.take_dirty();
        s.begin([0, 0, 0], Mode::Paint, 1.0);
        s.stamp(&[dab(50.0, 50.0, 4.0, 1.0)]);
        let d = s.take_dirty();
        assert!(d.x0 >= 44 && d.x1 <= 57 && d.y0 >= 44 && d.y1 <= 57, "{d:?}");
        assert!(s.take_dirty().is_empty());
    }

    #[test]
    fn carimbo_fora_da_folha_nao_quebra() {
        let mut s = Sheet::new(10, 10);
        s.begin([0, 0, 0], Mode::Paint, 0.5);
        s.stamp(&[dab(-50.0, -50.0, 5.0, 1.0), dab(9.9, 9.9, 30.0, 1.0)]);
        s.commit();
        assert_eq!(s.layer[(9 * 10 + 9) * 4 + 3], 255);
    }
}
