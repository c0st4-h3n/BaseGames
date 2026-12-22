//! Motor do Animô, compilado para WebAssembly.
//!
//! - `stroke`: dos pontos da caneta aos carimbos do pincel (pressão, corda, curva, pontas);
//! - `raster`: carimbo e mistura de cor num pixel;
//! - `doc`: as camadas, o traço ao vivo e o desfazer por blocos;
//! - `fill`: o balde (tolerância, fechar falhas, expandir);
//! - `select`: a seleção do Laço, para separar o personagem em partes;
//! - `warp`: a malha dos ossos (o desenho que dobra no cotovelo).
//!
//! Próxima fase: o lip sync (F6).

pub mod doc;
pub mod fill;
pub mod raster;
pub mod select;
pub mod stroke;
pub mod warp;

use doc::Doc;
use fill::{FillOpts, from_runs, region, to_runs};
use raster::{Mode, Rect, over};
use select::Selector;
use stroke::{BrushParams, Dab, StrokeBuilder, dabs_for};
use wasm_bindgen::prelude::*;

/// Versão do motor, mostrada em Ajustes › Sobre.
#[wasm_bindgen]
pub fn engine_version() -> String {
    env!("CARGO_PKG_VERSION").to_string()
}

/// Comprimento de uma polilinha dada como [x0, y0, x1, y1, …].
#[wasm_bindgen]
pub fn polyline_length(points: &[f32]) -> f32 {
    points
        .chunks_exact(2)
        .zip(points.chunks_exact(2).skip(1))
        .map(|(a, b)| ((b[0] - a[0]).powi(2) + (b[1] - a[1]).powi(2)).sqrt())
        .sum()
}

/// Ordem dos parâmetros do pincel no Float32Array que vem do app.
pub const PARAMS_LEN: usize = 8;

fn params_from(p: &[f32]) -> BrushParams {
    let g = |i: usize, d: f32| p.get(i).copied().filter(|v| v.is_finite()).unwrap_or(d);
    let d = BrushParams::default();
    BrushParams {
        radius: g(0, d.radius).clamp(0.25, 400.0),
        hardness: g(1, d.hardness).clamp(0.0, 1.0),
        opacity: g(2, d.opacity).clamp(0.0, 1.0),
        min_size: g(3, d.min_size).clamp(0.0, 1.0),
        min_opacity: g(4, d.min_opacity).clamp(0.0, 1.0),
        rope: g(5, d.rope).clamp(0.0, 500.0),
        taper: g(6, d.taper).clamp(0.0, 2000.0),
        spacing: g(7, d.spacing).clamp(0.02, 2.0),
    }
}

/// Cópias da folha para desfazer rápido. Com uma a cada 8 traços (o app decide),
/// desfazer nunca redesenha mais de 7 traços. 8 cópias de 1920×1080 ≈ 66 MB.
/// Uma cena: as camadas de um projeto. O app guarda os traços e os baldes
/// (como dados); a cena guarda os pixels e as cópias para desfazer.
#[wasm_bindgen]
pub struct Scene {
    doc: Doc,
    builder: Option<StrokeBuilder>,
    points: Vec<f32>,
    dabs: Vec<Dab>,
    /// Área do último cálculo do balde (1 = entra) e onde ela está.
    fill: Vec<u8>,
    fill_rect: Rect,
    /// Prévia do balde em RGBA, para a tela.
    overlay: Vec<u8>,
    /// Imagem combinada de várias camadas, para o balde enxergar "todas".
    sample: Vec<u8>,
    /// Seleção do Laço (as áreas do desenho que foi olhado).
    sel: Option<Selector>,
    /// Última parte dobrada pela malha dos ossos (RGBA da área dela).
    warped: Vec<u8>,
}

#[wasm_bindgen]
impl Scene {
    #[wasm_bindgen(constructor)]
    pub fn new(width: u32, height: u32) -> Scene {
        let (w, h) = (width.clamp(1, 8192) as usize, height.clamp(1, 8192) as usize);
        Scene { doc: Doc::new(w, h), builder: None, points: Vec::new(), dabs: Vec::new(), fill: Vec::new(), fill_rect: Rect::EMPTY, overlay: Vec::new(), sample: Vec::new(), sel: None, warped: Vec::new() }
    }

    pub fn width(&self) -> u32 {
        self.doc.w as u32
    }

    pub fn height(&self) -> u32 {
        self.doc.h as u32
    }

    /* --- camadas --- */

    pub fn add_layer(&mut self, id: u32) -> bool {
        self.doc.add_layer(id)
    }

    pub fn remove_layer(&mut self, id: u32) {
        self.builder = None;
        self.doc.remove_layer(id);
    }

    pub fn has_layer(&self, id: u32) -> bool {
        self.doc.index(id).is_some()
    }

    pub fn copy_layer(&mut self, src: u32, dst: u32) -> bool {
        self.doc.copy_layer(src, dst)
    }

    pub fn clear_layer(&mut self, id: u32) {
        self.builder = None;
        self.doc.clear_layer(id);
    }

    /// Endereço dos pixels RGBA da camada na memória do WebAssembly (0 se não existe).
    pub fn layer_ptr(&self, id: u32) -> u32 {
        self.doc.index(id).map(|i| self.doc.layers[i].px.as_ptr() as u32).unwrap_or(0)
    }

    /// [id, x, y, largura, altura] de cada camada que mudou.
    pub fn take_dirty(&mut self) -> Vec<i32> {
        self.doc.take_dirty()
    }

    /* --- traço --- */

    /// Começa um traço na camada. `params` segue a ordem de PARAMS_LEN.
    pub fn begin_stroke(&mut self, layer: u32, r: u8, g: u8, b: u8, erase: bool, params: &[f32]) -> bool {
        let p = params_from(params);
        let mode = if erase { Mode::Erase } else { Mode::Paint };
        self.points.clear();
        if !self.doc.begin(layer, [r, g, b], mode, p.hardness) {
            self.builder = None;
            return false;
        }
        self.builder = Some(StrokeBuilder::new(p));
        true
    }

    /// Pontos novos, em trios [x, y, pressão] nas coordenadas da folha.
    pub fn add_points(&mut self, pts: &[f32]) {
        let Some(b) = self.builder.as_mut() else { return };
        self.dabs.clear();
        for c in pts.chunks_exact(3) {
            self.points.extend_from_slice(c);
            b.push(c[0], c[1], c[2], &mut self.dabs);
        }
        self.doc.stamp(&self.dabs);
    }

    /// Termina o traço: refaz com as duas pontas afinadas e grava. Devolve o número para desfazer.
    pub fn end_stroke(&mut self) -> u32 {
        let Some(b) = self.builder.take() else { return 0 };
        let params = *b.params();
        self.doc.rewind();
        let dabs = dabs_for(&self.points, params, true);
        self.doc.stamp(&dabs);
        self.points.clear();
        self.doc.commit()
    }

    pub fn cancel_stroke(&mut self) {
        self.builder = None;
        self.points.clear();
        self.doc.cancel();
    }

    /// Desenha um traço inteiro de uma vez (abrir projeto, refazer).
    pub fn draw_stroke(&mut self, layer: u32, r: u8, g: u8, b: u8, erase: bool, params: &[f32], pts: &[f32]) -> u32 {
        self.cancel_stroke();
        let p = params_from(params);
        let mode = if erase { Mode::Erase } else { Mode::Paint };
        if !self.doc.begin(layer, [r, g, b], mode, p.hardness) {
            return 0;
        }
        let dabs = dabs_for(pts, p, true);
        self.doc.stamp(&dabs);
        self.doc.commit()
    }

    pub fn current_points(&self) -> u32 {
        (self.points.len() / 3) as u32
    }

    /* --- balde --- */

    /// Calcula a área do balde olhando as camadas `sample` (de baixo para cima).
    /// Devolve [x, y, largura, altura, área, encostou_na_borda] ou vazio se não enche nada.
    pub fn fill_preview(&mut self, sample: &[u32], x: f32, y: f32, tolerance: f32, gap: f32, expand: f32) -> Vec<i32> {
        self.cancel_stroke();
        let (w, h) = (self.doc.w, self.doc.h);
        self.fill_rect = Rect::EMPTY;
        if x < 0.0 || y < 0.0 || x >= w as f32 || y >= h as f32 {
            return Vec::new();
        }
        let img = self.sampled(sample);
        if self.fill.len() != w * h {
            self.fill = vec![0; w * h];
        }
        let o = FillOpts { tolerance: tolerance.clamp(0.0, 1.0), gap: gap.clamp(0.0, 64.0), expand: expand.clamp(0.0, 16.0) };
        let img: &[u8] = match img {
            Some(i) => &self.doc.layers[i].px,
            None => &self.sample,
        };
        match region(img, w, h, x as usize, y as usize, o, &mut self.fill) {
            Some(info) => {
                self.fill_rect = info.rect;
                let r = info.rect;
                vec![r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, info.area as i32, info.border as i32]
            }
            None => Vec::new(),
        }
    }

    /// O pixel (x, y) entra no último cálculo do balde?
    pub fn fill_contains(&self, x: f32, y: f32) -> bool {
        let (w, h) = (self.doc.w, self.doc.h);
        if x < 0.0 || y < 0.0 || x >= w as f32 || y >= h as f32 || self.fill.len() != w * h {
            return false;
        }
        self.fill[y as usize * w + x as usize] != 0
    }

    /// Pinta a prévia (RGBA, do tamanho da folha) com a cor e devolve o endereço dela.
    pub fn fill_overlay(&mut self, r: u8, g: u8, b: u8, a: u8) -> u32 {
        let (w, h) = (self.doc.w, self.doc.h);
        if self.overlay.len() != w * h * 4 {
            self.overlay = vec![0; w * h * 4];
        } else {
            self.overlay.fill(0);
        }
        let fr = self.fill_rect;
        if !fr.is_empty() {
            for y in fr.y0 as usize..fr.y1 as usize {
                for x in fr.x0 as usize..fr.x1 as usize {
                    let i = y * w + x;
                    if self.fill[i] != 0 {
                        self.overlay[i * 4..i * 4 + 4].copy_from_slice(&[r, g, b, a]);
                    }
                }
            }
        }
        self.overlay.as_ptr() as u32
    }

    /// Aplica o último cálculo do balde na camada. Devolve o número para desfazer.
    pub fn fill_commit(&mut self, layer: u32, r: u8, g: u8, b: u8) -> u32 {
        let rect = self.fill_rect;
        let fill = std::mem::take(&mut self.fill);
        let rec = self.doc.fill_mask(layer, &fill, rect, [r, g, b]);
        self.fill = fill;
        rec
    }

    /// O último cálculo do balde em trechos [y, x0, x1, …], para salvar.
    pub fn fill_runs(&self) -> Vec<u32> {
        if self.fill.len() != self.doc.w * self.doc.h {
            return Vec::new();
        }
        to_runs(&self.fill, self.doc.w, self.fill_rect)
    }

    /// Aplica um balde salvo (abrir projeto, refazer).
    pub fn apply_runs(&mut self, layer: u32, r: u8, g: u8, b: u8, runs: &[u32]) -> u32 {
        let (w, h) = (self.doc.w, self.doc.h);
        let mut mask = vec![0u8; w * h];
        let rect = from_runs(runs, w, h, &mut mask);
        self.doc.fill_mask(layer, &mask, rect, [r, g, b])
    }

    /* --- laço e partes --- */

    /// Olha as camadas `sample` e divide o desenho em áreas. Devolve quantas áreas achou.
    pub fn sel_begin(&mut self, sample: &[u32], gap: f32) -> u32 {
        self.cancel_stroke();
        let (w, h) = (self.doc.w, self.doc.h);
        let img = match self.sampled(sample) {
            Some(i) => &self.doc.layers[i].px,
            None => &self.sample,
        };
        let s = Selector::new(img, w, h, gap.clamp(0.0, 64.0));
        let n = s.regions.len() as u32;
        self.sel = Some(s);
        n
    }

    pub fn sel_active(&self) -> bool {
        self.sel.is_some()
    }

    /// Esquece a seleção (e a memória dela).
    pub fn sel_end(&mut self) {
        self.sel = None;
    }

    /// Toque: 1 = entrou, -1 = saiu, 0 = nada.
    pub fn sel_tap(&mut self, x: f32, y: f32) -> i32 {
        match self.sel.as_mut() {
            Some(s) if x >= 0.0 && y >= 0.0 => s.tap(x as usize, y as usize),
            _ => 0,
        }
    }

    /// Número da área em (x, y): > 0 área, 0 fundo, -1 linha (para saber que dúvida foi tocada).
    pub fn sel_label(&self, x: f32, y: f32) -> i32 {
        match self.sel.as_ref() {
            Some(s) if x >= 0.0 && y >= 0.0 && (x as usize) < s.w && (y as usize) < s.h => s.label[y as usize * s.w + x as usize],
            _ => 0,
        }
    }

    /// Laço [x0, y0, x1, y1, …]. Devolve as áreas para conferir, [x, y, …].
    pub fn sel_lasso(&mut self, poly: &[f32]) -> Vec<f32> {
        self.sel.as_mut().map(|s| s.lasso(poly)).unwrap_or_default()
    }

    pub fn sel_clear(&mut self) {
        if let Some(s) = self.sel.as_mut() {
            s.clear();
        }
    }

    /// [x, y, largura, altura, pixels, partes] da seleção, ou vazio.
    pub fn sel_info(&self) -> Vec<i32> {
        match self.sel.as_ref() {
            Some(s) if s.area > 0 => {
                let r = s.rect;
                vec![r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0, s.area as i32, s.pieces() as i32]
            }
            _ => Vec::new(),
        }
    }

    /// Pinta a seleção na prévia (RGBA do tamanho da folha) e devolve o endereço dela.
    pub fn sel_overlay(&mut self, r: u8, g: u8, b: u8, a: u8) -> u32 {
        let (w, h) = (self.doc.w, self.doc.h);
        if self.overlay.len() != w * h * 4 {
            self.overlay = vec![0; w * h * 4];
        } else {
            self.overlay.fill(0);
        }
        if let Some(s) = self.sel.as_ref() {
            for (i, &m) in s.mask.iter().enumerate() {
                if m != 0 {
                    self.overlay[i * 4..i * 4 + 4].copy_from_slice(&[r, g, b, a]);
                }
            }
        }
        self.overlay.as_ptr() as u32
    }

    /// A seleção em trechos [y, x0, x1, …].
    pub fn sel_runs(&self) -> Vec<u32> {
        match self.sel.as_ref() {
            Some(s) => to_runs(&s.mask, s.w, s.rect),
            None => Vec::new(),
        }
    }

    /// A costura (linha que vai junto mas fechava uma área que fica), em trechos.
    pub fn seam_runs(&self) -> Vec<u32> {
        match self.sel.as_ref() {
            Some(s) => to_runs(&s.seam(), s.w, s.rect),
            None => Vec::new(),
        }
    }

    /// Apaga os trechos da camada. Devolve o número para desfazer.
    pub fn cut_runs(&mut self, layer: u32, runs: &[u32]) -> u32 {
        let (w, h) = (self.doc.w, self.doc.h);
        let mut mask = vec![0u8; w * h];
        let r = from_runs(runs, w, h, &mut mask);
        self.doc.cut_mask(layer, &mask, r)
    }

    /// Os pixels da camada nos trechos, como RGBA do retângulo `runs_bounds`.
    pub fn read_runs(&self, layer: u32, runs: &[u32]) -> Vec<u8> {
        let (w, h) = (self.doc.w, self.doc.h);
        let mut mask = vec![0u8; w * h];
        let r = from_runs(runs, w, h, &mut mask);
        self.doc.read_mask(layer, &mask, r)
    }

    /// [x, y, largura, altura] dos trechos, ou vazio.
    pub fn runs_bounds(&self, runs: &[u32]) -> Vec<i32> {
        let (w, h) = (self.doc.w, self.doc.h);
        let mut r = Rect::EMPTY;
        for c in runs.chunks_exact(3) {
            let (y, a, b) = (c[0] as usize, c[1] as usize, (c[2] as usize).min(w));
            if y < h && a < b {
                r = r.union(&Rect { x0: a as i32, y0: y as i32, x1: b as i32, y1: y as i32 + 1 });
            }
        }
        if r.is_empty() { Vec::new() } else { vec![r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0] }
    }

    /// Cola uma imagem RGBA por cima, com o canto em (x, y). Devolve o número para desfazer.
    pub fn put_pixels(&mut self, layer: u32, x: i32, y: i32, w: u32, h: u32, px: &[u8]) -> u32 {
        self.cancel_stroke();
        self.doc.put(layer, x, y, w as usize, h as usize, px)
    }

    /// [x, y, largura, altura] do que está desenhado na camada, ou vazio.
    pub fn layer_bounds(&self, layer: u32) -> Vec<i32> {
        let r = self.doc.bounds(layer);
        if r.is_empty() { Vec::new() } else { vec![r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0] }
    }

    /// Gira/move a camada pela matriz [a, b, c, d, e, f] do canvas. Devolve o número para desfazer.
    pub fn transform_layer(&mut self, layer: u32, m: &[f32]) -> u32 {
        self.cancel_stroke();
        if m.len() < 6 {
            return 0;
        }
        self.doc.transform(layer, [m[0], m[1], m[2], m[3], m[4], m[5]])
    }

    /* --- malha dos ossos --- */

    /// Pinta a camada esticada pela malha (cantos `from` → `to`, triângulos `tris`)
    /// numa imagem à parte (a camada não muda). Devolve [x, y, largura, altura] da
    /// imagem, em `warp_ptr`, ou vazio.
    pub fn warp_layer(&mut self, layer: u32, from: &[f32], to: &[f32], tris: &[u32]) -> Vec<i32> {
        let Some(i) = self.doc.index(layer) else { return Vec::new() };
        let r = warp::warp(&self.doc.layers[i].px, self.doc.w, self.doc.h, from, to, tris, &mut self.warped);
        if r.is_empty() { Vec::new() } else { vec![r.x0, r.y0, r.x1 - r.x0, r.y1 - r.y0] }
    }

    /// Endereço dos pixels RGBA da última `warp_layer`.
    pub fn warp_ptr(&self) -> u32 {
        self.warped.as_ptr() as u32
    }

    /* --- desfazer --- */

    /// Desfaz a operação `record`. false se a cópia já saiu do orçamento (o app refaz a camada).
    pub fn undo(&mut self, record: u32) -> bool {
        self.builder = None;
        self.doc.undo(record)
    }

    pub fn has_record(&self, record: u32) -> bool {
        self.doc.has_record(record)
    }

    pub fn drop_record(&mut self, record: u32) {
        self.doc.drop_record(record)
    }

    /// Memória das cópias para desfazer, em MB.
    pub fn undo_megabytes(&self) -> f32 {
        self.doc.used_bytes() as f32 / (1 << 20) as f32
    }

    pub fn set_undo_budget_mb(&mut self, mb: u32) {
        self.doc.budget = (mb.max(16) as usize) << 20;
    }
}

impl Scene {
    /// A imagem que o balde/laço olha: a camada (se for uma só) ou a mistura em `self.sample`.
    fn sampled(&mut self, sample: &[u32]) -> Option<usize> {
        let (w, h) = (self.doc.w, self.doc.h);
        let ids: Vec<usize> = sample.iter().filter_map(|&id| self.doc.index(id)).collect();
        if let [one] = ids.as_slice() {
            return Some(*one);
        }
        self.sample.clear();
        self.sample.resize(w * h * 4, 0);
        for &i in &ids {
            let src = &self.doc.layers[i].px;
            for p in 0..w * h {
                if src[p * 4 + 3] > 0 {
                    over(&mut self.sample[p * 4..p * 4 + 4], &src[p * 4..p * 4 + 4]);
                }
            }
        }
        None
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn versao_vem_do_cargo() {
        assert_eq!(engine_version(), env!("CARGO_PKG_VERSION"));
    }

    #[test]
    fn comprimento_da_polilinha() {
        assert_eq!(polyline_length(&[]), 0.0);
        assert_eq!(polyline_length(&[0.0, 0.0, 3.0, 4.0, 3.0, 10.0]), 11.0);
        assert_eq!(polyline_length(&[0.0, 0.0, 3.0, 4.0, 9.0]), 5.0);
    }

    fn stroke_pts() -> Vec<f32> {
        (0..30).flat_map(|i| [10.0 + i as f32 * 3.0, 50.0, 0.8]).collect()
    }

    const PARAMS: [f32; PARAMS_LEN] = [4.0, 0.9, 1.0, 0.3, 1.0, 0.0, 6.0, 0.15];

    fn px(s: &Scene, layer: u32, x: usize, y: usize) -> [u8; 4] {
        let l = &s.doc.layers[s.doc.index(layer).unwrap()].px;
        let o = (y * s.doc.w + x) * 4;
        [l[o], l[o + 1], l[o + 2], l[o + 3]]
    }

    #[test]
    fn ao_vivo_igual_a_refeito() {
        let mut live = Scene::new(120, 100);
        live.add_layer(1);
        live.begin_stroke(1, 0, 0, 0, false, &PARAMS);
        for c in stroke_pts().chunks(9) {
            live.add_points(c);
        }
        live.end_stroke();
        let mut batch = Scene::new(120, 100);
        batch.add_layer(1);
        batch.draw_stroke(1, 0, 0, 0, false, &PARAMS, &stroke_pts());
        assert_eq!(live.doc.layers[0].px, batch.doc.layers[0].px);
        assert!(px(&live, 1, 50, 50)[3] > 200);
    }

    #[test]
    fn desfazer_traco_e_refazer() {
        let mut s = Scene::new(120, 100);
        s.add_layer(1);
        s.draw_stroke(1, 0, 0, 0, false, &PARAMS, &stroke_pts());
        let one = s.doc.layers[0].px.clone();
        let other: Vec<f32> = (0..30).flat_map(|i| [10.0 + i as f32 * 3.0, 80.0, 0.8]).collect();
        let rec = s.draw_stroke(1, 0, 0, 0, false, &PARAMS, &other);
        assert!(s.undo(rec));
        assert_eq!(s.doc.layers[0].px, one);
        s.draw_stroke(1, 0, 0, 0, false, &PARAMS, &other);
        assert_ne!(s.doc.layers[0].px, one);
    }

    #[test]
    fn parametros_estranhos_viram_padrao() {
        let p = params_from(&[f32::NAN, 9.0, -1.0]);
        assert_eq!(p.radius, BrushParams::default().radius);
        assert_eq!(p.hardness, 1.0);
        assert_eq!(p.opacity, 0.0);
    }

    #[test]
    fn borracha_no_desenho() {
        let mut s = Scene::new(120, 100);
        s.add_layer(1);
        s.draw_stroke(1, 0, 0, 0, false, &PARAMS, &stroke_pts());
        assert!(px(&s, 1, 50, 50)[3] > 200);
        let erase = [12.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.15];
        s.draw_stroke(1, 0, 0, 0, true, &erase, &[50.0, 50.0, 1.0]);
        assert_eq!(px(&s, 1, 50, 50)[3], 0);
    }

    #[test]
    fn camada_inexistente_nao_quebra() {
        let mut s = Scene::new(50, 50);
        assert!(!s.begin_stroke(9, 0, 0, 0, false, &PARAMS));
        s.add_points(&[1.0, 1.0, 1.0]);
        assert_eq!(s.end_stroke(), 0);
        assert_eq!(s.layer_ptr(9), 0);
    }

    /// Círculo fechado na camada 1 (linha) e o balde pintando a camada 2 (cor).
    #[test]
    fn balde_na_camada_de_cor() {
        let mut s = Scene::new(120, 120);
        s.add_layer(1);
        s.add_layer(2);
        let ring: Vec<f32> = (0..=64)
            .flat_map(|i| {
                let t = i as f32 / 64.0 * std::f32::consts::TAU;
                [60.0 + 40.0 * t.cos(), 60.0 + 40.0 * t.sin(), 1.0]
            })
            .collect();
        let p = [3.0, 0.9, 1.0, 1.0, 1.0, 0.0, 0.0, 0.12];
        s.draw_stroke(1, 0, 0, 0, false, &p, &ring);
        let info = s.fill_preview(&[1], 60.0, 60.0, 0.2, 4.0, 2.0);
        assert_eq!(info.len(), 6);
        assert_eq!(info[5], 0, "não vazou");
        assert!(s.fill_contains(60.0, 60.0));
        let runs = s.fill_runs();
        let rec = s.fill_commit(2, 250, 200, 0);
        assert_eq!(px(&s, 2, 60, 60), [250, 200, 0, 255]);
        assert_eq!(px(&s, 2, 5, 5)[3], 0);
        assert_eq!(px(&s, 1, 60, 60)[3], 0, "a linha fica limpa");
        // Refazer pelos trechos dá o mesmo resultado.
        let after = s.doc.layers[1].px.clone();
        assert!(s.undo(rec));
        assert!(s.doc.layers[1].px.iter().all(|&v| v == 0));
        s.apply_runs(2, 250, 200, 0, &runs);
        assert_eq!(s.doc.layers[1].px, after);
    }

    #[test]
    fn balde_enxerga_todas_as_camadas() {
        let mut s = Scene::new(60, 60);
        s.add_layer(1);
        s.add_layer(2);
        // Metade esquerda numa camada, parede vertical noutra.
        let wall: Vec<f32> = (0..=20).flat_map(|i| [30.0, i as f32 * 3.0, 1.0]).collect();
        s.draw_stroke(2, 0, 0, 0, false, &[3.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.12], &wall);
        let only1 = s.fill_preview(&[1], 10.0, 30.0, 0.1, 0.0, 0.0);
        assert_eq!(only1[4], 60 * 60, "a camada 1 vazia enche tudo");
        let both = s.fill_preview(&[1, 2], 10.0, 30.0, 0.1, 0.0, 0.0);
        assert!(both[4] < 60 * 30);
    }

    fn ring(cx: f32, cy: f32, r: f32) -> Vec<f32> {
        (0..=72)
            .flat_map(|i| {
                let t = i as f32 / 72.0 * std::f32::consts::TAU;
                [cx + r * t.cos(), cy + r * t.sin(), 1.0]
            })
            .collect()
    }

    /// Separar uma parte: seleciona, lê, recorta a linha e a cor e cola numa camada nova.
    #[test]
    fn separar_parte() {
        let mut s = Scene::new(240, 140);
        for id in [1, 2, 3, 4] {
            s.add_layer(id);
        }
        let p = [2.0, 0.9, 1.0, 1.0, 1.0, 0.0, 0.0, 0.12];
        s.draw_stroke(1, 0, 0, 0, false, &p, &ring(60.0, 70.0, 40.0));
        s.draw_stroke(1, 0, 0, 0, false, &p, &ring(170.0, 70.0, 40.0));
        s.fill_preview(&[1], 60.0, 70.0, 0.2, 4.0, 2.0);
        s.fill_commit(2, 250, 200, 0);
        assert!(s.sel_begin(&[1], 4.0) >= 2);
        assert_eq!(s.sel_tap(60.0, 70.0), 1);
        let info = s.sel_info();
        assert_eq!(info.len(), 6);
        assert_eq!(info[5], 1);
        assert!(info[0] < 22 && info[0] + info[2] > 98 && info[0] + info[2] < 130);
        let runs = s.sel_runs();
        let b = s.runs_bounds(&runs);
        let line = s.read_runs(1, &runs);
        let color = s.read_runs(2, &runs);
        assert_eq!(line.len(), (b[2] * b[3] * 4) as usize);
        s.cut_runs(1, &runs);
        s.cut_runs(2, &runs);
        s.put_pixels(3, b[0], b[1], b[2] as u32, b[3] as u32, &line);
        s.put_pixels(4, b[0], b[1], b[2] as u32, b[3] as u32, &color);
        assert_eq!(px(&s, 4, 60, 70), [250, 200, 0, 255], "a cor foi junto");
        assert_eq!(px(&s, 2, 60, 70)[3], 0);
        assert_eq!(px(&s, 1, 20, 70)[3], 0, "a linha saiu");
        assert!(px(&s, 3, 20, 70)[3] > 100 || px(&s, 3, 21, 70)[3] > 100, "e está na parte");
        assert!(px(&s, 1, 130, 70)[3] > 100 || px(&s, 1, 131, 70)[3] > 100, "o outro círculo fica");
        assert!(s.seam_runs().is_empty(), "círculos separados não deixam costura");
        let lb = s.layer_bounds(3);
        assert!(lb[0] >= b[0] && lb[2] <= b[2]);
        s.sel_end();
        assert!(!s.sel_active());
    }

    /// Um círculo de lápis num traço só: as duas pontas afinam e deixam um
    /// furinho onde se encontram. O padrão do balde (fechar falhas 4 px) segura.
    #[test]
    fn lapis_circle_with_tapered_ends_holds_with_default_gap() {
        for rope in [0.0, 7.45] {
            let mut s = Scene::new(800, 600);
            s.add_layer(1);
            let params = [2.0, 0.55, 0.9, 0.45, 0.3, rope, 12.0, 0.12];
            let mut pts = Vec::new();
            for i in 0..=60 {
                let a = (i as f32) * 6.0f32.to_radians();
                pts.extend_from_slice(&[400.0 + a.cos() * 187.0, 300.0 + a.sin() * 187.0, 0.6]);
            }
            s.draw_stroke(1, 26, 26, 26, false, &params, &pts);
            let open = s.fill_preview(&[1], 400.0, 300.0, 0.2, 0.0, 0.0);
            assert_eq!(open[5], 1, "sem fechar falhas vaza pela junção");
            let r = s.fill_preview(&[1], 400.0, 300.0, 0.2, 4.0, 2.0);
            assert_eq!(r[5], 0, "não encosta na borda (corda {rope})");
            let area = r[4] as f32;
            let circle = std::f32::consts::PI * 187.0 * 187.0;
            assert!(area > circle * 0.9 && area < circle * 1.05, "área {area} perto de {circle}");
        }
    }
}
