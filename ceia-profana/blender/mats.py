"""Receitas de pintura: metal, pano, couro, madeira, osso, pele."""
from kit import *

def grime(c, k=.35, seed=0):
    n = c.noise(7, 5, seed); c.dark(sm(.52, .34, n), k); c.mul(.82 + .36 * c.noise(26, 3, seed + 3))
def blotch(c, f=11, k=.75, seed=0, aniso=None):
    """manchas de alto contraste, a cara das texturas de 2000"""
    p = c.p * np.array(aniso or (f, f, f)) + seed + 40; q = fbm(p * .55 + 7, 3); p = p + np.stack([q, q * .3, -q], -1) * 3.2; n = fbm(p, 4, .62); c.mul(np.clip(1 + (n - .5) * 2.6 * k, .12, 2.2))
def edge_wear(c, w=.012, k=.5):
    d = np.minimum(c.v, 1 - c.v) * c.h; c.mul(1 + k * sm(w, 0, d) * (.4 + c.noise(30)))
def lames(c, vs, amp=.012, lip=1.):
    """lâminas sobrepostas para baixo; vs = divisões em v (crescente, 0..1)"""
    e = np.array(vs); i = np.clip(np.searchsorted(e, c.v) - 1, 0, len(e) - 2); a, b = e[i], e[i + 1]; f = np.clip((c.v - a) / (b - a), 0, 1); d = (b - a) * c.h
    c.H += amp * (1 - f) ** 1.5; c.dark(sm(.022, .0, (1 - f) * d), .75 * lip); c.mul(1 + .7 * lip * sm(.016, .004, f * d))
    return i, f
def seams(c, us, w=.006, k=.7):
    for u in us:
        d = np.abs((c.u - u + .5) % 1 - .5) * c.w; c.H -= .006 * sm(w * 1.6, 0, d); c.dark(sm(w * 1.8, w * .4, d), k); c.mul(1 + .35 * sm(w * 3.4, w * 2, d) * (d > w * 1.8))

@painter
def metal(c, tint='#84908c', rust=.45, lam=None, sm_=None, riv=None, polish=.0, dents=1., rusttint='#7c4a30', seed=0, drip=.5):
    t = rgb(tint); c.col(t * .62, t * 1.25, c.noise(5, 4, seed)); c.C = c.C * .75 + .25 * c.photo('Metal021', 1.3) * lum(t) * 2.4
    c.mul(c.detail('Metal064', 1.1, .8)); c.H += dents * .016 * c.noise(7, 2, seed + 9); c.mul(.7 + .6 * c.streak(60, 5, 3, seed))
    if lam: lames(c, lam)
    if sm_: seams(c, sm_)
    n = c.noise((9, 9, 5), 5, seed + 21) * .7 + .3 * c.streak(26, 2.5, 3, seed + 4); r = sm(.62 - rust * .3, .72 - rust * .3, n)
    rc = c.photo('Rust009', 1.6) * rgb(rusttint) * 2.1; c.over(np.clip(rc, 0, 1), r * .85); c.H += -.003 * r
    c.dark(sm(.55, .75, c.streak(34, 1.2, 3, seed + 31)), drip * .55)
    if riv: c.rivets(*riv)
    if polish: c.mul(1 + polish * sm(.55, .75, c.noise(4, 2, seed + 5)))
    blotch(c, 21, .85, seed); edge_wear(c)

@painter
def cloth(c, col='#5a3f86', col2=None, folds=9, amp=.03, trim=None, trimw=.05, fray=True, seed=0, pattern=None, k=.8):
    a = rgb(col); b = rgb(col2) if col2 else a * .45; c.col(b, a * 1.25, sm(.3, .72, c.noise(6, 4, seed)))
    ang = 2 * math.pi * c.u; w = c.streak(5, 1.1, 2, seed) * 7; f = np.sin(ang * folds + w) * .5 + .5; g = np.clip(1.15 - c.v, .15, 1)
    c.H += amp * .5 * f * g; c.mul(1 + (f - .5) * .55 * g); c.mul(c.detail('Fabric030', 3, .6)); c.mul(.66 + .68 * c.streak(52, 9, 3, seed + 2)); blotch(c, 30, k * 1.25, seed)
    if pattern: pattern(c)
    if trim:
        d = c.v * c.h; m = sm(trimw + .006, trimw, d); tc = rgb(trim) * (.55 + .9 * c.noise(30)[:, None]); c.over(tc, m); c.H += .008 * m; c.dark(sm(.012, 0, np.abs(d - trimw)), .7)
    if fray: c.dark(sm(.07, 0, c.v * c.h) * c.noise(22), .8)

@painter
def leather(c, col='#4a2f22', seed=0, lam=None, sm_=None, riv=None, folds=0):
    a = rgb(col); c.col(a * .55, a * 1.5, c.noise(9, 4, seed)); c.mul(c.detail('Leather030', 2.5, .9)); c.H += .012 * c.streak(9, 16, 3, seed); blotch(c, 18, .6, seed)
    if folds: c.H += .012 * (np.sin(c.t * folds * 6.28 + c.streak(4, 3) * 6) * .5 + .5)
    if lam: lames(c, lam, .01, .8)
    if sm_: seams(c, sm_)
    if riv: c.rivets(*riv)
    edge_wear(c, .01, .6)

@painter
def wood(c, col='#6e4a2c', seed=0, rot=False, cracks=1.):
    a = rgb(col); g = fbm(np.stack([c.s * 55, c.t * 3.2, c.s * 0 + c.off], -1) + seed, 4) if not rot else fbm(np.stack([c.t * 55, c.s * 3.2, c.s * 0 + c.off], -1) + seed, 4)
    c.col(a * .4, a * 1.55, sm(.25, .75, g)); c.mul(c.detail('Bark012', 1.2, .6)); c.H += .008 * g; c.dark(sm(.42, .3, g), .6 * cracks); blotch(c, 10, .5, seed); edge_wear(c, .01, .35)

@painter
def bone(c, col='#cfc4a4', seed=0):
    a = rgb(col); c.col(a * .5, a * 1.12, sm(.25, .6, c.noise(12, 4, seed))); c.mul(.7 + .6 * c.streak(30, 5, 3, seed)); c.dark(sm(.55, .72, c.noise(22, 3, seed + 8)), .5); d = np.minimum(c.v, 1 - c.v); c.dark(sm(.16, 0, d), .45)

@painter
def skin(c, col='#7f9a6a', col2=None, seed=0, wr=1.):
    a = rgb(col); b = rgb(col2) if col2 else a * .4; c.col(b, a * 1.3, sm(.3, .68, c.noise(13, 4, seed))); c.H += .01 * wr * c.streak(14, 26, 3, seed); c.mul(.65 + .7 * c.streak(40, 9, 3, seed + 1)); blotch(c, 22, .6, seed)

@painter
def black(c, k=.02): c.col(V(k, k, k * 1.2))
@painter
def glowp(c, a='#ff5a1c', b='#ffd27a', r=.5):
    d = np.hypot((c.u - .5) * 2, (c.v - .5) * 2); c.col(rgb(a), rgb(b), sm(r * 1.2, 0, d)); c.mul(sm(1.25, .55, d) * .85 + .15)
