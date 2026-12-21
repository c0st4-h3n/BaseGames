//! O documento: várias camadas RGBA do mesmo tamanho, o traço em andamento e
//! o histórico em pixels para desfazer na hora.
//!
//! Desfazer: antes de mexer num bloco de 64×64 px pela primeira vez numa
//! operação, o motor guarda uma cópia dele. Desfazer devolve esses blocos.
//! As cópias ficam num orçamento de memória; quando ele estoura, as mais
//! antigas saem, e o app refaz a camada a partir dos traços salvos.
//!
//! O traço ao vivo escreve direto na camada: cada pixel tocado é recalculado a
//! partir do bloco guardado (o pixel de antes) mais a máscara do traço. Assim
//! só existe uma máscara e um conjunto de blocos, qualquer que seja o número
//! de camadas.

use crate::raster::{Mode, Rect, blend, over, stamp_mask};
use crate::stroke::Dab;
use std::collections::VecDeque;

pub const TILE: usize = 64;
const TILE_BYTES: usize = TILE * TILE * 4;

pub struct Layer {
    pub id: u32,
    pub px: Vec<u8>,
    pub dirty: Rect,
}

/// Blocos de uma camada como eram antes de uma operação.
pub struct Record {
    pub id: u32,
    pub layer: u32,
    /// (índice do bloco, pixels do bloco: TILE×TILE×4, linhas cortadas na borda da folha ficam zeradas)
    tiles: Vec<(u32, Box<[u8]>)>,
}

impl Record {
    fn bytes(&self) -> usize {
        self.tiles.len() * TILE_BYTES
    }
}

struct Pending {
    layer: usize,
    tiles: Vec<(u32, Box<[u8]>)>,
}

pub struct Doc {
    pub w: usize,
    pub h: usize,
    tw: usize,
    th: usize,
    pub layers: Vec<Layer>,
    /// Máscara do traço em andamento (cobertura 0..65535).
    mask: Vec<u16>,
    mask_rect: Rect,
    /// Para cada bloco, a posição dele em `pending.tiles` (ou -1).
    slot: Vec<i32>,
    pending: Option<Pending>,
    color: [u8; 3],
    mode: Mode,
    hardness: f32,
    records: VecDeque<Record>,
    used: usize,
    pub budget: usize,
    next_record: u32,
}

impl Doc {
    pub fn new(w: usize, h: usize) -> Doc {
        let (tw, th) = (w.div_ceil(TILE), h.div_ceil(TILE));
        Doc {
            w,
            h,
            tw,
            th,
            layers: Vec::new(),
            mask: vec![0; w * h],
            mask_rect: Rect::EMPTY,
            slot: vec![-1; tw * th],
            pending: None,
            color: [0; 3],
            mode: Mode::Paint,
            hardness: 0.8,
            records: VecDeque::new(),
            used: 0,
            budget: 160 << 20,
            next_record: 1,
        }
    }

    pub fn index(&self, id: u32) -> Option<usize> {
        self.layers.iter().position(|l| l.id == id)
    }

    pub fn add_layer(&mut self, id: u32) -> bool {
        if self.index(id).is_some() {
            return false;
        }
        self.layers.push(Layer { id, px: vec![0; self.w * self.h * 4], dirty: Rect::full(self.w, self.h) });
        true
    }

    pub fn remove_layer(&mut self, id: u32) {
        self.cancel();
        if let Some(i) = self.index(id) {
            self.layers.remove(i);
        }
        self.records.retain(|r| r.layer != id);
        self.used = self.records.iter().map(|r| r.bytes()).sum();
    }

    pub fn copy_layer(&mut self, src: u32, dst: u32) -> bool {
        let Some(s) = self.index(src) else { return false };
        let px = self.layers[s].px.clone();
        match self.index(dst) {
            Some(d) => {
                self.layers[d].px = px;
                self.layers[d].dirty = Rect::full(self.w, self.h);
            }
            None => self.layers.push(Layer { id: dst, px, dirty: Rect::full(self.w, self.h) }),
        }
        true
    }

    /// Esvazia a camada (para refazer a partir dos traços). Esquece as cópias dela.
    pub fn clear_layer(&mut self, id: u32) {
        self.cancel();
        if let Some(i) = self.index(id) {
            self.layers[i].px.fill(0);
            self.layers[i].dirty = Rect::full(self.w, self.h);
        }
        self.records.retain(|r| r.layer != id);
        self.used = self.records.iter().map(|r| r.bytes()).sum();
    }

    /* --- blocos guardados --------------------------------------------------- */

    fn start_pending(&mut self, layer: usize) {
        self.finish_pending_discard();
        self.pending = Some(Pending { layer, tiles: Vec::new() });
    }

    /// Guarda os blocos que cobrem `r` (se ainda não guardados nesta operação).
    fn save_tiles(&mut self, r: Rect) {
        let Some(p) = self.pending.as_mut() else { return };
        if r.is_empty() {
            return;
        }
        let l = &self.layers[p.layer].px;
        let (tx0, ty0) = (r.x0 as usize / TILE, r.y0 as usize / TILE);
        let (tx1, ty1) = ((r.x1 as usize - 1) / TILE, (r.y1 as usize - 1) / TILE);
        for ty in ty0..=ty1.min(self.th - 1) {
            for tx in tx0..=tx1.min(self.tw - 1) {
                let t = ty * self.tw + tx;
                if self.slot[t] >= 0 {
                    continue;
                }
                let mut buf = vec![0u8; TILE_BYTES].into_boxed_slice();
                let (x0, y0) = (tx * TILE, ty * TILE);
                let cw = TILE.min(self.w - x0);
                for row in 0..TILE.min(self.h - y0) {
                    let a = ((y0 + row) * self.w + x0) * 4;
                    buf[row * TILE * 4..row * TILE * 4 + cw * 4].copy_from_slice(&l[a..a + cw * 4]);
                }
                self.slot[t] = p.tiles.len() as i32;
                p.tiles.push((t as u32, buf));
            }
        }
    }

    /// Pixel de antes da operação (do bloco guardado).
    #[inline]
    fn original<'a>(tiles: &'a [(u32, Box<[u8]>)], slot: &[i32], tw: usize, x: usize, y: usize) -> Option<&'a [u8]> {
        let t = (y / TILE) * tw + x / TILE;
        let s = slot[t];
        if s < 0 {
            return None;
        }
        let o = ((y % TILE) * TILE + x % TILE) * 4;
        Some(&tiles[s as usize].1[o..o + 4])
    }

    /// Devolve os blocos guardados para a camada (sem fechar a operação).
    fn restore_pending(&mut self) {
        let Some(p) = self.pending.as_ref() else { return };
        let layer = &mut self.layers[p.layer];
        for (t, buf) in &p.tiles {
            let t = *t as usize;
            let (x0, y0) = ((t % self.tw) * TILE, (t / self.tw) * TILE);
            let cw = TILE.min(self.w - x0);
            for row in 0..TILE.min(self.h - y0) {
                let a = ((y0 + row) * self.w + x0) * 4;
                layer.px[a..a + cw * 4].copy_from_slice(&buf[row * TILE * 4..row * TILE * 4 + cw * 4]);
            }
            let r = Rect { x0: x0 as i32, y0: y0 as i32, x1: (x0 + cw) as i32, y1: (y0 + TILE.min(self.h - y0)) as i32 };
            layer.dirty = layer.dirty.union(&r);
        }
    }

    fn reset_slots(&mut self) {
        if let Some(p) = self.pending.as_ref() {
            for (t, _) in &p.tiles {
                self.slot[*t as usize] = -1;
            }
        }
    }

    fn finish_pending_discard(&mut self) {
        self.reset_slots();
        self.pending = None;
    }

    /// Fecha a operação e guarda os blocos para desfazer. Devolve o número dela (0 = nada mudou).
    fn finish_pending_keep(&mut self) -> u32 {
        self.reset_slots();
        let Some(p) = self.pending.take() else { return 0 };
        if p.tiles.is_empty() {
            return 0;
        }
        let id = self.next_record;
        self.next_record = self.next_record.wrapping_add(1).max(1);
        let rec = Record { id, layer: self.layers[p.layer].id, tiles: p.tiles };
        self.used += rec.bytes();
        self.records.push_back(rec);
        while self.used > self.budget && self.records.len() > 1 {
            if let Some(old) = self.records.pop_front() {
                self.used -= old.bytes();
            }
        }
        id
    }

    pub fn has_record(&self, id: u32) -> bool {
        self.records.iter().any(|r| r.id == id)
    }

    pub fn drop_record(&mut self, id: u32) {
        if let Some(i) = self.records.iter().position(|r| r.id == id) {
            let r = self.records.remove(i).unwrap();
            self.used -= r.bytes();
        }
    }

    pub fn used_bytes(&self) -> usize {
        self.used
    }

    /// Desfaz uma operação: devolve os blocos dela. false se já saiu do orçamento.
    pub fn undo(&mut self, id: u32) -> bool {
        self.cancel();
        let Some(i) = self.records.iter().position(|r| r.id == id) else { return false };
        let rec = self.records.remove(i).unwrap();
        self.used -= rec.bytes();
        let Some(li) = self.index(rec.layer) else { return false };
        self.pending = Some(Pending { layer: li, tiles: rec.tiles });
        self.restore_pending();
        self.pending = None;
        true
    }

    /* --- traço ------------------------------------------------------------ */

    pub fn begin(&mut self, layer: u32, color: [u8; 3], mode: Mode, hardness: f32) -> bool {
        self.cancel();
        let Some(i) = self.index(layer) else { return false };
        self.start_pending(i);
        self.color = color;
        self.mode = mode;
        self.hardness = hardness.clamp(0.0, 1.0);
        true
    }

    pub fn stroking(&self) -> bool {
        self.pending.is_some()
    }

    pub fn stamp(&mut self, dabs: &[Dab]) {
        if self.pending.is_none() {
            return;
        }
        let mut touched = Rect::EMPTY;
        for d in dabs {
            let r = stamp_mask(&mut self.mask, self.w, self.h, d, self.hardness);
            if !r.is_empty() {
                self.save_tiles(r);
                touched = touched.union(&r);
            }
        }
        if !touched.is_empty() {
            self.mask_rect = self.mask_rect.union(&touched);
            self.composite(touched);
        }
    }

    /// Recalcula a camada num retângulo: pixel de antes + traço atual.
    fn composite(&mut self, r: Rect) {
        let Some(p) = self.pending.as_ref() else { return };
        let (w, tw) = (self.w, self.tw);
        let layer = &mut self.layers[p.layer];
        for y in r.y0 as usize..r.y1 as usize {
            for x in r.x0 as usize..r.x1 as usize {
                let i = y * w + x;
                let m = self.mask[i];
                if m == 0 {
                    continue;
                }
                let Some(orig) = Self::original(&p.tiles, &self.slot, tw, x, y) else { continue };
                blend(orig, &mut layer.px[i * 4..i * 4 + 4], m, self.color, self.mode);
            }
        }
        layer.dirty = layer.dirty.union(&r);
    }

    fn clear_mask(&mut self) {
        let r = self.mask_rect;
        if !r.is_empty() {
            for y in r.y0..r.y1 {
                let a = y as usize * self.w;
                self.mask[a + r.x0 as usize..a + r.x1 as usize].fill(0);
            }
        }
        self.mask_rect = Rect::EMPTY;
    }

    /// Volta a camada como estava e zera a máscara, mas continua na mesma operação
    /// (para refazer o traço inteiro com as pontas afinadas).
    pub fn rewind(&mut self) {
        self.restore_pending();
        self.clear_mask();
    }

    pub fn commit(&mut self) -> u32 {
        self.clear_mask();
        self.finish_pending_keep()
    }

    pub fn cancel(&mut self) {
        if self.pending.is_some() {
            self.restore_pending();
            self.clear_mask();
            self.finish_pending_discard();
        }
    }

    /* --- balde ------------------------------------------------------------ */

    /// Pinta `color` (opaco) onde `mask` > 0, dentro de `r`. Devolve o número da operação.
    pub fn fill_mask(&mut self, layer: u32, mask: &[u8], r: Rect, color: [u8; 3]) -> u32 {
        self.cancel();
        let Some(li) = self.index(layer) else { return 0 };
        let r = r.clamp(self.w as i32, self.h as i32);
        if r.is_empty() {
            return 0;
        }
        self.start_pending(li);
        self.save_tiles(r);
        let src = [color[0], color[1], color[2], 255];
        let w = self.w;
        let px = &mut self.layers[li].px;
        for y in r.y0 as usize..r.y1 as usize {
            for x in r.x0 as usize..r.x1 as usize {
                let i = y * w + x;
                if mask[i] > 0 {
                    over(&mut px[i * 4..i * 4 + 4], &src);
                }
            }
        }
        self.layers[li].dirty = self.layers[li].dirty.union(&r);
        self.finish_pending_keep()
    }

    /* --- partes: recortar, colar, girar ---------------------------------- */

    /// Muda os pixels de `r` numa operação só (guarda os blocos antes).
    fn edit(&mut self, layer: u32, r: Rect, f: impl FnOnce(&mut [u8], usize, Rect)) -> u32 {
        self.cancel();
        let Some(li) = self.index(layer) else { return 0 };
        let r = r.clamp(self.w as i32, self.h as i32);
        if r.is_empty() {
            return 0;
        }
        self.start_pending(li);
        self.save_tiles(r);
        let w = self.w;
        f(&mut self.layers[li].px, w, r);
        self.layers[li].dirty = self.layers[li].dirty.union(&r);
        self.finish_pending_keep()
    }

    /// Apaga (alfa 0) onde `mask` > 0.
    pub fn cut_mask(&mut self, layer: u32, mask: &[u8], r: Rect) -> u32 {
        self.edit(layer, r, |px, w, r| {
            for y in r.y0 as usize..r.y1 as usize {
                for x in r.x0 as usize..r.x1 as usize {
                    let i = y * w + x;
                    if mask[i] > 0 {
                        px[i * 4..i * 4 + 4].fill(0);
                    }
                }
            }
        })
    }

    /// Os pixels de `r` onde `mask` > 0 (o resto transparente), RGBA linha a linha.
    pub fn read_mask(&self, layer: u32, mask: &[u8], r: Rect) -> Vec<u8> {
        let r = r.clamp(self.w as i32, self.h as i32);
        let Some(li) = self.index(layer) else { return Vec::new() };
        if r.is_empty() {
            return Vec::new();
        }
        let rw = (r.x1 - r.x0) as usize;
        let mut out = vec![0u8; rw * (r.y1 - r.y0) as usize * 4];
        let px = &self.layers[li].px;
        for y in r.y0 as usize..r.y1 as usize {
            for x in r.x0 as usize..r.x1 as usize {
                let i = y * self.w + x;
                if mask[i] > 0 {
                    let o = ((y - r.y0 as usize) * rw + x - r.x0 as usize) * 4;
                    out[o..o + 4].copy_from_slice(&px[i * 4..i * 4 + 4]);
                }
            }
        }
        out
    }

    /// Cola uma imagem RGBA (w×h) por cima, com o canto em (x, y).
    pub fn put(&mut self, layer: u32, x: i32, y: i32, iw: usize, ih: usize, img: &[u8]) -> u32 {
        if img.len() < iw * ih * 4 {
            return 0;
        }
        let r = Rect { x0: x, y0: y, x1: x + iw as i32, y1: y + ih as i32 };
        self.edit(layer, r, |px, w, c| {
            for yy in c.y0..c.y1 {
                for xx in c.x0..c.x1 {
                    let s = (((yy - y) as usize) * iw + (xx - x) as usize) * 4;
                    let d = (yy as usize * w + xx as usize) * 4;
                    over(&mut px[d..d + 4], &img[s..s + 4]);
                }
            }
        })
    }

    /// Retângulo do que está desenhado na camada (vazio se nada).
    pub fn bounds(&self, layer: u32) -> Rect {
        let Some(li) = self.index(layer) else { return Rect::EMPTY };
        let px = &self.layers[li].px;
        let mut r = Rect::EMPTY;
        for y in 0..self.h {
            let row = &px[y * self.w * 4..(y + 1) * self.w * 4];
            let Some(a) = row.chunks_exact(4).position(|p| p[3] != 0) else { continue };
            let b = row.chunks_exact(4).rposition(|p| p[3] != 0).unwrap();
            r = r.union(&Rect { x0: a as i32, y0: y as i32, x1: b as i32 + 1, y1: y as i32 + 1 });
        }
        r
    }

    /// Move a camada inteira pela matriz [a, b, c, d, e, f] (x' = a·x + c·y + e,
    /// y' = b·x + d·y + f, como no canvas). Amostragem bilinear; translação
    /// inteira copia os pixels sem borrar.
    pub fn transform(&mut self, layer: u32, m: [f32; 6]) -> u32 {
        let [a, b, c, d, e, f] = m;
        let det = a * d - b * c;
        if !m.iter().all(|v| v.is_finite()) || det.abs() < 1e-6 {
            return 0;
        }
        let old = self.bounds(layer);
        if old.is_empty() {
            return 0;
        }
        let map = |x: f32, y: f32| (a * x + c * y + e, b * x + d * y + f);
        let mut nr = Rect::EMPTY;
        for (x, y) in [(old.x0, old.y0), (old.x1, old.y0), (old.x0, old.y1), (old.x1, old.y1)] {
            let (u, v) = map(x as f32, y as f32);
            nr = nr.union(&Rect { x0: u.floor() as i32, y0: v.floor() as i32, x1: u.floor() as i32 + 1, y1: v.floor() as i32 + 1 });
        }
        let nr = nr.grow(1).clamp(self.w as i32, self.h as i32);
        let ow = (old.x1 - old.x0) as usize;
        let oh = (old.y1 - old.y0) as usize;
        let (w, h) = (self.w, self.h);
        let shift = (a - 1.0).abs() < 1e-5 && b.abs() < 1e-5 && c.abs() < 1e-5 && (d - 1.0).abs() < 1e-5 && (e - e.round()).abs() < 1e-4 && (f - f.round()).abs() < 1e-4;
        self.edit(layer, old.union(&nr), |px, _, all| {
            // Cópia do original (pré-multiplicada) e limpa a área toda.
            let mut src = vec![0f32; ow * oh * 4];
            let mut raw = vec![0u8; ow * oh * 4];
            for y in 0..oh {
                for x in 0..ow {
                    let i = ((old.y0 as usize + y) * w + old.x0 as usize + x) * 4;
                    let o = (y * ow + x) * 4;
                    raw[o..o + 4].copy_from_slice(&px[i..i + 4]);
                    let al = px[i + 3] as f32 / 255.0;
                    src[o] = px[i] as f32 * al;
                    src[o + 1] = px[i + 1] as f32 * al;
                    src[o + 2] = px[i + 2] as f32 * al;
                    src[o + 3] = px[i + 3] as f32;
                }
            }
            for y in all.y0 as usize..all.y1 as usize {
                px[(y * w + all.x0 as usize) * 4..(y * w + all.x1 as usize) * 4].fill(0);
            }
            if nr.is_empty() {
                return;
            }
            if shift {
                let (dx, dy) = (e.round() as i32, f.round() as i32);
                for y in 0..oh as i32 {
                    let ty = old.y0 + y + dy;
                    if ty < 0 || ty >= h as i32 {
                        continue;
                    }
                    for x in 0..ow as i32 {
                        let tx = old.x0 + x + dx;
                        if tx < 0 || tx >= w as i32 {
                            continue;
                        }
                        let o = ((y as usize) * ow + x as usize) * 4;
                        let i = (ty as usize * w + tx as usize) * 4;
                        px[i..i + 4].copy_from_slice(&raw[o..o + 4]);
                    }
                }
                return;
            }
            let fetch = |x: i32, y: i32, k: usize| -> f32 {
                if x < 0 || y < 0 || x >= ow as i32 || y >= oh as i32 {
                    0.0
                } else {
                    src[(y as usize * ow + x as usize) * 4 + k]
                }
            };
            for y in nr.y0..nr.y1 {
                for x in nr.x0..nr.x1 {
                    let (px_, py_) = (x as f32 + 0.5 - e, y as f32 + 0.5 - f);
                    let u = (d * px_ - c * py_) / det - 0.5 - old.x0 as f32;
                    let v = (-b * px_ + a * py_) / det - 0.5 - old.y0 as f32;
                    if u < -1.0 || v < -1.0 || u > ow as f32 || v > oh as f32 {
                        continue;
                    }
                    let (x0, y0) = (u.floor() as i32, v.floor() as i32);
                    let (fx, fy) = (u - x0 as f32, v - y0 as f32);
                    let mut acc = [0f32; 4];
                    for (k, s) in acc.iter_mut().enumerate() {
                        let top = fetch(x0, y0, k) * (1.0 - fx) + fetch(x0 + 1, y0, k) * fx;
                        let bot = fetch(x0, y0 + 1, k) * (1.0 - fx) + fetch(x0 + 1, y0 + 1, k) * fx;
                        *s = top * (1.0 - fy) + bot * fy;
                    }
                    if acc[3] < 0.5 {
                        continue;
                    }
                    let al = acc[3] / 255.0;
                    let i = (y as usize * w + x as usize) * 4;
                    px[i] = (acc[0] / al).round().clamp(0.0, 255.0) as u8;
                    px[i + 1] = (acc[1] / al).round().clamp(0.0, 255.0) as u8;
                    px[i + 2] = (acc[2] / al).round().clamp(0.0, 255.0) as u8;
                    px[i + 3] = acc[3].round().clamp(0.0, 255.0) as u8;
                }
            }
        })
    }

    /// [id, x, y, largura, altura] de cada camada que mudou desde a última chamada.
    pub fn take_dirty(&mut self) -> Vec<i32> {
        let mut out = Vec::new();
        for l in &mut self.layers {
            let d = l.dirty.clamp(self.w as i32, self.h as i32);
            if !d.is_empty() {
                out.extend_from_slice(&[l.id as i32, d.x0, d.y0, d.x1 - d.x0, d.y1 - d.y0]);
            }
            l.dirty = Rect::EMPTY;
        }
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn dab(x: f32, y: f32) -> Dab {
        Dab { x, y, radius: 6.0, alpha: 1.0, arc: 0.0 }
    }

    #[test]
    fn traco_e_desfazer_por_blocos() {
        let mut d = Doc::new(200, 150);
        d.add_layer(1);
        d.add_layer(2);
        d.begin(1, [10, 20, 30], Mode::Paint, 1.0);
        d.stamp(&[dab(20.0, 20.0), dab(150.0, 120.0)]);
        let rec = d.commit();
        assert!(rec > 0);
        let i = d.index(1).unwrap();
        assert_eq!(&d.layers[i].px[(20 * 200 + 20) * 4..(20 * 200 + 20) * 4 + 4], &[10, 20, 30, 255]);
        assert!(d.layers[d.index(2).unwrap()].px.iter().all(|&v| v == 0), "a outra camada não muda");
        assert!(d.undo(rec));
        assert!(d.layers[i].px.iter().all(|&v| v == 0));
        assert!(!d.undo(rec), "não desfaz duas vezes");
    }

    #[test]
    fn cancelar_e_rebobinar() {
        let mut d = Doc::new(100, 100);
        d.add_layer(1);
        d.begin(1, [0, 0, 0], Mode::Paint, 1.0);
        d.stamp(&[dab(50.0, 50.0)]);
        d.rewind();
        assert!(d.layers[0].px.iter().all(|&v| v == 0));
        d.stamp(&[dab(10.0, 10.0)]);
        d.cancel();
        assert!(d.layers[0].px.iter().all(|&v| v == 0));
    }

    #[test]
    fn borracha_volta_ao_desfazer() {
        let mut d = Doc::new(100, 100);
        d.add_layer(1);
        d.begin(1, [0, 0, 0], Mode::Paint, 1.0);
        d.stamp(&[dab(50.0, 50.0)]);
        d.commit();
        let before = d.layers[0].px.clone();
        d.begin(1, [0, 0, 0], Mode::Erase, 1.0);
        d.stamp(&[dab(50.0, 50.0)]);
        let rec = d.commit();
        assert_eq!(d.layers[0].px[(50 * 100 + 50) * 4 + 3], 0);
        d.undo(rec);
        assert_eq!(d.layers[0].px, before);
    }

    #[test]
    fn orcamento_tira_as_mais_antigas() {
        let mut d = Doc::new(256, 256);
        d.add_layer(1);
        d.budget = TILE_BYTES * 3;
        let mut recs = Vec::new();
        for k in 0..4 {
            d.begin(1, [0, 0, 0], Mode::Paint, 1.0);
            d.stamp(&[dab(20.0 + k as f32 * 64.0, 20.0)]);
            recs.push(d.commit());
        }
        assert!(!d.has_record(recs[0]));
        assert!(d.has_record(recs[3]));
        assert!(d.used_bytes() <= TILE_BYTES * 3);
    }

    #[test]
    fn bordas_que_nao_fecham_um_bloco() {
        // 70×70: o bloco da direita/baixo é cortado.
        let mut d = Doc::new(70, 70);
        d.add_layer(1);
        d.begin(1, [255, 0, 0], Mode::Paint, 1.0);
        d.stamp(&[dab(66.0, 66.0)]);
        let rec = d.commit();
        assert!(d.layers[0].px[(66 * 70 + 66) * 4 + 3] > 0);
        d.undo(rec);
        assert!(d.layers[0].px.iter().all(|&v| v == 0));
    }

    fn alpha(d: &Doc, layer: u32, x: usize, y: usize) -> u8 {
        d.layers[d.index(layer).unwrap()].px[(y * d.w + x) * 4 + 3]
    }

    #[test]
    fn recortar_ler_e_colar() {
        let mut d = Doc::new(100, 100);
        d.add_layer(1);
        d.add_layer(2);
        d.begin(1, [9, 8, 7], Mode::Paint, 1.0);
        d.stamp(&[dab(30.0, 30.0), dab(70.0, 70.0)]);
        d.commit();
        let mut mask = vec![0u8; 100 * 100];
        let r = Rect { x0: 50, y0: 50, x1: 90, y1: 90 };
        for y in 50..90 {
            for x in 50..90 {
                mask[y * 100 + x] = 1;
            }
        }
        let img = d.read_mask(1, &mask, r);
        assert_eq!(img.len(), 40 * 40 * 4);
        let cut = d.cut_mask(1, &mask, r);
        assert_eq!(alpha(&d, 1, 70, 70), 0);
        assert!(alpha(&d, 1, 30, 30) > 0, "o resto fica");
        d.put(2, 50, 50, 40, 40, &img);
        assert_eq!(&d.layers[1].px[(70 * 100 + 70) * 4..(70 * 100 + 70) * 4 + 4], &[9, 8, 7, 255]);
        assert_eq!(d.bounds(2), Rect { x0: 64, y0: 64, x1: 76, y1: 76 });
        d.undo(cut);
        assert!(alpha(&d, 1, 70, 70) > 0);
    }

    #[test]
    fn girar_e_mover() {
        let mut d = Doc::new(120, 120);
        d.add_layer(1);
        // Barra horizontal de 40×4 em (40..80, 58..62).
        let i = d.index(1).unwrap();
        for y in 58..62 {
            for x in 40..80 {
                d.layers[i].px[(y * 120 + x) * 4..(y * 120 + x) * 4 + 4].copy_from_slice(&[200, 0, 0, 255]);
            }
        }
        let before = d.layers[i].px.clone();
        // Translação inteira: cópia exata.
        assert_eq!(d.bounds(1), Rect { x0: 40, y0: 58, x1: 80, y1: 62 });
        let rec = d.transform(1, [1.0, 0.0, 0.0, 1.0, 10.0, -5.0]);
        assert!(rec > 0);
        assert_eq!(d.bounds(1), Rect { x0: 50, y0: 53, x1: 90, y1: 57 });
        assert_eq!(&d.layers[i].px[(55 * 120 + 60) * 4..(55 * 120 + 60) * 4 + 4], &[200, 0, 0, 255]);
        d.undo(rec);
        assert_eq!(d.layers[i].px, before);
        // 90° em volta de (60, 60): vira vertical.
        let (s, c) = (1.0f32, 0.0f32);
        let (cx, cy) = (60.0, 60.0);
        let m = [c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy];
        d.transform(1, m);
        let b = d.bounds(1);
        assert!((b.x1 - b.x0) <= 6 && (b.y1 - b.y0) >= 39, "{b:?}");
        assert!(alpha(&d, 1, 60, 45) > 200 && alpha(&d, 1, 75, 60) == 0);
        assert_eq!(d.transform(1, [0.0; 6]), 0, "matriz sem inversa não faz nada");
    }

    #[test]
    fn copiar_camada() {
        let mut d = Doc::new(80, 80);
        d.add_layer(1);
        d.begin(1, [0, 0, 0], Mode::Paint, 1.0);
        d.stamp(&[dab(40.0, 40.0)]);
        d.commit();
        d.copy_layer(1, 7);
        assert_eq!(d.layers[d.index(7).unwrap()].px, d.layers[0].px);
        let dirty = d.take_dirty();
        assert!(dirty.chunks(5).any(|c| c[0] == 7));
        assert!(d.take_dirty().is_empty());
    }
}
