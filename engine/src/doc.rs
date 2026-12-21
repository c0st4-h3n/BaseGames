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
