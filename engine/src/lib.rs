//! Motor do Animô, compilado para WebAssembly.
//!
//! Fase 1: o traço. `stroke` transforma os pontos da caneta em carimbos do
//! pincel (pressão, estabilizador de corda, curva e afinamento); `raster`
//! pinta esses carimbos na folha. As próximas fases colocam aqui o balde (F2),
//! a malha dos ossos (F5) e o lip sync (F6).

pub mod raster;
pub mod stroke;

use raster::{Mode, Sheet};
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
const MAX_SNAPSHOTS: usize = 8;

/// Uma folha com traços. O app guarda os traços; o motor guarda os pixels.
#[wasm_bindgen]
pub struct Drawing {
    sheet: Sheet,
    builder: Option<StrokeBuilder>,
    color: [u8; 3],
    mode: Mode,
    points: Vec<f32>,
    dabs: Vec<Dab>,
    snapshots: Vec<(u32, Vec<u8>)>,
}

#[wasm_bindgen]
impl Drawing {
    #[wasm_bindgen(constructor)]
    pub fn new(width: u32, height: u32) -> Drawing {
        let (w, h) = (width.clamp(1, 8192) as usize, height.clamp(1, 8192) as usize);
        Drawing { sheet: Sheet::new(w, h), builder: None, color: [0; 3], mode: Mode::Paint, points: Vec::new(), dabs: Vec::new(), snapshots: Vec::new() }
    }

    pub fn width(&self) -> u32 {
        self.sheet.w as u32
    }

    pub fn height(&self) -> u32 {
        self.sheet.h as u32
    }

    /// Endereço da imagem RGBA que a tela mostra, na memória do WebAssembly.
    pub fn preview_ptr(&self) -> u32 {
        self.sheet.preview.as_ptr() as u32
    }

    /// Começa um traço. `params` segue a ordem de PARAMS_LEN.
    pub fn begin_stroke(&mut self, r: u8, g: u8, b: u8, erase: bool, params: &[f32]) {
        let p = params_from(params);
        self.color = [r, g, b];
        self.mode = if erase { Mode::Erase } else { Mode::Paint };
        self.sheet.begin(self.color, self.mode, p.hardness);
        self.builder = Some(StrokeBuilder::new(p));
        self.points.clear();
    }

    /// Pontos novos, em trios [x, y, pressão] nas coordenadas da folha.
    pub fn add_points(&mut self, pts: &[f32]) {
        let Some(b) = self.builder.as_mut() else { return };
        self.dabs.clear();
        for c in pts.chunks_exact(3) {
            self.points.extend_from_slice(c);
            b.push(c[0], c[1], c[2], &mut self.dabs);
        }
        self.sheet.stamp(&self.dabs);
    }

    /// Termina o traço: refaz com as duas pontas afinadas e grava na folha.
    pub fn end_stroke(&mut self) {
        let Some(b) = self.builder.take() else { return };
        let params = *b.params();
        self.sheet.cancel();
        self.sheet.begin(self.color, self.mode, params.hardness);
        let dabs = dabs_for(&self.points, params, true);
        self.sheet.stamp(&dabs);
        self.sheet.commit();
        self.points.clear();
    }

    pub fn cancel_stroke(&mut self) {
        if self.builder.take().is_some() {
            self.sheet.cancel();
        }
        self.points.clear();
    }

    /// Desenha um traço inteiro de uma vez (abrir projeto, desfazer).
    pub fn draw_stroke(&mut self, r: u8, g: u8, b: u8, erase: bool, params: &[f32], pts: &[f32]) {
        self.cancel_stroke();
        let p = params_from(params);
        let mode = if erase { Mode::Erase } else { Mode::Paint };
        self.sheet.begin([r, g, b], mode, p.hardness);
        let dabs = dabs_for(pts, p, true);
        self.sheet.stamp(&dabs);
        self.sheet.commit();
    }

    /// Área que mudou desde a última chamada: [x, y, largura, altura], ou vazio.
    pub fn take_dirty(&mut self) -> Vec<i32> {
        let d = self.sheet.take_dirty();
        if d.is_empty() { Vec::new() } else { vec![d.x0, d.y0, d.x1 - d.x0, d.y1 - d.y0] }
    }

    pub fn clear(&mut self) {
        self.cancel_stroke();
        self.sheet.clear();
    }

    /// Guarda uma cópia da folha marcada com `id` (o número de traços até ali).
    pub fn save_snapshot(&mut self, id: u32) {
        self.snapshots.retain(|(i, _)| *i != id);
        if self.snapshots.len() >= MAX_SNAPSHOTS {
            self.snapshots.remove(0);
        }
        self.snapshots.push((id, self.sheet.layer.clone()));
    }

    /// Volta para a cópia mais recente com id ≤ `id`. Devolve o id usado, ou -1 (folha em branco).
    pub fn restore_snapshot(&mut self, id: u32) -> i32 {
        self.cancel_stroke();
        let best = self.snapshots.iter().filter(|(i, _)| *i <= id).max_by_key(|(i, _)| *i).map(|(i, _)| *i);
        match best.and_then(|i| self.snapshots.iter().find(|(s, _)| *s == i)) {
            Some((i, data)) => {
                self.sheet.load_layer(data);
                *i as i32
            }
            None => {
                self.sheet.clear();
                -1
            }
        }
    }

    /// Esquece as cópias depois de `id` (o histórico mudou de rumo).
    pub fn drop_snapshots_after(&mut self, id: u32) {
        self.snapshots.retain(|(i, _)| *i <= id);
    }

    /// Quantos carimbos o traço atual já tem (para os testes e o medidor).
    pub fn current_points(&self) -> u32 {
        (self.points.len() / 3) as u32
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

    fn alpha_at(d: &Drawing, x: usize, y: usize) -> u8 {
        d.sheet.layer[(y * d.sheet.w + x) * 4 + 3]
    }

    #[test]
    fn ao_vivo_igual_a_refeito() {
        let mut live = Drawing::new(120, 100);
        live.begin_stroke(0, 0, 0, false, &PARAMS);
        for c in stroke_pts().chunks(9) {
            live.add_points(c);
        }
        live.end_stroke();
        let mut batch = Drawing::new(120, 100);
        batch.draw_stroke(0, 0, 0, false, &PARAMS, &stroke_pts());
        assert_eq!(live.sheet.layer, batch.sheet.layer);
        assert!(alpha_at(&live, 50, 50) > 200);
    }

    #[test]
    fn desfazer_com_copias() {
        let mut d = Drawing::new(120, 100);
        d.save_snapshot(0);
        d.draw_stroke(0, 0, 0, false, &PARAMS, &stroke_pts());
        d.save_snapshot(1);
        let one = d.sheet.layer.clone();
        let other: Vec<f32> = (0..30).flat_map(|i| [10.0 + i as f32 * 3.0, 80.0, 0.8]).collect();
        d.draw_stroke(0, 0, 0, false, &PARAMS, &other);
        assert_eq!(d.restore_snapshot(1), 1);
        assert_eq!(d.sheet.layer, one);
        assert_eq!(d.restore_snapshot(0), 0);
        assert!(d.sheet.layer.iter().all(|&v| v == 0));
        d.drop_snapshots_after(0);
        assert_eq!(d.restore_snapshot(5), 0);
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
        let mut d = Drawing::new(120, 100);
        d.draw_stroke(0, 0, 0, false, &PARAMS, &stroke_pts());
        assert!(alpha_at(&d, 50, 50) > 200);
        let erase = [12.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.15];
        d.draw_stroke(0, 0, 0, true, &erase, &[50.0, 50.0, 1.0]);
        assert_eq!(alpha_at(&d, 50, 50), 0);
    }
}
