//! Motor do Animô.
//!
//! Na Fase 0 o motor só prova o caminho Rust → WebAssembly → React.
//! As próximas fases colocam aqui o traço (F1), o balde (F2), a malha dos
//! ossos (F5) e o lip sync (F6).

use wasm_bindgen::prelude::*;

/// Versão do motor, mostrada em Ajustes › Sobre.
#[wasm_bindgen]
pub fn engine_version() -> String {
    env!("CARGO_PKG_VERSION").to_string()
}

/// Comprimento de uma polilinha dada como [x0, y0, x1, y1, …].
///
/// É a primeira conta real do motor: o teste da S Pen usa para medir
/// quanto a caneta andou, e a Fase 1 reaproveita na suavização do traço.
#[wasm_bindgen]
pub fn polyline_length(points: &[f32]) -> f32 {
    points
        .chunks_exact(2)
        .zip(points.chunks_exact(2).skip(1))
        .map(|(a, b)| ((b[0] - a[0]).powi(2) + (b[1] - a[1]).powi(2)).sqrt())
        .sum()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn versao_vem_do_cargo() {
        assert_eq!(engine_version(), "0.1.0");
    }

    #[test]
    fn comprimento_da_polilinha() {
        assert_eq!(polyline_length(&[]), 0.0);
        assert_eq!(polyline_length(&[3.0, 4.0]), 0.0);
        assert_eq!(polyline_length(&[0.0, 0.0, 3.0, 4.0]), 5.0);
        assert_eq!(polyline_length(&[0.0, 0.0, 3.0, 4.0, 3.0, 10.0]), 11.0);
        // Coordenada solta no fim é ignorada.
        assert_eq!(polyline_length(&[0.0, 0.0, 3.0, 4.0, 9.0]), 5.0);
    }
}
