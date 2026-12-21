// Mede o traço e o balde numa folha 1920×1080: cargo run --release --example bench
use animo_engine::Scene;
use std::time::Instant;

fn main() {
    let mut s = Scene::new(1920, 1080);
    s.add_layer(1);
    s.add_layer(2);
    let params = [12.0f32, 0.8, 1.0, 0.3, 1.0, 8.0, 20.0, 0.12];
    // 4 segundos de caneta a 240 pontos por segundo, rabiscando a folha inteira.
    let pts: Vec<f32> = (0..960)
        .flat_map(|i| {
            let t = i as f32 / 960.0;
            [100.0 + 1700.0 * t, 540.0 + 400.0 * (t * 40.0).sin(), 0.5 + 0.5 * (t * 7.0).sin().abs()]
        })
        .collect();
    s.begin_stroke(1, 0, 0, 0, false, &params);
    let t0 = Instant::now();
    let mut worst = 0f64;
    for c in pts.chunks(3 * 4) {
        let t = Instant::now();
        s.add_points(c);
        let _ = s.take_dirty();
        worst = worst.max(t.elapsed().as_secs_f64() * 1000.0);
    }
    let live = t0.elapsed().as_secs_f64() * 1000.0;
    let t1 = Instant::now();
    let rec = s.end_stroke();
    let end = t1.elapsed().as_secs_f64() * 1000.0;
    println!("traço ao vivo: {live:.1} ms no total, pior evento {worst:.2} ms; fim do traço: {end:.1} ms");
    let t2 = Instant::now();
    s.undo(rec);
    println!("desfazer: {:.2} ms", t2.elapsed().as_secs_f64() * 1000.0);
    // Círculo grande e balde no meio, com fechar falhas e expandir.
    let ring: Vec<f32> = (0..=400)
        .flat_map(|i| {
            let t = i as f32 / 400.0 * std::f32::consts::TAU;
            [960.0 + 450.0 * t.cos(), 540.0 + 450.0 * t.sin(), 1.0]
        })
        .collect();
    s.draw_stroke(1, 0, 0, 0, false, &[4.0, 0.9, 1.0, 1.0, 1.0, 0.0, 0.0, 0.12], &ring);
    for (gap, expand) in [(0.0, 0.0), (4.0, 2.0), (12.0, 4.0)] {
        let t = Instant::now();
        let info = s.fill_preview(&[1], 960.0, 540.0, 0.2, gap, expand);
        let calc = t.elapsed().as_secs_f64() * 1000.0;
        let t = Instant::now();
        s.fill_commit(2, 240, 200, 0);
        println!("balde (falhas {gap}, expandir {expand}): cálculo {calc:.1} ms, pintar {:.1} ms, área {}", t.elapsed().as_secs_f64() * 1000.0, info[4]);
    }
    let t = Instant::now();
    s.fill_preview(&[1, 2], 960.0, 540.0, 0.2, 4.0, 2.0);
    println!("balde olhando 2 camadas: {:.1} ms", t.elapsed().as_secs_f64() * 1000.0);
}
