"""mob_dummy — Espantalho de Treino."""
from mlib import *
m = Model('mob_dummy', 3); m.ao_dist = .35; m.grad = (0., 1.8, .7, 1.1); R = m.rng; B = m.bone
B('root', (0, 0, 0), (0, 0, .2)); B('post', (0, 0, .05), (0, 0, .8), 'root'); B('body', (0, 0, .8), (0, 0, 1.5), 'post'); B('head', (0, -.02, 1.52), (0, -.02, 2.1), 'body')
B('arm_l', (.24, 0, 1.38), (.85, 0, 1.42), 'body'); B('arm_r', (-.24, 0, 1.38), (-.85, 0, 1.30), 'body'); B('shield', (.70, -.10, 1.38), (.70, -.10, 1.0), 'arm_l')
WOOD, WOOD2, SACK, SACK2, STRAW, STRAW2, IRON, RUST, RED = '#4a3527', '#8a6a4c', '#7d6748', '#c9ae7e', '#a8802f', '#f2d078', '#4c5464', '#8a4a2c', '#b3202c'
wood = lambda p, u, n: mix(WOOD, WOOD2, .35 + .5 * noise.noise(p * 5) + .25 * n.z)
# estaca, travessa e base
m.loft([((0, 0, 0), .10, .10), ((.01, 0, .35), .085, .085), ((-.01, .01, .8), .075, .08), ((.015, 0, 1.3), .07, .07), ((0, .02, 1.95), .06, .06)], ['post', 'body'], wood, sides=6, up=(0, 1, 0), jit=.12)
m.loft([((-.98, .03, 1.27), .045, .05), ((-.45, .03, 1.36), .055, .06), ((0, .03, 1.38), .06, .06), ((.45, .03, 1.39), .055, .06), ((.96, .03, 1.43), .042, .05)], lambda p: {'arm_l': 1.} if p.x > .2 else {'arm_r': 1.} if p.x < -.2 else {'body': 1.}, wood, sides=5, up=(0, 0, 1), jit=.12)
for i in range(6):
    a = i / 6 * 6.283 + .3; r = .25 + R.uniform(-.03, .05); s = R.uniform(.09, .15); m.rock((math.cos(a) * r, math.sin(a) * r, s * .45), (s * 1.1, s, s * .43), 'root', ('#3a4050', '#7c8698' if i % 3 else '#6b7a5c'), n=8, rot=(0, 0, a * 57))
for i in range(9):
    a = i / 9 * 6.283; m.spike((math.cos(a) * .12, math.sin(a) * .12, .10), (math.cos(a), math.sin(a), .1 + .5 * (i % 3)), R.uniform(.25, .4), .035, .012, 'root', (STRAW, STRAW2))
for a in (-1, 1): m.loft([((a * .34, .1 * a, .02), .04, .04), ((a * .05, 0, .55), .035, .035)], 'post', wood, sides=4, up=(0, 1, 0))
# tronco: saco remendado, amarrado na cintura e no pescoço
sack = lambda p, u, n: mix(SACK, SACK2, .45 + .45 * n.z + .35 * noise.noise(p * 3.3))
m.loft([((0, 0, .78), .10, .10), ((0, 0, .84), .23, .20), ((.01, -.01, .98), .285, .25), ((0, 0, 1.10), .225, .195), ((0, -.01, 1.26), .305, .235), ((0, 0, 1.42), .30, .215), ((0, 0, 1.54), .11, .11)], 'body', sack, sides=9, up=(0, -1, 0), noise_amp=.10, jit=.10)
m.loft([((0, 0, 1.07), .245, .215), ((0, 0, 1.10), .265, .23), ((0, 0, 1.13), .245, .215)], 'body', '#3b2a1c', sides=9, up=(0, -1, 0))
m.box((.05, -.245, 1.095), (.10, .04, .10), 'body', ('#8d7a45', '#e2c878'), rot=(0, 12, 0)); 
for a, l in ((8, .30), (-14, .24)): m.slab([(-.02, 0), (.02, 0), (.028, -l), (0, -l - .05), (-.02, -l + .02)], (.06 + a * .002, -.25, 1.08), (1, 0, 0), (math.sin(math.radians(a)), -.12, 1), .015, 'body', '#3b2a1c')
# alvo pintado no peito (anéis colados ao saco) + remendos
def onB(x, z, off): 
    z0 = [(.84, .20), (.98, .26), (1.10, .195), (1.24, .245), (1.40, .225), (1.50, .16)]; ry = z0[-1][1]
    for (a, p), (b, q) in zip(z0, z0[1:]):
        if a <= z <= b: ry = lerp(p, q, (z - a) / (b - a)); break
    return V((x, -ry * math.sqrt(max(.05, 1 - (x / .33) ** 2)) - off, z))
def disc(cx, cz, r, off, col, n=10, rough=0.):
    ps = [(cx + math.sin(i / n * 6.283) * r * (1 + R.uniform(-rough, rough)), cz + math.cos(i / n * 6.283) * r * (1 + R.uniform(-rough, rough))) for i in range(n)]; vs = [onB(x, z, off) for x, z in ps] + [onB(cx, cz, off + .012)]; m.add(vs, [(i, (i + 1) % n, n) for i in range(n)], 'body', col)
disc(-.02, 1.32, .155, .022, RED, rough=.06); disc(-.02, 1.32, .105, .030, '#e8dcc0', rough=.08); disc(-.02, 1.32, .058, .038, RED, n=8, rough=.08)
m.slab([(-.07, -.06), (.06, -.07), (.075, .05), (-.06, .065)], onB(.12, .95, .012), (.95, .30, 0), (0, -.05, 1), .02, 'body', '#5d6b52')
# palha estourando: pescoço, punhos, barra, rasgo
def burst(c, d, n, L, w, sp=.6, wd=.03):
    for i in range(n):
        dd = V(d).normalized() + V([R.uniform(-sp, sp) for _ in 'xyz']); m.spike(c, dd, L * R.uniform(.7, 1.25), wd, .010, w, (STRAW, STRAW2))
burst((0, 0, .84), (0, 0, -1), 9, .24, 'body', .9); burst((.23, -.12, 1.0), (1, -.6, -.2), 5, .16, 'body')
for i in range(12): a = i / 12 * 6.283; m.spike((math.cos(a) * .10, math.sin(a) * .09, 1.53), (math.cos(a), math.sin(a), .1 - .25 * (i % 2)), R.uniform(.17, .25), .032, .012, 'body', (STRAW, STRAW2))
# mangas de saco nos braços + palha das mãos
for s, x, e in (('l', 1, 1.42), ('r', -1, 1.29)):
    m.loft([((x * .20, 0, 1.40), .13, .13), ((x * .42, .01, 1.38), .125, .125), ((x * .66, .02, lerp(1.38, e, .7)), .10, .10), ((x * .74, .02, lerp(1.38, e, .85)), .055, .055), ((x * .80, .02, e), .085, .085)], 'arm_' + s, sack, sides=6, up=(0, 0, 1), noise_amp=.12, jit=.1)
    burst((x * .78, .02, e), (x, 0, -.15), 7, .24, 'arm_' + s, .55)
m.loft([((-.57, .02, 1.335), .118, .118), ((-.62, .02, 1.33), .118, .118)], 'arm_r', '#3b2a1c', sides=7, up=(0, 0, 1))
# cabeça de saco com cara costurada + elmo amassado
m.loft([((0, -.02, 1.55), .09, .09), ((0, -.03, 1.62), .165, .165), ((0, -.04, 1.75), .195, .195), ((0, -.03, 1.88), .18, .18), ((0, -.02, 1.98), .10, .10)], 'head', sack, sides=8, up=(0, -1, 0), noise_amp=.06, jit=.1)
for x in (1, -1):
    for a in (38, -38): c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); m.slab([(-.05, -.011), (.05, -.011), (.05, .011), (-.05, .011)], (x * .080, -.238 + abs(x * .08) * .12, 1.775), (c, .2 * x * c, s_), (-s_, 0, c), .03, 'head', ('#ff7a1c', '#ffc04a'), mat='mat_glow')
m.slab([(-.12, .03), (-.06, -.005), (0, -.018), (.06, -.005), (.12, .03), (.06, -.025), (0, -.040), (-.06, -.025)], (0, -.232, 1.665), (1, 0, 0), (0, 0, 1), .02, 'head', '#2a1a14')
for i in range(5): x = -.09 + i * .045; m.slab([(-.006, -.032), (.006, -.032), (.006, .032), (-.006, .032)], (x, -.236 + abs(x) * .22, 1.655 + abs(x) * .32), (1, 0, 0), (0, 0, 1), .02, 'head', '#2a1a14')
iron = lambda p, u, n: mix(mix(IRON, '#93a0b4', .3 + .5 * n.z), RUST, clamp(.35 + 1.1 * noise.noise(p * 6)))
H = Matrix.Translation(V((.01, -.02, 1.86))) @ euler((-6, 9, 8)).to_4x4()
def hp(*a): return H @ V(a)
m.loft([(hp(0, 0, -.045), .225, .235), (hp(0, 0, .02), .235, .245), (hp(0, 0, .035), .215, .222), (hp(-.01, 0, .13), .185, .195, 0, [1, 1, .72, .92, 1, 1, 1, 1, 1]), (hp(.0, 0, .21), .10, .11), (hp(0, 0, .245), .03, .03), (hp(0, 0, .33), 0, 0)], 'head', iron, sides=9, up=H.to_3x3() @ V((0, -1, 0)), cap0=True, jit=.12)
m.slab([(-.03, 0), (.03, 0), (.024, -.13), (0, -.16), (-.024, -.13)], hp(0, -.245, -.01), H.to_3x3() @ V((1, 0, 0)), H.to_3x3() @ V((0, .12, 1)), .025, 'head', iron)
for i in range(4): a = (i / 4) * 6.283 + .7; m.box(hp(math.sin(a) * .232, math.cos(a) * .242, -.012), (.03, .03, .03), 'head', '#b8a070', ch=0)
# escudo rachado (braço esquerdo)
O = V((.72, -.16, 1.24)); top = [(-.21, .27), (-.05, .31), (-.02, .20), (.03, .31), (.21, .27), (.225, .05), (.17, -.17), (.07, -.31), (.02, -.19), (-.03, -.35), (-.15, -.21), (-.22, .03)]
shc = lambda p, u, n: mix('#8a2a34', '#e0564c', .5 + .8 * noise.noise(p * 4) + .3 * n.z) if p.x < .72 else mix('#5a6a88', '#a9bcd6', .5 + .8 * noise.noise(p * 4))
m.slab([(x * .9, y * .9) for x, y in top], O, (1, 0, 0), (0, .10, 1), .035, 'shield', shc, bulge=.035)
for (x0, y0), (x1, y1), k in [(a, b, i) for i, (a, b) in enumerate(zip(top, top[1:] + top[:1])) if i not in (1, 2, 7, 8)]:
    ax = V((x1 - x0, 0, y1 - y0)); L = ax.length; m.slab([(-L / 2, -.02), (L / 2, -.02), (L / 2, .02), (-L / 2, .02)], O + V(((x0 + x1) * .47, .10 * (y0 + y1) * .47 - .012, (y0 + y1) * .47)), ax / L, V((ax.z, 0, -ax.x)) / L, .045, 'shield', iron)
m.spike(O + V((0, -.03, .0)), (0, -1, 0), .10, .075, .075, 'shield', iron)
m.box((.72, -.07, 1.40), (.05, .14, .06), 'arm_l', '#3b2a1c', ch=0)
# flechas cravadas
def arrow(tip, d, L, w):
    d = V(d).normalized(); t = V(tip); m.loft([(t, .010, .010), (t + d * L, .010, .010)], w, '#a88a60', sides=3, up=(0, 0, 1)); s = d.cross(V((0, 0, 1))).normalized(); q = s.cross(d)
    for v in (s, q) if w == 'body' else (s,): m.slab([(0, -.028), (.13, -.042), (.13, .042), (0, .028)], t + d * (L - .13), d, v, .006, w, ('#e8e4da', RED))
arrow((-.05, -.24, 1.34), (-.25, -1, .22), .42, 'body'); arrow((.14, -.20, 1.12), (.35, -1, .35), .40, 'body'); arrow((-.14, .10, 1.42), (-.55, .75, .6), .38, 'body'); arrow((-.12, -.12, 1.93), (-.8, -.5, .55), .34, 'head'); arrow((-.5, 0, 1.40), (-.15, -.5, 1), .36, 'arm_r')
def idle(P, t):
    T = 3.2; P.apply({'post': (1.0 * S(t, T, .1), 1.4 * S(t, T), 0), 'body': (1.2 * S(t, T, 0), 1.6 * S(t, T, -.08), 2 * S(t, T, .2)), 'head': (3 + 2.5 * S(t, T, -.15), 5 + 3 * S(t, T, -.12), 3 * S(t, T, .1)), 'arm_l': (0, 2.5 * S(t, T, -.12), 0), 'arm_r': (0, 2.5 * S(t, T, -.2), 0), 'shield': (4 * S(t, T, -.2), 0, 3 * S(t, T, -.1, 2))})
def hit(P, t):
    sp = lambda a, f, d, ph=0: a * math.exp(-d * t) * math.sin(f * t * 6.283 + ph) * sm(t / .03)
    P.apply({'post': (-sp(15, 2.6, 4.2, .5), sp(6, 2.2, 4, 0), 0), 'body': (-sp(13, 2.9, 4, .3), 0, sp(20, 2.4, 4.5, .4)), 'body*': (1 + sp(.10, 5, 8, 1), 1 - sp(.10, 5, 8, 1), 1 + sp(.10, 5, 8, 1)), 'head': (-sp(30, 3.2, 4, -.2), sp(16, 2.7, 4), sp(14, 3, 4)), 'arm_l': (0, sp(16, 3.8, 4), -sp(16, 3, 4)), 'arm_r': (0, sp(16, 3.6, 4, .6), -sp(16, 3.1, 4, .5)), 'shield': (sp(45, 3.4, 3.8), 0, sp(24, 4, 4))})
    k = sm((.8 - t) / .2)
    if k < 1: 
        for b in list(P.q): P.q[b] = Quaternion().slerp(P.q[b], k)
m.action('idle', 3.2, idle, True); m.action('hit', .8, hit)
m.build()
