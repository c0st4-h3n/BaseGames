"""Caranguejo-Torre: eremita que mora numa torre em ruínas. Mercador."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from npcs_comum import *
@painter
def shell(c, col='#a8432c', col2='#2c0e0c'): PAINT['skin'](c, col=col, col2=col2, seed=4, wr=1.4); w = c.noise(24, 3, 6); c.H += .02 * sm(.58, .74, w); c.mul(1 + .7 * sm(.64, .78, w)); c.over(rgb('#c9b48a'), sm(.62, .75, c.noise(13, 4, 12)) * .55); c.over(rgb('#d8c79a') * .8, sm(.18, 0, c.n[:, 2] + .85) * .6)
@painter
def tower(c, sc=1.15):
    ph = c.photo('Bricks113A', sc, blur=.6); c.C = ph * .9; c.H += .03 * lum(ph); c.mul(c.detail('Rock051', 1.1, .5)); d = photo_map('Bricks113A', 'Displacement'); c.H += .03 * samp(d, c.s * sc + c.off, c.t * sc + c.off * .7)[:, 0]; c.dark(sm(.35, .1, samp(d, c.s * sc + c.off, c.t * sc + c.off * .7)[:, 0]), .55)
    c.over(rgb('#5a7a3a') * (.5 + c.noise(20)[:, None]), sm(.5, .7, c.noise(4, 4, 3) + .16 * (1 - c.v)) * .75); blotch(c, 9, .6); c.dark(sm(.5, .75, c.streak(16, .8, 3, 9)), .5); edge_wear(c, .03, .4)
@painter
def tiles(c):
    cx, cy, rid, _ = c.cells(.15, .13); c.col(rgb('#3a4458') * .7, rgb('#5d6a86'), c.noise(9)); c.mul(.6 + .8 * rid); c.H += .02 * (1 - (cy * .5 + .5)); c.dark(sm(.8, 1, np.abs(cx)) + sm(.75, 1., cy), .8); c.over(rgb('#5a7a3a') * .8, sm(.55, .72, c.noise(5, 4, 3)) * .7); blotch(c, 18, .7)
@painter
def window(c):
    c.col(rgb('#c8400c'), rgb('#ffce5a'), sm(.7, .0, np.hypot((c.u - .5) * 1.6, c.v - .35))); g = np.maximum(sm(.07, .04, np.abs(c.u - .5)), np.maximum(sm(.05, .03, np.abs(c.v - .35)), sm(.05, .03, np.abs(c.v - .7)))); c.dark(g, .9); c.dark(sm(.12, .02, np.minimum(np.minimum(c.u, 1 - c.u), c.v)), .7)
@painter
def globo(c, cols, slit=0.): c.v = np.clip((c.v - .274) / .726, 0, 1); PAINT['iris'](c, cols, slit)       # olho de esfera funda: pode girar dentro da pálpebra sem mostrar a borda
@painter
def aba(c): shell(c, '#d06a48'); c.over(rgb('#e2cfa0'), sm(.72, .95, c.u)); c.dark(sm(.10, .0, np.abs((c.v * 4) % 1 - .5) * .25) * sm(.5, .8, c.u), .5); c.dark(sm(.12, 0, c.u), .6)
@painter
def goela(c): r = np.hypot((c.u - .5) * 2, (c.v - .5) * 2); c.col(rgb('#1c0406'), rgb('#a02a1c'), sm(.45, 1., r) * (.6 + .6 * c.noise(40)))
def parts():
    P = []; B = 'corpo'
    # torre inclinada para trás
    O = V(0, .42, .78); T = eul(-13, 5, 0); tw = lambda p: tuple(O + T @ V(*p)); Tz = tuple(T @ V(0, 0, 1))
    P.append(loft('torre', [(tw((0, 0, -.45)), .66, .62, Tz), (tw((0, 0, -.1)), .70, .68, Tz), (tw((0, 0, .5)), .60, .60, Tz), (tw((0, 0, 1.35)), .55, .55, Tz), (tw((0, 0, 1.5)), .56, .56, Tz), (tw((0, 0, 1.56)), .68, .68, Tz), (tw((0, 0, 1.78)), .69, .69, Tz)], n=14, bone='torre', paint='tower', res=.9, angle=40))
    for i in range(9):
        a = rad(i * 40 + 8); hh = (.26, .24, .10, .27, .25, .0, .22, .27, .16)[i]
        if hh: q = plate(f'ameia{i}', [(-.13, 0), (.13, 0), (.12, hh), (-.13, hh * .9)], .13, at=(math.sin(a) * .62, -math.cos(a) * .62, 1.78), R=eul(0, 0, math.degrees(a)), bone='torre', paint='tower', sc=2.); q.v = q.v @ T.T + O; P.append(q)
    q = lathe('cone', [(.60, 0), (.42, .42), (.2, .95), (.05, 1.36), (0, 1.5)], at=(.05, .04, 1.72), R=eul(7, -8, 0), n=9, bone='torre', paint='tiles'); q.v = q.v @ T.T + O; P.append(q)
    for a, z, w, h in ((-24, .95, .11, .32), (30, .42, .10, .27), (62, 1.15, .09, .26), (-70, .5, .1, .28)):
        r = .585 if z < .6 else .565; ol = [(-w, 0), (w, 0), (w, h * .6), (w * .55, h * .9), (0, h * 1.08), (-w * .55, h * .9), (-w, h * .6)]; q = plate(f'janela{a}', ol, .0, at=(math.sin(rad(a)) * r, -math.cos(rad(a)) * r, z), R=eul(0, 0, a) @ eul(3, 0, 0), bone='torre', paint='window', glow=1.); q.v = q.v @ T.T + O; P.append(q)
        q = plate(f'peitoril{a}', [(-w * 1.4, -.05), (w * 1.4, -.05), (w * 1.35, .0), (-w * 1.35, .0)], .1, at=(math.sin(rad(a)) * (r + .02), -math.cos(rad(a)) * (r + .02), z), R=eul(0, 0, a), bone='torre', paint='tower', sc=2.); q.v = q.v @ T.T + O; P.append(q)
    P.append(plate('bandeira', [(0, 0), (.42, -.07), (.30, -.16), (.40, -.28), (0, -.24)], 0, at=tw((.06, .05, 3.35)), bone='torre', paint='cloth', col='#8a2438', folds=3, two=True)); P.append(loft('mastro', [(tw((.06, .05, 3.0)), .016, .016), (tw((.06, .05, 3.42)), .012, .012)], n=4, bone='torre', paint='wood'))
    # panelas à venda penduradas
    for i, (a, z) in enumerate(((-52, .30), (52, .12), (-95, .9))): q = lathe(f'panela{i}', [(0, 0), (.10, .0), (.12, .03), (.125, .12), (.135, .125)], at=(math.sin(rad(a)) * .69, -math.cos(rad(a)) * .69, z), R=eul(90, 0, a), n=9, bone='torre', paint='metal', tint='#a87a50', rust=.35, two=True); q.v = q.v @ T.T + O; P.append(q)
    # corpo
    P.append(loft('carapaca', [((0, .30, .62), .30, .22), ((0, .02, .60), .44, .27), ((0, -.22, .58), .42, .24), ((0, -.42, .53), .30, .16), ((0, -.50, .50), .18, .09), ((0, -.52, .49), 0, 0)], n=12, bone=B, paint='shell', front=(0, 0, 1), res=1.2, angle=70))
    for s, k in (('.R', -1), ('.L', 1)):
        e0, e1, e2 = V(k * .13, -.40, .64), V(k * .19, -.50, .84), V(k * .21, -.54, .98)
        P.append(loft('haste' + s, [(e0 + V(k * -.015, .03, -.12), .05, .05), (e0, .045, .045), (e1, .03, .03), (e2, .036, .036)], n=6, bone='olho' + s, paint='shell')); ce, dr, r = tuple(e2 + V(0, -.01, .03)), (k * .12, -1, .12), .078
        P.append(lathe('olho' + s, [(r * .80, -r * .55), (r, 0), (r * .93, r * .36), (r * .7, r * .7), (r * .37, r * .92), (0, r)], at=ce, R=zto(dr), n=10, bone='globo' + s, paint='globo', cols=('#8dff9a', '#127a5a'), glow=1., res=1.6)); P.append(lathe('nuca' + s, [(.084, .012), (.082, 0), (.07, .04), (.04, .07), (0, .078)][1:], at=tuple(e2 + V(0, -.008, .03)), R=zto((-k * .12, 1, -.12)), n=9, bone='olho' + s, paint='shell'))
        P.append(lid('palp' + s, ce, dr, r, 'palp' + s, 'shell', tilt=-k * 14, cut=.18)); P.append(lid('palpi' + s, ce, dr, r, 'palpi' + s, 'shell', tilt=180, cut=.66, n=7)); P[-1].two = False
        P.append(loft('antena' + s, [(V(k * .07, -.50, .58), .014, .014), (V(k * .16, -.78, .86), .009, .009), (V(k * .38, -.98, .92), 0, 0)], n=4, bone='antena' + s, paint='shell'))
        for j in range(2): P.append(loft(f'boca{j}' + s, [(V(k * (.05 + .06 * j), -.49, .50), .034, .028), (V(k * (.06 + .07 * j), -.56, .42), .028, .022), (V(k * (.03 + .05 * j), -.58, .33), 0, 0)], n=5, bone=f'boca{j}' + s, paint='shell', col='#a04a36'))
        # abas da boca: duas portas de casca, dentadas no meio, por cima da goela
        ab = [[(k * x, -.522 - .036 * math.sin(math.pi * min(1, u * .8 + .1)) - .012 * (1 - abs(z)), .512 + .080 * z - .014 * u * (z > 0)) for u, x in ((0, .124), (.33, .088), (.68, .045), (1, .003 + (.020 if i % 2 else 0)))] for i, z in enumerate((-1, -.5, 0, .5, 1))]
        P.append(grid('aba' + s, ab, bone='aba' + s, paint='aba', two=True, res=1.6, angle=60)); P[-1].ao = .95
        if k > 0: P[-1].f = [q[::-1] for q in P[-1].f]; P[-1].uv = [q[::-1] for q in P[-1].uv]
        # pinças: a direita é enorme
        big = 1.35 if k < 0 else .95; a0, a1, a2 = V(k * .36, -.26, .55), V(k * .62, -.46, .62), V(k * .56, -.78, .60)
        P.append(loft('braco' + s, [(a0, .09, .09), (a0 * .4 + a1 * .6, .105 * big, .10 * big), (a1, .085 * big, .085 * big)], n=8, bone='arm' + s, paint='shell')); P.append(loft('fore' + s, [(a1 + V(k * .02, .05, 0), .05, .05), (a1, .095 * big, .095 * big), (a2, .085 * big, .085 * big)], n=8, bone='fore' + s, paint='shell'))
        d = V(-k * .18, -.95, .28); d /= np.linalg.norm(d); o = a2
        P.append(loft('pinca' + s, [(o - d * .04, .05, .05), (o + d * .07 * big, .13 * big, .105 * big), (o + d * .2 * big, .155 * big, .115 * big), (o + d * .33 * big + V(k * .055, 0, .0) * big, .085 * big, .075 * big), (o + d * .48 * big + V(k * .055, 0, 0) * big, .05 * big, .045 * big), (o + d * .6 * big + V(k * .0, 0, 0), 0, 0)], n=9, bone='hand' + s, paint='shell', front=(0, 0, 1), res=1.15, angle=65))
        q0 = o + d * .24 * big + V(-k * .09, 0, .0) * big; P.append(loft('polegar' + s, [(q0 - d * .05, .05 * big, .05 * big), (q0 + d * .08 * big + V(-k * .035, 0, 0) * big, .05 * big, .052 * big), (q0 + d * .2 * big + V(-k * .03, 0, 0) * big, .034 * big, .035 * big), (q0 + d * .33 * big + V(k * .035, 0, 0) * big, 0, 0)], n=7, bone='dedo' + s, paint='shell', front=(0, 0, 1), angle=65))
        for j, (y, rr) in enumerate(((-.12, .62), (.12, .74), (.36, .72))):
            a, b, c_, d_ = V(k * .36, y, .52), V(k * (rr - .06), y - .06 + .12 * j, .80 - .05 * j), V(k * (rr + .26), y - .16 + .2 * j, .42), V(k * (rr + .30), y - .24 + .26 * j, .0); P.append(loft(f'perna{j}a' + s, [(a, .06, .07), (b, .062, .075)], n=7, bone=f'perna{j}' + s, paint='shell')); P.append(loft(f'perna{j}b' + s, [(d_, 0, 0), (d_ * .8 + c_ * .2, .022, .026), (c_, .046, .055), (b, .06, .07), (b + V(-k * .03, 0, .03), .02, .02)], n=7, bone=f'tibia{j}' + s, paint='shell'))
    P.append(plate('goela', [(.112 * math.sin(rad(a)), .512 + .070 * math.cos(rad(a))) for a in range(0, 360, 36)], 0, at=(0, -.526, 0), bone=B, paint='goela', glow=.55, res=1.2)); P[-1].ao = .6
    return P
bones = [('root', None, (0, 0, 0), (0, 0, .2)), ('corpo', 'root', (0, 0, .55), (0, 0, .8)), ('torre', 'corpo', (0, .3, .7), (0, .3, 1.5))]
for s, k in (('.R', -1), ('.L', 1)):
    ce = (k * .21, -.55, 1.01); fr = (k * .21, -.75, 1.03)
    bones += [('olho' + s, 'corpo', (k * .13, -.4, .62), (k * .2, -.5, .95)), ('globo' + s, 'olho' + s, ce, fr), ('palp' + s, 'olho' + s, ce, fr), ('palpi' + s, 'olho' + s, ce, fr), ('antena' + s, 'olho' + s, (k * .07, -.50, .58), (k * .16, -.78, .86)), ('aba' + s, 'corpo', (k * .124, -.52, .505), (k * .124, -.60, .505)), *[(f'boca{j}' + s, 'corpo', (k * (.05 + .06 * j), -.49, .50), (k * (.06 + .07 * j), -.56, .42)) for j in range(2)], ('arm' + s, 'corpo', (k * .36, -.26, .55), (k * .62, -.46, .62)), ('fore' + s, 'arm' + s, (k * .62, -.46, .62), (k * .56, -.78, .6)), ('hand' + s, 'fore' + s, (k * .56, -.78, .6), (k * .5, -1.1, .68)), ('dedo' + s, 'hand' + s, (k * .45, -.98, .68), (k * .4, -1.2, .72))]
    for j, (y, rr) in enumerate(((-.12, .62), (.12, .74), (.36, .72))): b_, d_ = (k * (rr - .06), y - .06 + .12 * j, .80 - .05 * j), (k * (rr + .30), y - .24 + .26 * j, .0); bones += [(f'perna{j}' + s, 'corpo', (k * .36, y, .52), b_), (f'tibia{j}' + s, f'perna{j}' + s, b_, d_), (f'pe{j}' + s, f'tibia{j}' + s, d_, tuple(V(*d_) + V(k * .05, 0, 0)))]
E = Esq(bones); DR, DL = V(.18, -.95, .28), V(-.18, -.95, .28); NR, NL = V(1, .19, 0), V(-1, .19, 0); WR, WL = V(-.56, -.78, .60), V(.56, -.78, .60); M = Maos(E, R=(WR, DR, NR), L=(WL, DL, NL))
# ------------------------------------------------------------------ animação: uma casa que faz pechincha. Corpo pesado balança, a torre chega atrasada, cada olho cuida de um assunto.
PERNAS6 = [(f'perna{j}' + s, f'tibia{j}' + s, f'pe{j}' + s, 0, (k * .75, 0, 1.)) for s, k in (('.R', -1), ('.L', 1)) for j in range(3)]
def fecha(dur, ks): return lambda t: float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))
def clipe(dur, ks, R=None, L=None, laco=1, dR=None, dL=None, pes=None, bal=1., **meta):
    """dR/dL: abertura do dedo da pinça em graus [(t, g)], + abre"""
    c0 = chaves(ks, bool(laco)); w = lambda t: 1. if laco else max(0., min(1, t / .5, (dur - t) / .5)); n = max(1, round(dur / 2.2)); fr, fl = fecha(dur, dR or [(0, 0)]), fecha(dur, dL or [(0, 0)])
    def g(t): b = S(t * n / dur) * w(t) * bal; return {'corpo': (1.2 * b, .8 * S(t / dur, .2) * w(t) * bal, 0), 'olho.R': (2 * S(t * n / dur, .2) * w(t), 0, 0), 'olho.L': (2 * S(t * n / dur, .5) * w(t), 0, 0), 'dedo.R': (0, 0, -fr(t)), 'dedo.L': (0, 0, fl(t))}, (0, 0, .012 * b)
    def torre(f):
        def h(t):
            p, r = f(t); d = .28; u = t - d; q, r2 = f(u % dur if laco else max(0., u)); a = np.array(q.get('corpo', (0, 0, 0)), float); b = np.array(p.get('corpo', (0, 0, 0)), float); e = (a - b) * .9 + a * .55; p = dict(p); p['torre'] = tuple(np.array(p.get('torre', (0, 0, 0)), float) + e + np.array([(r2[1] - r[1]) * 60, (r2[0] - r[0]) * 60, 0])); return p, r
        return h
    f = planta(E, torre(mais(c0, g)), pes, pernas=PERNAS6); return (dur, laco, M(f, em='corpo', laco=bool(laco), R=R or (lambda t: GR), L=L or (lambda t: GL)), {'fps': 16, **meta})
GR = K((-.55, -.70, .50), (.42, -.88, -.10), (.9, .42, .1), None, (-.6, .2, .9)); GL = K((.54, -.68, .52), (-.40, -.88, .05), (-.9, .4, .1), None, (.6, .2, .9)); O0 = {'corpo': (2, 0, 0), 'olho.R': (0, 0, 6), 'olho.L': (0, 0, -6)}
# repouso: um olho em você, outro na mercadoria; as pinças contam sozinhas
idle = clipe(4.6, [(0, O0, (-.01, 0, -.02)), (1.1, {'corpo': (1, 2, 3), 'olho.R': (4, 6, 30), 'olho.L': (-4, -4, -4)}, (-.035, 0, -.015)), (1.9, {'corpo': (2, 2, 3), 'olho.R': (14, 10, 34), 'olho.L': (-2, 4, 6)}, (-.035, 0, -.03)), (2.6, {'corpo': (3, -2, -3), 'olho.R': (0, -2, -4), 'olho.L': (10, -6, -34)}, (.03, 0, -.025)), (3.5, {'corpo': (1, -2, -3), 'olho.R': (-6, 2, 4), 'olho.L': (2, -12, -26)}, (.035, 0, -.01)), (4.6, O0, (-.01, 0, -.02))],
    R=[(0, GR), (1.2, {**GR, 'p': (-.55, -.71, .53)}), (2.6, {**GR, 'p': (-.53, -.72, .47)}), (4.6, GR)], L=[(0, GL), (.6, {**GL, 'p': (.50, -.74, .60)}), (1.6, {**GL, 'p': (.48, -.75, .62)}), (2.6, {**GL, 'p': (.53, -.69, .50)}), (4.6, GL)], dR=[(0, 2), (2.7, 2), (2.95, 20), (3.05, -4), (3.2, 2), (4.6, 2)], dL=[(0, 0), (.6, 18), (.68, -6), (.85, 16), (.93, -6), (1.1, 16), (1.18, -6), (1.5, 0), (4.6, 0)])
AB = lambda x=0., z=0.: K((-.74 + x, -.62, .86 + z), (-.30, -.75, .60), (.5, .5, .75), None, (-.7, .3, .4)); PQ = lambda x=0., z=0.: K((.46 + x, -.72, .74 + z), (-.45, -.80, .42), (-.8, .5, .2), None, (.7, .2, .5))
# fala: abre a pinça grande para mostrar a loja, torre inclinada para a conversa
fala = clipe(3.6, [(0, {'corpo': (3, 0, -4), 'olho.R': (-6, 0, 4), 'olho.L': (-6, 0, 0)}, (0, -.02, 0)), (.8, {'corpo': (-3, 2, -10), 'olho.R': (-10, 8, 18), 'olho.L': (-4, -6, 4)}, (.02, .03, .03)), (1.7, {'corpo': (7, 0, 2), 'olho.R': (-14, -4, 0), 'olho.L': (-14, 4, 0)}, (0, -.06, -.03)), (2.6, {'corpo': (0, -2, -7), 'olho.R': (-6, 0, 12), 'olho.L': (-10, -8, -12)}, (.02, .01, .02)), (3.6, {'corpo': (3, 0, -4), 'olho.R': (-6, 0, 4), 'olho.L': (-6, 0, 0)}, (0, -.02, 0))],
    R=[(0, AB(.10, -.12)), (.8, AB(-.06, .10)), (1.65, AB(.16, -.10)), (1.85, AB(.15, -.16), 'acel'), (2.6, AB(-.02, .04)), (3.6, AB(.10, -.12))], L=[(0, PQ()), (1.7, PQ(.02, .06)), (3.6, PQ())], dR=[(0, 4), (.7, 26), (1.7, 24), (1.8, -4), (2.0, 20), (2.1, -4), (2.5, 16), (3.6, 4)], dL=[(0, 0), (2.2, 0), (2.4, 16), (2.5, -5), (2.7, 14), (2.8, -5), (3.0, 0), (3.6, 0)])
# fala2: cochicho. O corpo desce e vem perto, a pinça grande tapa o lado, os olhos conferem a rua
SEG = K((-.42, -.86, .84), (.30, -.42, .85), (.75, .6, .1), None, (-.8, .2, .3))
fala2 = clipe(4.0, [(0, {'corpo': (12, 0, 5), 'olho.R': (-18, 0, 4), 'olho.L': (-18, 0, -2)}, (0, -.10, -.09)), (1.0, {'corpo': (13, 0, 6), 'olho.R': (-14, 6, 40), 'olho.L': (-20, 0, 2)}, (.0, -.11, -.10)), (1.9, {'corpo': (11, 2, 4), 'olho.R': (-20, 0, 2), 'olho.L': (-20, 0, 0)}, (.0, -.09, -.08)), (2.8, {'corpo': (13, -1, 5), 'olho.R': (-20, 0, -2), 'olho.L': (-12, -8, -42)}, (0, -.11, -.10)), (4.0, {'corpo': (12, 0, 5), 'olho.R': (-18, 0, 4), 'olho.L': (-18, 0, -2)}, (0, -.10, -.09))], R=lambda t: SEG, L=[(0, PQ(-.10, -.06)), (1.9, PQ(-.12, .02)), (2.1, PQ(-.10, -.04), 'acel'), (4.0, PQ(-.10, -.06))], dL=[(0, 4), (1.8, 18), (2.0, -4), (2.3, 4), (4.0, 4)], bal=.6)
# fala3: conta nos estalos: as duas pinças batem o compasso do preço
fala3 = clipe(3.0, [(0, {'corpo': (2, 3, 0), 'olho.R': (-8, 0, 0), 'olho.L': (-8, 0, 0)}, (-.03, 0, .01)), (.75, {'corpo': (4, -3, 0), 'olho.R': (-10, 8, 4), 'olho.L': (-4, 8, 4)}, (.03, 0, -.02)), (1.5, {'corpo': (2, 3, 0), 'olho.R': (-8, -8, -4), 'olho.L': (-12, -8, -4)}, (-.03, 0, .01)), (2.25, {'corpo': (4, -3, 0), 'olho.R': (-14, 0, 0), 'olho.L': (-14, 0, 0)}, (.03, 0, -.02)), (3.0, {'corpo': (2, 3, 0), 'olho.R': (-8, 0, 0), 'olho.L': (-8, 0, 0)}, (-.03, 0, .01))],
    R=[(0, AB(.14, .06)), (.75, AB(.16, -.16)), (1.5, AB(.14, .06)), (2.25, AB(.16, -.16)), (3.0, AB(.14, .06))], L=[(0, PQ(.04, -.12)), (.75, PQ(.08, .16)), (1.5, PQ(.04, -.12)), (2.25, PQ(.08, .16)), (3.0, PQ(.04, -.12))], dR=[(0, 24), (.12, -5), (.4, 0), (1.35, 24), (1.62, -5), (1.9, 0), (2.85, 24), (3.0, 24)], dL=[(0, 0), (.65, 22), (.85, -5), (1.1, 0), (2.15, 22), (2.35, -5), (2.6, 0), (3.0, 0)])
# gesto: limpa o olho esquerdo na articulação da pinça pequena, pisca o outro, confere o lustro
OE = lambda x=0., z=0.: K((.42 + x, -.52, .90 + z), (-.62, -.30, .72), (-.6, .75, 0), None, (.9, .2, .2))
limpa = clipe(3.8, [(0, O0, (-.01, 0, -.02)), (.6, {'corpo': (3, 2, -4), 'olho.R': (0, 0, -22), 'olho.L': (18, 16, 0)}, (-.02, 0, -.02)), (1.0, {'corpo': (3, 2, -4), 'olho.R': (0, 0, -24), 'olho.L': (26, 24, 14)}, (-.02, 0, -.02)), (1.35, {'corpo': (3, 2, -4), 'olho.R': (4, 0, -24), 'olho.L': (10, 12, -14)}, (-.02, 0, -.02)), (1.7, {'corpo': (3, 2, -4), 'olho.R': (0, 0, -24), 'olho.L': (26, 24, 14)}, (-.02, 0, -.02)), (2.05, {'corpo': (3, 2, -4), 'olho.R': (4, 0, -24), 'olho.L': (10, 12, -14)}, (-.02, 0, -.02)), (2.6, {'corpo': (-1, 0, 0), 'olho.R': (-6, 0, 0), 'olho.L': (-14, 0, 0)}, (0, .01, .02)), (3.0, {'corpo': (-1, 0, 0), 'olho.R': (-6, 0, 10), 'olho.L': (-14, 0, -10)}, (0, .01, .02)), (3.8, O0, (-.01, 0, -.02))],
    L=[(0, GL), (.6, OE(.05, .0)), (1.0, OE(-.01, .03)), (1.35, OE(.03, -.05)), (1.7, OE(-.01, .03)), (2.05, OE(.03, -.05)), (2.7, PQ(.06, -.02)), (3.7, GL), (3.8, GL)], dL=[(0, 0), (.5, 12), (2.2, 12), (2.6, 0), (3.8, 0)], laco=0, olha=[[0, .8], [.4, .1], [2.3, .1], [2.8, .8]])
# gesto: esfrega as pinças, mercador feliz
EM = lambda s, u: K((s * (.40 + .02 * u), -.80 + .05 * u * s, .66 + .03 * u * s), (-s * .62, -.70, .34), (-s * .7, .6, .1), None, (s * .8, .2, .4))
def _esf(s): return [(0, GR if s < 0 else GL), (.5, EM(s, 1))] + [(.5 + .22 * i, EM(s, (-1) ** i)) for i in range(1, 9)] + [(2.75, EM(s, 0)), (3.4, GR if s < 0 else GL)]
esfrega = clipe(3.4, [(0, O0, (-.01, 0, -.02)), (.5, {'corpo': (7, 3, 0), 'olho.R': (-12, 0, -8), 'olho.L': (-12, 0, 8)}, (-.02, -.03, -.05)), (1.1, {'corpo': (7, -3, 0), 'olho.R': (-12, 6, -4), 'olho.L': (-12, 6, 10)}, (.02, -.03, -.06)), (1.7, {'corpo': (7, 3, 0), 'olho.R': (-12, -6, -10), 'olho.L': (-12, -6, 4)}, (-.02, -.03, -.05)), (2.3, {'corpo': (7, -3, 0), 'olho.R': (-14, 0, -6), 'olho.L': (-14, 0, 6)}, (.02, -.03, -.06)), (3.4, O0, (-.01, 0, -.02))], R=_esf(-1), L=_esf(1), laco=0, ev=[[.72, 'casca'], [1.16, 'casca'], [1.6, 'casca'], [2.04, 'casca']])
# vira no lugar: três patas por vez
def _vp(s, j, k): f = 0 if (j + (s == '.L')) % 2 == 0 else .5; return lambda t, f=f: .10 * max(0, S(t / .8, f)) ** .8
def vira_(t):
    u = t / .8; p = {'corpo': (3, 3 * S(u), 3 * S(u, .25)), 'torre': (0, -4 * S(u, -.12), 0), 'olho.R': (4 * S(u, .3), 6 * S(u), 0), 'olho.L': (4 * S(u, .5), 6 * S(u), 0)}; r = (0, 0, .012 + .02 * abs(S(u))); p = dict(p)
    for s, k in (('.R', -1), ('.L', 1)):
        for j in range(3): E.ik(p, r, f'perna{j}' + s, f'tibia{j}' + s, f'pe{j}' + s, E.b[f'pe{j}' + s][1] + V(0, 0, _vp(s, j, k)(t)), (k * .75, 0, 1.))
    return p, r
vira = (.8, 1, M(vira_, em='corpo', laco=True, R=lambda t: GR, L=lambda t: GL), {'fps': 24})
anims = dict(idle=idle, fala=fala, fala2=fala2, fala3=fala3, limpa=limpa, esfrega=esfrega, vira=vira)
if __name__ == '__main__': build('caranguejo', parts(), bones, 512, anims=anims, ao_dist=.5)
