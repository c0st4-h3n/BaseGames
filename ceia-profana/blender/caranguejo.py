"""Caranguejo-Torre: eremita que mora numa torre em ruínas. Mercador."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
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
        P.append(loft('haste' + s, [(e0, .045, .045), (e1, .03, .03), (e2, .036, .036)], n=6, bone='olho' + s, paint='shell')); P.append(eye('olho' + s, tuple(e2 + V(0, -.01, .03)), (k * .12, -1, .12), .078, 'olho' + s, ('#8dff9a', '#127a5a'), n=10)); P.append(lathe('nuca' + s, [(.082, 0), (.07, .04), (.04, .07), (0, .078)], at=tuple(e2 + V(0, -.008, .03)), R=zto((-k * .12, 1, -.12)), n=9, bone='olho' + s, paint='shell')); P.append(lid('palp' + s, tuple(e2 + V(0, -.01, .03)), (k * .12, -1, .12), .078, 'olho' + s, 'shell', tilt=-k * 14, cut=.18))
        P.append(loft('antena' + s, [(V(k * .07, -.50, .58), .014, .014), (V(k * .16, -.78, .86), .009, .009), (V(k * .38, -.98, .92), 0, 0)], n=4, bone='olho' + s, paint='shell'))
        for j in range(2): P.append(loft(f'boca{j}' + s, [(V(k * (.05 + .06 * j), -.49, .50), .034, .028), (V(k * (.06 + .07 * j), -.56, .42), .028, .022), (V(k * (.03 + .05 * j), -.58, .33), 0, 0)], n=5, bone=B, paint='shell', col='#8a3a2c'))
        # pinças: a direita é enorme
        big = 1.35 if k < 0 else .95; a0, a1, a2 = V(k * .36, -.26, .55), V(k * .62, -.46, .62), V(k * .56, -.78, .60)
        P.append(loft('braco' + s, [(a0, .09, .09), (a0 * .4 + a1 * .6, .105 * big, .10 * big), (a1, .085 * big, .085 * big)], n=8, bone='arm' + s, paint='shell')); P.append(loft('fore' + s, [(a1 + V(k * .02, .05, 0), .05, .05), (a1, .095 * big, .095 * big), (a2, .085 * big, .085 * big)], n=8, bone='fore' + s, paint='shell'))
        d = V(-k * .18, -.95, .28); d /= np.linalg.norm(d); o = a2
        P.append(loft('pinca' + s, [(o - d * .04, .05, .05), (o + d * .07 * big, .13 * big, .105 * big), (o + d * .2 * big, .155 * big, .115 * big), (o + d * .33 * big + V(k * .055, 0, .0) * big, .085 * big, .075 * big), (o + d * .48 * big + V(k * .055, 0, 0) * big, .05 * big, .045 * big), (o + d * .6 * big + V(k * .0, 0, 0), 0, 0)], n=9, bone='hand' + s, paint='shell', front=(0, 0, 1), res=1.15, angle=65))
        q0 = o + d * .24 * big + V(-k * .09, 0, .0) * big; P.append(loft('polegar' + s, [(q0 - d * .05, .05 * big, .05 * big), (q0 + d * .08 * big + V(-k * .035, 0, 0) * big, .05 * big, .052 * big), (q0 + d * .2 * big + V(-k * .03, 0, 0) * big, .034 * big, .035 * big), (q0 + d * .33 * big + V(k * .035, 0, 0) * big, 0, 0)], n=7, bone='dedo' + s, paint='shell', front=(0, 0, 1), angle=65))
        for j, (y, rr) in enumerate(((-.12, .62), (.12, .74), (.36, .72))):
            a, b, c_, d_ = V(k * .36, y, .52), V(k * (rr - .06), y - .06 + .12 * j, .80 - .05 * j), V(k * (rr + .26), y - .16 + .2 * j, .42), V(k * (rr + .30), y - .24 + .26 * j, .0); P.append(loft(f'perna{j}a' + s, [(a, .06, .07), (b, .062, .075)], n=7, bone=f'perna{j}' + s, paint='shell')); P.append(loft(f'perna{j}b' + s, [(d_, 0, 0), (d_ * .8 + c_ * .2, .022, .026), (c_, .046, .055), (b, .06, .07), (b + V(-k * .03, 0, .03), .02, .02)], n=7, bone=f'perna{j}' + s, paint='shell'))
    return P
bones = [('root', None, (0, 0, 0), (0, 0, .2)), ('corpo', 'root', (0, 0, .55), (0, 0, .8)), ('torre', 'corpo', (0, .3, .7), (0, .3, 1.5))]
for s, k in (('.R', -1), ('.L', 1)):
    bones += [('olho' + s, 'corpo', (k * .13, -.4, .62), (k * .2, -.5, .95)), ('arm' + s, 'corpo', (k * .36, -.26, .55), (k * .62, -.46, .62)), ('fore' + s, 'arm' + s, (k * .62, -.46, .62), (k * .56, -.78, .6)), ('hand' + s, 'fore' + s, (k * .56, -.78, .6), (k * .5, -1.1, .68)), ('dedo' + s, 'hand' + s, (k * .45, -.98, .68), (k * .4, -1.2, .72))]
    bones += [(f'perna{j}' + s, 'root', (k * .36, y, .52), (k * .7, y, .6)) for j, y in enumerate((-.12, .12, .36))]
def idle(t): b = S_(t); return {'corpo': (1.5 * b, 0, 2 * S_(t, 1, .3)), 'torre': (1.6 * S_(t, 1, .1), 1.2 * S_(t, 1, .4), 0), 'olho.R': (8 * S_(t, 1, .2), 8 * S_(t, 2, .1), 14 * S_(t, 1, .5)), 'olho.L': (8 * S_(t, 1, .6), 8 * S_(t, 2, .4), 14 * S_(t, 1, .1)), 'arm.R': (5 * b, 0, 3 * b), 'arm.L': (-5 * S_(t, 1, .2), 0, 0), 'dedo.R': (0, 0, -10 + 10 * max(0, S_(t, 3)) ** 3), 'dedo.L': (0, 0, 10 - 16 * max(0, S_(t, 3, .4)) ** 3)}, (0, 0, .02 * b)
def talk(t): p, r = idle(t); p.update({'arm.R': (-18 + 12 * S_(t, 2), 0, 10 * S_(t, 1)), 'dedo.R': (0, 0, -20 * max(0, S_(t, 5))), 'dedo.L': (0, 0, 20 * max(0, S_(t, 5, .5))), 'corpo': (4 * S_(t, 2), 0, 4 * S_(t, 1))}); return p, (0, 0, .03 * abs(S_(t, 2)))
anims = dict(idle=(4., 1, idle), talk=(2.6, 1, talk))
if __name__ == '__main__': build('caranguejo', parts(), bones, 512, anims=anims, ao_dist=.5)
