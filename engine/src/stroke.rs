//! Do ponto cru da caneta até os "carimbos" (dabs) do pincel.
//!
//! Caminho de cada ponto:
//! 1. pressão suavizada (média móvel exponencial);
//! 2. estabilizador de corda: a ponta do pincel só anda quando a caneta se
//!    afasta mais que o comprimento da corda, o que tira o tremido da mão;
//! 3. curva Catmull-Rom centrípeta entre os pontos estabilizados, para o traço
//!    ficar redondo mesmo com poucos pontos;
//! 4. carimbos espaçados ao longo da curva, com raio e opacidade pela pressão.
//!
//! O mesmo `StrokeBuilder` serve para desenhar ao vivo e para refazer o traço
//! depois (desfazer, abrir o projeto): com os mesmos pontos e parâmetros, ele
//! gera exatamente os mesmos carimbos.

/// Parâmetros de um traço. Ficam salvos junto com os pontos.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct BrushParams {
    /// Raio máximo, em px da folha.
    pub radius: f32,
    /// 0..1: quanto do raio é sólido antes de começar a borda suave.
    pub hardness: f32,
    /// 0..1: opacidade do traço inteiro.
    pub opacity: f32,
    /// 0..1: raio mínimo (com pressão zero), como fração do raio.
    pub min_size: f32,
    /// 0..1: opacidade mínima (com pressão zero), como fração da opacidade.
    pub min_opacity: f32,
    /// Comprimento da corda do estabilizador, em px da folha. 0 = sem corda.
    pub rope: f32,
    /// Comprimento do afinamento em cada ponta, em px da folha. 0 = sem afinar.
    pub taper: f32,
    /// Espaço entre carimbos, como fração do raio.
    pub spacing: f32,
}

impl Default for BrushParams {
    fn default() -> Self {
        Self { radius: 3.0, hardness: 0.8, opacity: 1.0, min_size: 0.2, min_opacity: 1.0, rope: 0.0, taper: 0.0, spacing: 0.12 }
    }
}

/// Um carimbo do pincel na folha.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Dab {
    pub x: f32,
    pub y: f32,
    pub radius: f32,
    pub alpha: f32,
    /// Distância percorrida desde o início do traço.
    pub arc: f32,
}

#[derive(Clone, Copy, Debug, PartialEq)]
struct P {
    x: f32,
    y: f32,
    p: f32,
}

const PRESSURE_EMA: f32 = 0.35;

pub struct StrokeBuilder {
    params: BrushParams,
    /// Pressão suavizada.
    pressure: Option<f32>,
    /// Ponta do pincel (presa à caneta pela corda).
    brush: Option<P>,
    /// Pontos estabilizados ainda usados pela curva (no máximo 4).
    ctrl: Vec<P>,
    /// Quanto falta andar até o próximo carimbo.
    to_next: f32,
    arc: f32,
    last_dab: Option<Dab>,
    started: bool,
}

impl StrokeBuilder {
    pub fn new(params: BrushParams) -> Self {
        Self { params, pressure: None, brush: None, ctrl: Vec::with_capacity(4), to_next: 0.0, arc: 0.0, last_dab: None, started: false }
    }

    pub fn params(&self) -> &BrushParams {
        &self.params
    }

    /// Recebe um ponto cru e devolve os carimbos novos.
    pub fn push(&mut self, x: f32, y: f32, pressure: f32, out: &mut Vec<Dab>) {
        if !x.is_finite() || !y.is_finite() {
            return;
        }
        let raw_p = if pressure.is_finite() { pressure.clamp(0.0, 1.0) } else { 0.5 };
        let p = match self.pressure {
            None => raw_p,
            Some(prev) => prev + (raw_p - prev) * PRESSURE_EMA,
        };
        self.pressure = Some(p);

        let tip = P { x, y, p };
        let moved = match self.brush {
            None => {
                self.brush = Some(tip);
                Some(tip)
            }
            Some(b) => {
                let (dx, dy) = (tip.x - b.x, tip.y - b.y);
                let d = (dx * dx + dy * dy).sqrt();
                if d > self.params.rope {
                    let k = if d > 0.0 { (d - self.params.rope) / d } else { 0.0 };
                    let nb = P { x: b.x + dx * k, y: b.y + dy * k, p };
                    self.brush = Some(nb);
                    Some(nb)
                } else {
                    // A caneta ainda está dentro da corda: o pincel fica, só a pressão anda.
                    self.brush = Some(P { p, ..b });
                    None
                }
            }
        };
        if let Some(pt) = moved {
            self.add_ctrl(pt, out);
        }
    }

    /// Termina o traço: o pincel alcança a ponta da caneta e a curva fecha.
    pub fn finish(&mut self, last_tip: Option<(f32, f32)>, out: &mut Vec<Dab>) {
        if let (Some(b), Some((x, y))) = (self.brush, last_tip) {
            if (b.x - x).abs() > 1e-3 || (b.y - y).abs() > 1e-3 {
                let pt = P { x, y, p: b.p };
                self.brush = Some(pt);
                self.add_ctrl(pt, out);
            }
        }
        // Fecha a curva repetindo o último ponto.
        if let Some(&last) = self.ctrl.last() {
            if self.ctrl.len() >= 2 {
                self.add_ctrl(last, out);
            }
        }
        if !self.started {
            // Um toque sem arrastar vira um ponto.
            if let Some(b) = self.brush {
                self.emit(b.x, b.y, b.p, out);
            }
        }
    }

    fn add_ctrl(&mut self, pt: P, out: &mut Vec<Dab>) {
        if let Some(&last) = self.ctrl.last() {
            if last == pt && self.ctrl.len() >= 2 && self.ctrl[self.ctrl.len() - 2] == pt {
                return;
            }
        }
        self.ctrl.push(pt);
        match self.ctrl.len() {
            1 => {}
            2 => {}
            3 => {
                // Primeiro trecho: do ponto 0 ao 1, com o 0 repetido como vizinho.
                let (a, b, c) = (self.ctrl[0], self.ctrl[1], self.ctrl[2]);
                self.segment(a, a, b, c, out);
            }
            _ => {
                let n = self.ctrl.len();
                let (a, b, c, d) = (self.ctrl[n - 4], self.ctrl[n - 3], self.ctrl[n - 2], self.ctrl[n - 1]);
                self.segment(a, b, c, d, out);
                self.ctrl.remove(0);
            }
        }
    }

    /// Trecho de b até c da Catmull-Rom centrípeta (a e d são vizinhos).
    fn segment(&mut self, a: P, b: P, c: P, d: P, out: &mut Vec<Dab>) {
        let chord = dist(b, c);
        if chord < 1e-4 {
            return;
        }
        let steps = (chord / 0.5).ceil().clamp(1.0, 512.0) as usize;
        let mut prev = (b.x, b.y);
        if !self.started {
            self.started = true;
            self.emit(b.x, b.y, b.p, out);
            self.to_next = self.spacing_at(b.p);
        }
        for i in 1..=steps {
            let t = i as f32 / steps as f32;
            let (x, y) = catmull_rom(a, b, c, d, t);
            let p = b.p + (c.p - b.p) * t;
            let mut seg = ((x - prev.0).powi(2) + (y - prev.1).powi(2)).sqrt();
            let mut from = prev;
            while seg >= self.to_next {
                let k = self.to_next / seg;
                let nx = from.0 + (x - from.0) * k;
                let ny = from.1 + (y - from.1) * k;
                self.arc += self.to_next;
                seg -= self.to_next;
                from = (nx, ny);
                self.emit(nx, ny, p, out);
                self.to_next = self.spacing_at(p);
            }
            self.to_next -= seg;
            self.arc += seg;
            prev = (x, y);
        }
    }

    fn spacing_at(&self, p: f32) -> f32 {
        (self.radius_at(p) * self.params.spacing).max(0.35)
    }

    fn radius_at(&self, p: f32) -> f32 {
        let pr = &self.params;
        pr.radius * (pr.min_size + (1.0 - pr.min_size) * p)
    }

    fn emit(&mut self, x: f32, y: f32, p: f32, out: &mut Vec<Dab>) {
        let pr = self.params;
        let mut radius = self.radius_at(p);
        // Afinamento do começo: cresce ao longo dos primeiros `taper` px.
        if pr.taper > 0.0 && self.arc < pr.taper {
            radius *= 0.15 + 0.85 * smoothstep(self.arc / pr.taper);
        }
        let alpha = pr.opacity * (pr.min_opacity + (1.0 - pr.min_opacity) * p);
        let dab = Dab { x, y, radius: radius.max(0.25), alpha: alpha.clamp(0.0, 1.0), arc: self.arc };
        self.last_dab = Some(dab);
        out.push(dab);
    }
}

/// Afinamento do fim: só dá para fazer quando o traço inteiro é conhecido.
pub fn taper_end(dabs: &mut [Dab], taper: f32) {
    if taper <= 0.0 {
        return;
    }
    let Some(total) = dabs.last().map(|d| d.arc) else { return };
    // Traço curto: o afinamento das duas pontas divide o comprimento.
    let len = taper.min(total * 0.5).max(1e-3);
    for d in dabs.iter_mut() {
        let left = total - d.arc;
        if left < len {
            d.radius = (d.radius * (0.15 + 0.85 * smoothstep(left / len))).max(0.25);
        }
    }
}

/// Gera todos os carimbos de um traço já terminado (para refazer).
pub fn dabs_for(points: &[f32], params: BrushParams, with_end_taper: bool) -> Vec<Dab> {
    let mut b = StrokeBuilder::new(params);
    let mut out = Vec::new();
    let mut last = None;
    for c in points.chunks_exact(3) {
        b.push(c[0], c[1], c[2], &mut out);
        last = Some((c[0], c[1]));
    }
    b.finish(last, &mut out);
    if with_end_taper {
        taper_end(&mut out, params.taper);
    }
    out
}

fn dist(a: P, b: P) -> f32 {
    ((a.x - b.x).powi(2) + (a.y - b.y).powi(2)).sqrt()
}

fn smoothstep(t: f32) -> f32 {
    let t = t.clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// Catmull-Rom centrípeta (alpha = 0.5): não faz laço nem "bico" em curvas fechadas.
fn catmull_rom(p0: P, p1: P, p2: P, p3: P, t: f32) -> (f32, f32) {
    let knot = |a: P, b: P| dist(a, b).sqrt().max(1e-4);
    let t0 = 0.0;
    let t1 = t0 + knot(p0, p1);
    let t2 = t1 + knot(p1, p2);
    let t3 = t2 + knot(p2, p3);
    let tt = t1 + (t2 - t1) * t;
    let lerp = |a: (f32, f32), b: (f32, f32), ta: f32, tb: f32| {
        let w = if (tb - ta).abs() < 1e-6 { 0.0 } else { (tt - ta) / (tb - ta) };
        (a.0 + (b.0 - a.0) * w, a.1 + (b.1 - a.1) * w)
    };
    let (q0, q1, q2, q3) = ((p0.x, p0.y), (p1.x, p1.y), (p2.x, p2.y), (p3.x, p3.y));
    let a1 = lerp(q0, q1, t0, t1);
    let a2 = lerp(q1, q2, t1, t2);
    let a3 = lerp(q2, q3, t2, t3);
    let b1 = lerp(a1, a2, t0, t2);
    let b2 = lerp(a2, a3, t1, t3);
    lerp(b1, b2, t1, t2)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn line(n: usize, jitter: f32) -> Vec<f32> {
        // Linha horizontal com tremido alternado para cima e para baixo.
        (0..n).flat_map(|i| [i as f32 * 4.0, 100.0 + if i % 2 == 0 { jitter } else { -jitter }, 0.6]).collect()
    }

    #[test]
    fn carimbos_espacados_ao_longo_do_traco() {
        let params = BrushParams { radius: 4.0, min_size: 1.0, spacing: 0.25, ..Default::default() };
        let dabs = dabs_for(&line(50, 0.0), params, false);
        assert!(dabs.len() > 150, "poucos carimbos: {}", dabs.len());
        for w in dabs.windows(2) {
            let d = ((w[1].x - w[0].x).powi(2) + (w[1].y - w[0].y).powi(2)).sqrt();
            assert!(d <= 1.0 + 1e-3, "carimbos longe demais: {d}");
        }
        let last = dabs.last().unwrap();
        assert!((last.x - 196.0).abs() < 0.5, "o traço não chegou ao fim: {}", last.x);
    }

    #[test]
    fn corda_tira_o_tremido() {
        let wobble = |rope: f32| {
            let dabs = dabs_for(&line(80, 3.0), BrushParams { rope, ..Default::default() }, false);
            let mid: Vec<_> = dabs.iter().filter(|d| d.x > 40.0 && d.x < 280.0).collect();
            mid.iter().map(|d| (d.y - 100.0).abs()).fold(0.0f32, f32::max)
        };
        let sem = wobble(0.0);
        let com = wobble(12.0);
        assert!(sem > 2.0, "sem corda devia tremer: {sem}");
        assert!(com < sem * 0.35, "com corda devia tremer bem menos: {com} vs {sem}");
    }

    #[test]
    fn pressao_muda_o_raio() {
        let params = BrushParams { radius: 10.0, min_size: 0.2, ..Default::default() };
        let leve: Vec<f32> = (0..20).flat_map(|i| [i as f32 * 3.0, 0.0, 0.0]).collect();
        let forte: Vec<f32> = (0..20).flat_map(|i| [i as f32 * 3.0, 0.0, 1.0]).collect();
        let r = |pts: &[f32]| dabs_for(pts, params, false)[10].radius;
        assert!((r(&leve) - 2.0).abs() < 0.2);
        assert!((r(&forte) - 10.0).abs() < 0.2);
    }

    #[test]
    fn ponto_sozinho_vira_um_carimbo() {
        let dabs = dabs_for(&[10.0, 20.0, 0.5], BrushParams::default(), true);
        assert_eq!(dabs.len(), 1);
        assert_eq!((dabs[0].x, dabs[0].y), (10.0, 20.0));
    }

    #[test]
    fn pontas_afinam() {
        let params = BrushParams { radius: 8.0, min_size: 1.0, taper: 30.0, ..Default::default() };
        let dabs = dabs_for(&line(60, 0.0), params, true);
        let first = dabs[0].radius;
        let mid = dabs[dabs.len() / 2].radius;
        let last = dabs.last().unwrap().radius;
        assert!(first < mid * 0.3 && last < mid * 0.3, "pontas {first} / {last}, meio {mid}");
    }

    #[test]
    fn ao_vivo_e_refeito_dao_o_mesmo_resultado() {
        let pts = line(40, 2.0);
        let params = BrushParams { rope: 6.0, taper: 10.0, ..Default::default() };
        let mut b = StrokeBuilder::new(params);
        let mut live = Vec::new();
        for c in pts.chunks_exact(3) {
            b.push(c[0], c[1], c[2], &mut live);
        }
        let n = pts.len();
        b.finish(Some((pts[n - 3], pts[n - 2])), &mut live);
        assert_eq!(live, dabs_for(&pts, params, false));
    }

    #[test]
    fn ignora_ponto_invalido() {
        let mut b = StrokeBuilder::new(BrushParams::default());
        let mut out = Vec::new();
        b.push(f32::NAN, 0.0, 0.5, &mut out);
        b.push(0.0, 0.0, f32::NAN, &mut out);
        b.finish(Some((0.0, 0.0)), &mut out);
        assert_eq!(out.len(), 1);
        assert_eq!(out[0].alpha, 1.0);
    }
}
