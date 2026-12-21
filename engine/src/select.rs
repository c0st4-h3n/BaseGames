//! Seleção para separar partes (ferramenta Laço).
//!
//! O desenho é dividido em áreas fechadas pela linha, do mesmo jeito que o
//! balde enxerga (falhas pequenas fecham). A área que encosta na borda e é
//! grande é o fundo. Cada pixel de linha pertence à área mais perto, e a linha
//! que separa duas áreas fica com a que está sendo selecionada.
//!
//! - Tocar numa área liga ou desliga ela, junto com o contorno e o que estiver
//!   preso dentro dela (o olho dentro da cabeça).
//! - Tocar num traço solto (que não fecha área nenhuma) pega o traço inteiro.
//! - Arrastar um laço pega as áreas com mais da metade dentro dele; as que têm
//!   entre 25% e 75% dentro ficam "para conferir". Traços soltos dentro do laço
//!   entram cortados na linha do laço.
//! - A costura: a linha que foi junto com a parte mas também fechava uma área
//!   que ficou. É ela que o app oferece para completar ("Sugestão do Animô").

use crate::fill::edt;
use crate::raster::Rect;

/// Até este alfa o pixel conta como vazio (o mesmo que o balde: 5%).
pub const FREE_ALPHA: u8 = 13;

#[derive(Clone, Copy, Debug)]
pub struct Region {
    pub area: usize,
    pub rect: Rect,
    /// Um pixel da área perto do centro dela (para tocar nela de novo).
    pub seed: (usize, usize),
}

pub struct Selector {
    pub w: usize,
    pub h: usize,
    /// -1 linha, 0 fundo, k > 0 área k.
    pub label: Vec<i32>,
    /// Traço (componente da linha, vizinhança de 8) de cada pixel de linha; 0 fora.
    comp: Vec<u32>,
    /// regions[k - 1] é a área k.
    pub regions: Vec<Region>,
    comp_rect: Vec<Rect>,
    /// Espessura típica da linha, em px.
    pub thick: f32,
    on: Vec<bool>,
    off: Vec<bool>,
    comps: Vec<bool>,
    extra: Vec<u8>,
    extra_rect: Rect,
    pub mask: Vec<u8>,
    pub rect: Rect,
    pub area: usize,
    /// O laço pegou linha além das áreas (conta como uma parte a mais).
    extra_adds: bool,
}

const N4: [(i32, i32); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];

#[inline]
fn neighbors4(i: usize, w: usize, h: usize) -> impl Iterator<Item = usize> {
    let (x, y) = ((i % w) as i32, (i / w) as i32);
    N4.iter().filter_map(move |&(dx, dy)| {
        let (nx, ny) = (x + dx, y + dy);
        (nx >= 0 && ny >= 0 && nx < w as i32 && ny < h as i32).then(|| ny as usize * w + nx as usize)
    })
}

fn px_rect(x: usize, y: usize) -> Rect {
    Rect { x0: x as i32, y0: y as i32, x1: x as i32 + 1, y1: y as i32 + 1 }
}

impl Selector {
    /// Divide a imagem (RGBA) em áreas. `gap`: falhas até esse tamanho fecham.
    pub fn new(img: &[u8], w: usize, h: usize, gap: f32) -> Selector {
        let n = w * h;
        let free: Vec<bool> = (0..n).map(|i| img[i * 4 + 3] <= FREE_ALPHA).collect();
        let full = Rect::full(w, h);
        let half = (gap.max(0.0) / 2.0).round();
        let to_free = edt(&|x, y| free[y * w + x], full);
        let closed: Vec<bool> = if half >= 1.0 {
            let walls = edt(&|x, y| !free[y * w + x], full);
            (0..n).map(|i| free[i] && walls[i] > half * half).collect()
        } else {
            free.clone()
        };

        // Áreas fechadas (vizinhança de 4).
        let mut lab = vec![0u32; n];
        let mut edge: Vec<bool> = Vec::new();
        let mut stack = Vec::new();
        for s in 0..n {
            if !closed[s] || lab[s] != 0 {
                continue;
            }
            let k = edge.len() as u32 + 1;
            let mut touches = false;
            lab[s] = k;
            stack.push(s);
            while let Some(i) = stack.pop() {
                let (x, y) = (i % w, i / w);
                if x == 0 || y == 0 || x + 1 == w || y + 1 == h {
                    touches = true;
                }
                for j in neighbors4(i, w, h) {
                    if closed[j] && lab[j] == 0 {
                        lab[j] = k;
                        stack.push(j);
                    }
                }
            }
            edge.push(touches);
        }

        // Devolve a margem que o fechamento comeu (pixels vazios perto de uma área).
        if half >= 1.0 {
            let mut cur: Vec<usize> = (0..n).filter(|&i| lab[i] != 0 && neighbors4(i, w, h).any(|j| free[j] && lab[j] == 0)).collect();
            for _ in 0..half as usize + 1 {
                let mut next = Vec::new();
                for &i in &cur {
                    for j in neighbors4(i, w, h) {
                        if free[j] && lab[j] == 0 {
                            lab[j] = lab[i];
                            next.push(j);
                        }
                    }
                }
                if next.is_empty() {
                    break;
                }
                cur = next;
            }
        }

        // Fundo: as áreas grandes que encostam na borda (e a maior delas, sempre).
        let mut area = vec![0usize; edge.len() + 1];
        for &l in &lab {
            area[l as usize] += 1;
        }
        let biggest_edge = (1..area.len()).filter(|&k| edge[k - 1]).max_by_key(|&k| area[k]);
        let mut map = vec![0i32; area.len()];
        let mut next = 0;
        for k in 1..area.len() {
            let bg = edge[k - 1] && (Some(k) == biggest_edge || area[k] * 5 >= n);
            if !bg {
                next += 1;
                map[k] = next;
            }
        }
        let label: Vec<i32> = (0..n).map(|i| if !free[i] { -1 } else { map[lab[i] as usize] }).collect();

        // Números de cada área.
        let count = next as usize;
        let mut sums = vec![(0usize, 0f64, 0f64, Rect::EMPTY); count];
        for (i, &l) in label.iter().enumerate() {
            if l > 0 {
                let (x, y) = (i % w, i / w);
                let s = &mut sums[l as usize - 1];
                s.0 += 1;
                s.1 += x as f64;
                s.2 += y as f64;
                s.3 = s.3.union(&px_rect(x, y));
            }
        }
        let mut best = vec![(f64::MAX, 0usize, 0usize); count];
        for (i, &l) in label.iter().enumerate() {
            if l > 0 {
                let s = &sums[l as usize - 1];
                let (cx, cy) = (s.1 / s.0 as f64, s.2 / s.0 as f64);
                let (x, y) = (i % w, i / w);
                let d = (x as f64 - cx).powi(2) + (y as f64 - cy).powi(2);
                let b = &mut best[l as usize - 1];
                if d < b.0 {
                    *b = (d, x, y);
                }
            }
        }
        let regions: Vec<Region> = (0..count).map(|k| Region { area: sums[k].0, rect: sums[k].3, seed: (best[k].1, best[k].2) }).collect();

        // Traços (vizinhança de 8) e a espessura da linha.
        let mut comp = vec![0u32; n];
        let mut comp_rect = vec![Rect::EMPTY];
        let (mut dsum, mut dn) = (0f64, 0usize);
        for s in 0..n {
            if free[s] {
                continue;
            }
            dsum += (to_free[s] as f64).sqrt();
            dn += 1;
            if comp[s] != 0 {
                continue;
            }
            let c = comp_rect.len() as u32;
            let mut r = Rect::EMPTY;
            comp[s] = c;
            stack.push(s);
            while let Some(i) = stack.pop() {
                let (x, y) = ((i % w) as i32, (i / w) as i32);
                r = r.union(&px_rect(x as usize, y as usize));
                for dy in -1..=1 {
                    for dx in -1..=1 {
                        let (nx, ny) = (x + dx, y + dy);
                        if nx < 0 || ny < 0 || nx >= w as i32 || ny >= h as i32 {
                            continue;
                        }
                        let j = ny as usize * w + nx as usize;
                        if !free[j] && comp[j] == 0 {
                            comp[j] = c;
                            stack.push(j);
                        }
                    }
                }
            }
            comp_rect.push(r);
        }
        let thick = if dn == 0 { 2.0 } else { (4.0 * dsum / dn as f64) as f32 }.clamp(2.0, 48.0);
        let ncomp = comp_rect.len();
        Selector {
            w,
            h,
            label,
            comp,
            regions,
            comp_rect,
            thick,
            on: vec![false; count + 1],
            off: vec![false; count + 1],
            comps: vec![false; ncomp],
            extra: Vec::new(),
            extra_rect: Rect::EMPTY,
            mask: vec![0; n],
            rect: Rect::EMPTY,
            area: 0,
            extra_adds: false,
        }
    }

    /// Até onde a linha conta como contorno de uma área.
    fn reach(&self) -> f32 {
        self.thick + 1.5
    }

    /// A área (> 0) mais perto de um pixel de linha, dentro do alcance; 0 se nenhuma.
    fn region_near(&self, x: usize, y: usize) -> i32 {
        let r = self.reach().ceil() as i32;
        let lim = self.reach() * self.reach();
        let mut best = (f32::MAX, 0);
        for yy in (y as i32 - r).max(0)..(y as i32 + r + 1).min(self.h as i32) {
            for xx in (x as i32 - r).max(0)..(x as i32 + r + 1).min(self.w as i32) {
                let l = self.label[yy as usize * self.w + xx as usize];
                if l > 0 {
                    let d = ((xx - x as i32).pow(2) + (yy - y as i32).pow(2)) as f32;
                    if d <= lim && d < best.0 {
                        best = (d, l);
                    }
                }
            }
        }
        best.1
    }

    /// Toque em (x, y). 1 = entrou, -1 = saiu, 0 = nada (fundo).
    pub fn tap(&mut self, x: usize, y: usize) -> i32 {
        if x >= self.w || y >= self.h {
            return 0;
        }
        let i = y * self.w + x;
        let l = self.label[i];
        let res;
        if l > 0 {
            res = self.toggle_region(l as usize, self.mask[i] != 0);
        } else if l < 0 {
            let near = self.region_near(x, y);
            if near > 0 && !self.comp_loose(self.comp[i]) {
                let k = near as usize;
                let inside = self.on[k] || self.mask[i] != 0;
                res = self.toggle_region(k, inside);
            } else {
                let c = self.comp[i] as usize;
                if self.mask[i] != 0 {
                    self.comps[c] = false;
                    self.clear_extra_comp(c as u32);
                    res = -1;
                } else {
                    self.comps[c] = true;
                    res = 1;
                }
            }
        } else {
            return 0;
        }
        self.rebuild();
        res
    }

    /// Um traço que está ligado como solto (tocado ou pego pelo laço).
    fn comp_loose(&self, c: u32) -> bool {
        self.comps[c as usize]
    }

    fn clear_extra_comp(&mut self, c: u32) {
        if self.extra.is_empty() || self.extra_rect.is_empty() {
            return;
        }
        let r = self.comp_rect[c as usize].intersect(&self.extra_rect);
        if r.is_empty() {
            return;
        }
        for y in r.y0 as usize..r.y1 as usize {
            for x in r.x0 as usize..r.x1 as usize {
                let i = y * self.w + x;
                if self.comp[i] == c {
                    self.extra[i] = 0;
                }
            }
        }
    }

    fn toggle_region(&mut self, k: usize, selected: bool) -> i32 {
        if selected {
            self.on[k] = false;
            self.off[k] = true;
            -1
        } else {
            self.on[k] = true;
            self.off[k] = false;
            1
        }
    }

    /// Quantas partes a seleção tem (áreas ligadas, traços soltos e o que veio do laço).
    pub fn pieces(&self) -> usize {
        self.on.iter().filter(|&&v| v).count() + self.comps.iter().filter(|&&v| v).count() + self.extra_adds as usize
    }

    pub fn clear(&mut self) {
        self.on.fill(false);
        self.off.fill(false);
        self.comps.fill(false);
        self.extra = Vec::new();
        self.extra_rect = Rect::EMPTY;
        self.rebuild();
    }

    /// Laço com os pontos [x0, y0, x1, y1, …]. Soma à seleção.
    /// Devolve as áreas para conferir como [x, y, …] (um ponto dentro de cada uma).
    pub fn lasso(&mut self, poly: &[f32]) -> Vec<f32> {
        let pts: Vec<(f32, f32)> = poly.chunks_exact(2).map(|c| (c[0], c[1])).filter(|p| p.0.is_finite() && p.1.is_finite()).collect();
        let mut doubts = Vec::new();
        if pts.len() < 3 {
            return doubts;
        }
        let (w, h) = (self.w, self.h);
        let mut r = Rect::EMPTY;
        for &(x, y) in &pts {
            r = r.union(&Rect { x0: x.floor() as i32, y0: y.floor() as i32, x1: x.floor() as i32 + 1, y1: y.floor() as i32 + 1 });
        }
        let r = r.clamp(w as i32, h as i32);
        if r.is_empty() {
            return doubts;
        }
        let rw = (r.x1 - r.x0) as usize;
        let mut inside = vec![false; rw * (r.y1 - r.y0) as usize];
        let mut xs = Vec::new();
        for y in r.y0..r.y1 {
            let cy = y as f32 + 0.5;
            xs.clear();
            for k in 0..pts.len() {
                let (a, b) = (pts[k], pts[(k + 1) % pts.len()]);
                if (a.1 <= cy) != (b.1 <= cy) {
                    xs.push(a.0 + (cy - a.1) / (b.1 - a.1) * (b.0 - a.0));
                }
            }
            xs.sort_by(|a, b| a.total_cmp(b));
            for pair in xs.chunks_exact(2) {
                let x0 = ((pair[0] - 0.5).ceil() as i32).max(r.x0);
                let x1 = ((pair[1] - 0.5).floor() as i32 + 1).min(r.x1);
                for x in x0..x1 {
                    inside[(y - r.y0) as usize * rw + (x - r.x0) as usize] = true;
                }
            }
        }
        let mut cnt = vec![0usize; self.regions.len() + 1];
        for y in r.y0..r.y1 {
            for x in r.x0..r.x1 {
                if inside[(y - r.y0) as usize * rw + (x - r.x0) as usize] {
                    let l = self.label[y as usize * w + x as usize];
                    if l > 0 {
                        cnt[l as usize] += 1;
                    }
                }
            }
        }
        for k in 1..cnt.len() {
            if cnt[k] == 0 {
                continue;
            }
            let f = cnt[k] as f32 / self.regions[k - 1].area as f32;
            if f > 0.5 {
                self.on[k] = true;
                self.off[k] = false;
            }
            if (0.25..=0.75).contains(&f) {
                let s = self.regions[k - 1].seed;
                doubts.extend_from_slice(&[s.0 as f32, s.1 as f32]);
            }
        }
        // Linha solta dentro do laço: a que não é contorno de uma área que ficou de fora.
        let reach = self.reach();
        let grown = r.grow(reach.ceil() as i32 + 1).clamp(w as i32, h as i32);
        let (label, on) = (&self.label, &self.on);
        let other = edt(&|x, y| { let l = label[y * w + x]; l > 0 && !on[l as usize] }, grown);
        let gw = (grown.x1 - grown.x0) as usize;
        if self.extra.len() != w * h {
            self.extra = vec![0; w * h];
        }
        for y in r.y0..r.y1 {
            for x in r.x0..r.x1 {
                if !inside[(y - r.y0) as usize * rw + (x - r.x0) as usize] {
                    continue;
                }
                let i = y as usize * w + x as usize;
                if self.label[i] < 0 && other[(y - grown.y0) as usize * gw + (x - grown.x0) as usize] > reach * reach {
                    self.extra[i] = 1;
                    self.extra_rect = self.extra_rect.union(&px_rect(x as usize, y as usize));
                }
            }
        }
        self.rebuild();
        doubts
    }

    /// Refaz a máscara a partir das áreas, traços e laços ligados.
    fn rebuild(&mut self) {
        let (w, h) = (self.w, self.h);
        self.mask.fill(0);
        let mut rect = Rect::EMPTY;
        for k in 1..self.on.len() {
            if self.on[k] {
                rect = rect.union(&self.regions[k - 1].rect);
            }
        }
        let reach = self.reach();
        if !rect.is_empty() {
            let area = rect.grow(reach.ceil() as i32 + 1).clamp(w as i32, h as i32);
            let (label, on) = (&self.label, &self.on);
            let dsel = edt(&|x, y| { let l = label[y * w + x]; l > 0 && on[l as usize] }, area);
            let doth = edt(&|x, y| { let l = label[y * w + x]; l > 0 && !on[l as usize] }, area);
            let aw = (area.x1 - area.x0) as usize;
            for y in area.y0 as usize..area.y1 as usize {
                for x in area.x0 as usize..area.x1 as usize {
                    let i = y * w + x;
                    let l = label[i];
                    let j = (y - area.y0 as usize) * aw + x - area.x0 as usize;
                    let take = if l > 0 {
                        on[l as usize]
                    } else if l < 0 {
                        let a = dsel[j].sqrt();
                        a <= reach && a <= doth[j].sqrt() + self.thick
                    } else {
                        false
                    };
                    if take {
                        self.mask[i] = 1;
                    }
                }
            }
            rect = area;
        }
        for c in 1..self.comps.len() {
            if !self.comps[c] {
                continue;
            }
            let r = self.comp_rect[c];
            for y in r.y0 as usize..r.y1 as usize {
                for x in r.x0 as usize..r.x1 as usize {
                    let i = y * w + x;
                    if self.comp[i] == c as u32 {
                        self.mask[i] = 1;
                    }
                }
            }
            rect = rect.union(&r);
        }
        self.extra_adds = false;
        if !self.extra.is_empty() && !self.extra_rect.is_empty() {
            let r = self.extra_rect;
            for y in r.y0 as usize..r.y1 as usize {
                for x in r.x0 as usize..r.x1 as usize {
                    let i = y * w + x;
                    if self.extra[i] != 0 {
                        self.extra_adds |= self.mask[i] == 0;
                        self.mask[i] = 1;
                    }
                }
            }
            rect = rect.union(&r);
        }
        if !rect.is_empty() {
            self.fill_holes(rect);
        }
        // Aperta o retângulo e conta.
        let mut tight = Rect::EMPTY;
        let mut count = 0;
        if !rect.is_empty() {
            for y in rect.y0 as usize..rect.y1 as usize {
                let row = &self.mask[y * w + rect.x0 as usize..y * w + rect.x1 as usize];
                let Some(a) = row.iter().position(|&v| v != 0) else { continue };
                let b = row.iter().rposition(|&v| v != 0).unwrap();
                count += row.iter().filter(|&&v| v != 0).count();
                tight = tight.union(&Rect { x0: rect.x0 + a as i32, y0: y as i32, x1: rect.x0 + b as i32 + 1, y1: y as i32 + 1 });
            }
        }
        let _ = h;
        self.rect = tight;
        self.area = count;
    }

    /// O que ficou preso dentro da seleção (sem saída para fora do retângulo) entra junto,
    /// menos as áreas que a pessoa tirou de propósito.
    fn fill_holes(&mut self, rect: Rect) {
        let w = self.w;
        let r = rect.grow(1).clamp(self.w as i32, self.h as i32);
        let rw = (r.x1 - r.x0) as usize;
        let rh = (r.y1 - r.y0) as usize;
        let mut out = vec![false; rw * rh];
        let mut stack = Vec::new();
        let at = |x: usize, y: usize| (r.y0 as usize + y) * w + r.x0 as usize + x;
        for y in 0..rh {
            for x in 0..rw {
                let border = x == 0 || y == 0 || x + 1 == rw || y + 1 == rh;
                if border && self.mask[at(x, y)] == 0 {
                    out[y * rw + x] = true;
                    stack.push((x, y));
                }
            }
        }
        while let Some((x, y)) = stack.pop() {
            for (dx, dy) in N4 {
                let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                if nx < 0 || ny < 0 || nx >= rw as i32 || ny >= rh as i32 {
                    continue;
                }
                let (nx, ny) = (nx as usize, ny as usize);
                if !out[ny * rw + nx] && self.mask[at(nx, ny)] == 0 {
                    out[ny * rw + nx] = true;
                    stack.push((nx, ny));
                }
            }
        }
        for y in 0..rh {
            for x in 0..rw {
                let i = at(x, y);
                if out[y * rw + x] || self.mask[i] != 0 {
                    continue;
                }
                let l = self.label[i];
                if l > 0 && self.off[l as usize] {
                    continue;
                }
                self.mask[i] = 1;
            }
        }
    }

    /// A costura: linha selecionada que também é contorno de uma área que fica.
    pub fn seam(&self) -> Vec<u8> {
        let (w, h) = (self.w, self.h);
        let mut out = vec![0u8; w * h];
        if self.rect.is_empty() {
            return out;
        }
        let reach = self.reach();
        let area = self.rect.grow(reach.ceil() as i32 + 1).clamp(w as i32, h as i32);
        let (label, mask) = (&self.label, &self.mask);
        let stays = edt(&|x, y| { let i = y * w + x; label[i] > 0 && mask[i] == 0 }, area);
        let aw = (area.x1 - area.x0) as usize;
        for y in self.rect.y0 as usize..self.rect.y1 as usize {
            for x in self.rect.x0 as usize..self.rect.x1 as usize {
                let i = y * w + x;
                if mask[i] != 0 && label[i] < 0 && stays[(y - area.y0 as usize) * aw + x - area.x0 as usize].sqrt() <= reach {
                    out[i] = 1;
                }
            }
        }
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Folha com anéis/retângulos de linha preta.
    struct Img {
        w: usize,
        h: usize,
        px: Vec<u8>,
    }

    impl Img {
        fn new(w: usize, h: usize) -> Img {
            Img { w, h, px: vec![0; w * h * 4] }
        }
        fn dot(&mut self, x: i32, y: i32) {
            if x >= 0 && y >= 0 && (x as usize) < self.w && (y as usize) < self.h {
                self.px[(y as usize * self.w + x as usize) * 4 + 3] = 255;
            }
        }
        /// Contorno de retângulo com 3 px de espessura.
        fn rect(&mut self, x0: i32, y0: i32, x1: i32, y1: i32) {
            for t in 0..3 {
                for x in x0..=x1 {
                    self.dot(x, y0 + t);
                    self.dot(x, y1 - t);
                }
                for y in y0..=y1 {
                    self.dot(x0 + t, y);
                    self.dot(x1 - t, y);
                }
            }
        }
        fn hline(&mut self, x0: i32, x1: i32, y: i32) {
            for t in 0..3 {
                for x in x0..=x1 {
                    self.dot(x, y + t);
                }
            }
        }
        fn at(&self, s: &Selector, x: usize, y: usize) -> bool {
            s.mask[y * self.w + x] != 0
        }
    }

    #[test]
    fn areas_e_fundo() {
        let mut im = Img::new(200, 150);
        im.rect(20, 20, 80, 80);
        im.rect(120, 20, 180, 80);
        let s = Selector::new(&im.px, im.w, im.h, 4.0);
        assert_eq!(s.regions.len(), 2);
        assert_eq!(s.label[5 * 200 + 5], 0, "fora é fundo");
        assert!(s.label[50 * 200 + 50] > 0);
        assert_eq!(s.label[21 * 200 + 50], -1, "linha");
        assert!(s.thick >= 2.0 && s.thick < 8.0, "espessura {}", s.thick);
    }

    #[test]
    fn tocar_pega_area_contorno_e_buracos() {
        let mut im = Img::new(200, 150);
        im.rect(20, 20, 100, 100);
        im.rect(40, 40, 55, 55); // olho dentro da cabeça
        im.rect(120, 20, 180, 80);
        let mut s = Selector::new(&im.px, im.w, im.h, 4.0);
        assert_eq!(s.tap(70, 80), 1);
        assert!(im.at(&s, 70, 80));
        assert!(im.at(&s, 20, 60), "contorno de fora");
        assert!(im.at(&s, 100, 60), "contorno do outro lado");
        assert!(im.at(&s, 47, 47), "o olho vem junto");
        assert!(!im.at(&s, 150, 50), "a outra área não");
        assert!(!im.at(&s, 5, 5));
        // Tirar o olho de propósito.
        assert_eq!(s.tap(47, 47), -1);
        assert!(!im.at(&s, 47, 47));
        assert!(im.at(&s, 70, 80));
        // Tocar de novo na cabeça tira tudo.
        assert_eq!(s.tap(70, 80), -1);
        assert_eq!(s.area, 0);
        assert_eq!(s.tap(5, 5), 0, "fundo");
    }

    /// Braço por cima do tronco: a linha que divide vai com o braço e vira costura.
    #[test]
    fn braco_por_cima_do_tronco_deixa_costura() {
        let mut im = Img::new(240, 200);
        im.rect(20, 20, 120, 180); // tronco
        im.rect(118, 60, 220, 90); // braço encostado (divide a linha x=118..120)
        let mut s = Selector::new(&im.px, im.w, im.h, 4.0);
        assert_eq!(s.regions.len(), 2);
        s.tap(170, 75);
        assert!(im.at(&s, 170, 75));
        assert!(im.at(&s, 119, 75), "a linha do meio vai com o braço");
        assert!(!im.at(&s, 60, 100), "o tronco fica");
        let seam = s.seam();
        assert_eq!(seam[75 * 240 + 119], 1, "a linha do meio é costura");
        assert_eq!(seam[61 * 240 + 170], 0, "o contorno de cima do braço não é");
    }

    #[test]
    fn traco_solto_inteiro() {
        let mut im = Img::new(200, 100);
        im.hline(20, 150, 50);
        let mut s = Selector::new(&im.px, im.w, im.h, 4.0);
        assert_eq!(s.regions.len(), 0);
        assert_eq!(s.tap(80, 51), 1);
        assert!(im.at(&s, 20, 50) && im.at(&s, 150, 52));
        assert_eq!(s.tap(80, 51), -1);
        assert_eq!(s.area, 0);
    }

    #[test]
    fn laco_com_duvidas_e_corte_do_traco() {
        let mut im = Img::new(300, 200);
        im.rect(20, 20, 80, 80); // toda dentro
        im.rect(100, 20, 160, 80); // metade dentro
        im.rect(200, 20, 260, 80); // fora
        im.hline(10, 290, 150); // traço solto atravessando o laço
        let mut s = Selector::new(&im.px, im.w, im.h, 4.0);
        let poly = [10.0, 10.0, 130.0, 10.0, 130.0, 190.0, 10.0, 190.0];
        let doubts = s.lasso(&poly);
        assert!(im.at(&s, 50, 50), "a de dentro");
        assert_eq!(doubts.len(), 2, "a do meio fica para conferir");
        let (dx, dy) = (doubts[0] as usize, doubts[1] as usize);
        assert!(s.label[dy * 300 + dx] > 0 && (100..=160).contains(&dx));
        assert!(!im.at(&s, 230, 50), "a de fora não");
        assert!(im.at(&s, 60, 151), "o traço dentro do laço");
        assert!(!im.at(&s, 200, 151), "o traço fora do laço não");
        // Tocar na dúvida liga ela.
        assert_eq!(s.tap(dx, dy), 1);
        assert!(im.at(&s, 150, 50));
    }

    #[test]
    fn area_cortada_pela_borda_nao_e_fundo() {
        // Tronco que sai pela borda de baixo: não é a maior área da borda.
        let mut im = Img::new(200, 200);
        for t in 0..3 {
            for y in 120..200 {
                im.dot(60 + t, y);
                im.dot(140 - t, y);
            }
            for x in 60..=140 {
                im.dot(x, 120 + t);
            }
        }
        let s = Selector::new(&im.px, im.w, im.h, 4.0);
        assert!(s.label[180 * 200 + 100] > 0, "o tronco é uma área");
        assert_eq!(s.label[20 * 200 + 20], 0);
    }
}
