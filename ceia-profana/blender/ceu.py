"""Céu noturno: nuvens borradas em perspectiva, violeta/magenta/azul, e a lua com halo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
W, Hh = 2048, 640
az = (np.arange(W) + .5) / W * 2 * math.pi; el = np.linspace(-.06, 1.0, Hh) * math.pi / 2
A, E = np.meshgrid(az, el); dx, dy, dz = np.cos(E) * np.sin(A), np.cos(E) * np.cos(A), np.sin(E)
k = 1 / (.5 * (dz + np.sqrt(dz * dz + .006)) + .34); p = np.stack([dx * k * 1.35, dy * k * 1.35, dz * .8], -1)      # nuvens de fumaça, pouca torção
w1 = fbm(p * 1.1 + 9, 3); w2 = fbm(p * 1.1 + 33, 3); q = p + np.stack([w1 - .5, w2 - .5, 0 * w1], -1) * .42
n = fbm(q * 1.9 + 5, 7, .60); big = fbm(q * .62 + 71, 3); wisp = fbm(np.stack([q[..., 0] * 1.6, q[..., 1] * 3.4, q[..., 2]], -1) + 20, 6, .62)
d = sm(.32, .58, n * .62 + big * .38); bright = sm(.43, .62, n * .42 + wisp * .33 + big * .25)
magenta = sm(.25, .95, np.cos(A - math.pi) * .5 + .5) * .85; blue = sm(.7, 1.15, np.cos(A - .35) * .5 + .5)
deep = mix(mix(rgb('#150f38'), rgb('#0c1c4a'), blue), np.broadcast_to(rgb('#260a34'), A.shape + (3,)), magenta)
mid = mix(mix(rgb('#5230ac'), rgb('#4448ac'), blue), np.broadcast_to(rgb('#6c2070'), A.shape + (3,)), magenta)
hi = mix(mix(rgb('#a45cf4'), rgb('#90a0f4'), blue), np.broadcast_to(rgb('#c44cac'), A.shape + (3,)), magenta)
c = mix(deep, mid, d); c = mix(c, hi, bright * .85); c = c * (.86 + .28 * fbm(q * 7 + 3, 3))[..., None]
c = mix(c, mid * .5 + hi * .16, sm(.30, -.02, E) * .8)            # névoa no horizonte
c = c * (1 - .28 * sm(.6, 1.5, E))[..., None]
c = np.stack([ndi.gaussian_filter1d(ndi.gaussian_filter1d(c[..., i], 1.5, axis=1, mode='wrap'), 1.5, axis=0) for i in range(3)], -1)
Image.fromarray((np.clip(c[::-1], 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'ceu.jpg'), quality=88, subsampling=0)
# lua: 512, RGB pré-iluminado para mistura aditiva
R = 512; y, x = np.mgrid[0:R, 0:R]; x = (x + .5) / R * 2 - 1; y = 1 - (y + .5) / R * 2; r = np.hypot(x, y); rm = .50
z = np.sqrt(np.clip(rm * rm - r * r, 0, 1)); pp = np.stack([x, y, z], -1) / rm
m = fbm(pp * 1.7 + 12, 5, .55); m2 = fbm(pp * 6 + 3, 4); alb = .95 - .62 * sm(.44, .66, m) + .28 * (m2 - .5)
for cx, cy, cr in ((.25, -.45, .16), (-.4, .3, .1), (.5, .25, .08), (-.1, -.7, .09), (-.55, -.3, .07), (.1, .55, .12)):
    dd = np.hypot(pp[..., 0] - cx, pp[..., 1] - cy) / cr; alb += .07 * np.exp(-((dd - 1) / .35) ** 2) - .16 * sm(1.1, .4, dd)
disc = sm(rm + .012, rm - .03, r); veil = fbm(np.stack([x * 1.2 + y * .5, y * 4.5, x * 0], -1) + 8, 5, .55); veil = 1 - .55 * sm(.5, .72, veil)
halo = np.exp(-np.clip(r - rm, 0, 9) * 7) * .62 * sm(1., .72, r)
body = mix(rgb('#7f86f0'), np.array([1.0, 1.04, 1.12]), np.clip(alb, 0, 1.15))
c = body * (disc * veil)[..., None] * .86 + rgb('#4a34c8') * (halo * (1 - disc) * (.75 + .5 * (veil - .5)))[..., None]
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'lua.jpg'), quality=92, subsampling=0); 
# detalhe: fibra miúda e irregular que cobre todos os personagens (repetível)
N = 256; a = np.arange(N) / N * 2 * math.pi; X, Y = np.meshgrid(a, a); rs = np.random.default_rng(4)
def per(sx, sy): g = np.fft.ifft2(np.fft.fft2(rs.standard_normal((N, N))) * np.exp(-(np.fft.fftfreq(N)[None] * sx * 4) ** 2 - (np.fft.fftfreq(N)[:, None] * sy * 4) ** 2)).real; return g / g.std()
f = per(1.5, 3.6) * .50 + per(3.2, 5.5) * .55 + per(8, 11) * .42 + np.abs(per(2.0, 5)) * -.42 + .30
f = np.exp(f * .46); f = np.clip(f / f.mean(), .18, 2.) ; Image.fromarray((np.clip(f * .5, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 't_detalhe.jpg'), quality=90)
# vitral da rosácea: pétalas em forma de colher, chumbo escuro, vidro violeta com miolo de sangue
N = 512; y, x = np.mgrid[0:N, 0:N]; x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2; r = np.hypot(x, y); a = np.arctan2(x, y); k8 = 8; b = (a / (2 * math.pi) * k8 + .5) % 1 - .5; ang = b * 2 * math.pi / k8; px, py = r * np.sin(ang), r * np.cos(ang)
bowl = np.hypot(px / .155, (py - .70) / .20) - 1; stem = np.maximum(np.abs(px) - .028, np.maximum(.24 - py, py - .56)) * 8; spoon = np.minimum(bowl, stem); b2 = (a / (2 * math.pi) * k8) % 1 - .5; ax = b2 * 2 * math.pi / k8; qx, qy = r * np.sin(ax), r * np.cos(ax); tre = np.hypot(qx, qy - .86) / .085 - 1; core = r / .22 - 1
n = fbm(np.stack([x * 5, y * 5, x * 0], -1) + 4, 5, .6); n2 = fbm(np.stack([x * 16, y * 16, x * 0], -1) + 9, 3)
c = mix(rgb('#2a1668'), rgb('#6f3ce0'), sm(.35, .7, n)); c = mix(c, mix(rgb('#8f5cf0'), rgb('#e6d0ff'), sm(.3, .75, n)), sm(.02, -.02, spoon)); c = mix(c, mix(rgb('#0f7a62'), rgb('#54f0c0'), n), sm(.03, -.03, tre)); c = mix(c, mix(rgb('#6a0c2c'), rgb('#ff4a6c'), sm(.75, .1, r / .22) * .8 + .2 * n), sm(.03, -.03, core)); c *= (.62 + .76 * n2)[..., None]
lead = np.maximum.reduce([sm(.13, .04, np.abs(bowl)), sm(.20, .10, np.abs(stem)) * (py < .55), sm(.24, .1, np.abs(tre)), sm(.11, .04, np.abs(core)), sm(.016, .008, np.abs(qx)) * (r > .22) * (r < .78), sm(.02, .01, np.abs(r - .5)) * (spoon > 0), sm(.95, .97, r)]); c = c * (1 - .93 * lead)[..., None]
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, 't_vitral.jpg'), quality=90); print('ceu ok')
