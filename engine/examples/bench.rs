// Mede o tempo do traço numa folha 1920×1080: cargo run --release --example bench
use animo_engine::Drawing;
use std::time::Instant;

fn main() {
    let mut d = Drawing::new(1920, 1080);
    let params = [12.0f32, 0.8, 1.0, 0.3, 1.0, 8.0, 20.0, 0.12];
    // 4 segundos de caneta a 240 pontos por segundo, rabiscando a folha inteira.
    let pts: Vec<f32> = (0..960).flat_map(|i| {
        let t = i as f32 / 960.0;
        [100.0 + 1700.0 * t, 540.0 + 400.0 * (t * 40.0).sin(), 0.5 + 0.5 * (t * 7.0).sin().abs()]
    }).collect();
    d.begin_stroke(0, 0, 0, false, &params);
    let t0 = Instant::now();
    let mut worst = 0f64;
    for c in pts.chunks(3 * 4) {
        let t = Instant::now();
        d.add_points(c);
        let _ = d.take_dirty();
        worst = worst.max(t.elapsed().as_secs_f64() * 1000.0);
    }
    let live = t0.elapsed().as_secs_f64() * 1000.0;
    let t1 = Instant::now();
    d.end_stroke();
    let end = t1.elapsed().as_secs_f64() * 1000.0;
    println!("ao vivo: {live:.1} ms no total, pior evento {worst:.2} ms; fim do traço: {end:.1} ms");
}
