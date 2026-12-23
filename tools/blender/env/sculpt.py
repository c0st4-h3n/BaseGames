"""Vocabulário escultórico do pesadelo lúcido: mãos, figuras veladas sem rosto, olhos, halos/eclipses, vitrais ogivais, pináculos, velas, correntes."""
from lib import *

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))


def rot(v, ax, a): return Matrix.Rotation(a, 3, ax) @ v


def hand(p, L=1., curl=(.35, .25, .22, .28, .35), spread=.13, side=1, col=STONE, tip=None, det=2, n=5, wrist=.35, nail=None, wr=None, palm=True, bend=0., width=1.):
    """mão: pulso na origem, dedos para +Z, palma para -Y. curl por junta (polegar, indicador, médio, anelar, mínimo). side=1 polegar em +X"""
    tip = tip or mul(col, 1.35); q = lambda x, y, z: V((x * side * L * width, y * L, z * L)); flip = side < 0
    if palm:
        pts = [q(x, y, 0) for x in (-.115, .115) for y in (-.06, .07)] + [q(-.17, .055, .20), q(-.17, -.05, .20), q(.175, .06, .20), q(.17, -.055, .17)]
        pts += [q(-.185, .045, .39), q(-.18, -.045, .37), q(-.07, .07, .455), q(.06, .07, .465), q(.18, .055, .43), q(.17, -.05, .41), q(0, -.055, .43), q(.235, -.075, .16), q(.20, -.10, .24), q(-.13, -.085, .10), q(.0, -.045, .22)]
        p.hull(pts, col)
    # antebraço
    if wrist:
        r = .125 * L; w = wr or 1.; p.tube([q(0, bend, -wrist), q(0, bend * .3, -wrist * .5), q(0, 0, .06)], [r * 1.35 * w, r * 1.12 * w, r * .98], n + 1, jit=.05, colfn=lambda t: mixc(mul(col, .85), col, t))
    B = [(.165, -.03, .13, .82, .40, .070), (.135, .0, .425, spread * 1.1, .47, .053), (.045, .005, .455, spread * .25, .53, .056), (-.048, .005, .445, -spread * .55, .49, .053), (-.135, .0, .40, -spread * 1.5, .385, .046)]
    for i, (x, y, z, sp, ln, r) in enumerate(B):
        c = curl[i]; d = rot(Z, Y, sp * side); ax = rot(X, Y, sp * side)
        if i == 0: ax = rot(ax, Z, .9 * side); c0 = c * .5
        else: c0 = c * .8
        P = [q(x, y, z) - d * .05 * L]; R = [r * L]; base = q(x, y, z); d = rot(d, ax, c0); ph = (.44, .32, .24) if i else (.52, .48)
        for j, f in enumerate(ph):
            l = ln * f * L; e = base + d * l; k = 1 - .17 * (j + 1)
            if det > 1: P += [base.lerp(e, .5)]; R += [r * L * (k + .02) * .84]
            P += [e]; R += [r * L * k * (1.06 if j < len(ph) - 1 else .72)]; base = e; last = d.copy(); d = rot(d, ax, c)
        m = len(P); P.append(base + last * r * L * .9); R.append(0)
        p.tube(P, R, n, jit=.04, colfn=lambda t: mixc(col, tip, t * t))
        if nail:
            s = ax * r * L * .42
            bk = last.cross(ax).normalized(); k = r * L * (.52 if det > 1 else .6)
            o = base - last * r * L * 1.1 + bk * k; e = base + last * r * L * 1.9 + bk * k * .35; T = [o - s, o + s, e]
            p.face(T, nail, two=True, moss=0)


def ring(p, c, r0, r1, n=16, col=GOLD, axis='y', glow=False, th=0., a0=0., a1=2 * pi, cols=None, gaps=(), two=True):
    """aro no plano perpendicular a axis; th = espessura (0 = chapa dupla face)"""
    c = V(c)
    def q(a, r, o=0.): return c + (V((cos(a) * r, o, sin(a) * r)) if axis == 'y' else V((cos(a) * r, sin(a) * r, o)))
    for i in range(n):
        if i in gaps: continue
        a, b = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n); cc = cols(i) if cols else col
        if not th:
            f = [q(a, r0), q(a, r1), q(b, r1), q(b, r0)]; p.face(f, cc, [.85, 1.15, 1.15, .85], glow=glow, two=two, moss=0)
        else:
            h = th / 2; A = [q(a, r0, -h), q(a, r1, -h), q(a, r1, h), q(a, r0, h)]; B = [q(b, r0, -h), q(b, r1, -h), q(b, r1, h), q(b, r0, h)]; m = sum(A + B, V((0, 0, 0))) / 8
            fs = [[A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k]] for k in range(4)]
            if gaps or a1 - a0 < 6.2: fs += [A, B]
            p.convex(fs, cc, m, glow=glow, moss=.3)


def rays(p, c, r, l, n, w=.05, col=GOLD, axis='y', glow=False, a0=0., a1=2 * pi, alt=.55, two=True, skip=()):
    """lâminas radiais"""
    c = V(c); full = a1 - a0 > 6.2
    for i in range(n):
        if i in skip: continue
        a = lerp(a0, a1, i / (n if full else n - 1)); k = l * (alt if i % 2 else 1.); d = V((cos(a), 0, sin(a))) if axis == 'y' else V((cos(a), sin(a), 0)); t = V((-sin(a), 0, cos(a))) if axis == 'y' else V((-sin(a), cos(a), 0))
        p.face([c + d * r - t * w, c + d * (r + k), c + d * r + t * w], [mul(col, .8), mixc(col, (1, 1, 1), .25), mul(col, .8)], glow=glow, two=two, moss=0)


def eclipse(p, c, r, n=16, spikes=16, l=.5, disc=True, dcol=(.10, .09, .10), glow=True, w=.12, two=True):
    """sol negro: disco escuro, aro de ouro e coroa de lâminas"""
    c = V(c)
    if disc:
        for s in ((1, -1) if two else (1,)):
            P = [c + V((cos(2 * pi * i / n) * r, -.01 * s, sin(2 * pi * i / n) * r)) for i in range(n)]; p.face(P if s > 0 else P[::-1], dcol, moss=0, jit=0)
    ring(p, c + V((0, -.02 if not two else 0, 0)), r, r * (1 + w), n, G_GOLD if glow else GOLD, glow=glow, two=two)
    rays(p, c, r * (1 + w * 1.05), l * r, spikes, r * .055, GOLD, two=two)


def eye(p, at=(0, 0, 0), w=1., h=None, lids=GOLD, iris=(G_PALE, G_GOLD, G_AMB), lash=7, tear=0., open_=1., light=1., pupil='slit', sclera=(.11, .095, .10)):
    """olho amendoado no plano local (frente -Y), íris emissiva dourada e pupila em fenda"""
    h = h or w * .5; h *= open_; n = 6
    with p.at(at):
        U = [V((lerp(-.5, .5, i / n) * w, 0, h * .5 * (sin(pi * i / n) ** .8))) for i in range(n + 1)]; D = [V((v.x, 0, -v.z * .85)) for v in U]
        p.face([V((v.x, -.01, v.z)) for v in D] + [V((v.x, -.01, v.z)) for v in U[::-1][1:-1]], sclera, moss=0, jit=0)
        r = min(h * .47, w * .27); m = 10; q = lambda a, k: V((cos(a) * r * k, -.03, max(-h * .43, min(h * .46, sin(a) * r * k))))
        for i in range(m):
            a, b = 2 * pi * i / m, 2 * pi * (i + 1) / m; p.face([q(a, .40), q(a, 1), q(b, 1), q(b, .40)], [iris[0], iris[2], iris[2], iris[0]] if i % 2 else [iris[0], iris[1], iris[1], iris[0]], glow=True)
        if pupil == 'slit': p.face([(-r * .20, -.045, 0), (0, -.045, -r * .95), (r * .20, -.045, 0), (0, -.045, r * .95)], (.03, .02, .03), moss=0); p.face([q(2 * pi * i / m, .42) for i in range(m)], iris[0], glow=True)
        t = w * .055; o = w * .07
        for C, s in ((U, 1), (D, -1)):
            for a, b in zip(C, C[1:]):
                ka, kb = [1 + .9 * (abs(v.x) / w < .4) for v in (a, b)]; A, B = a + V((0, 0, s * t * ka)), b + V((0, 0, s * t * kb)); O = V((0, -o, 0))
                f = [a + O, b + O, B + O * .5, A + O * .5]; p.convex([f, [a, b, b + O, a + O], [A, B, B + O * .5, A + O * .5]], lids, (a + b + A + B) / 4 + V((0, o, 0)), ks=[[1.2, 1.2, .85, .85], None, None], moss=.2)
        for i in range(lash):
            a = lerp(.35, pi - .35, i / max(1, lash - 1)); b = V((cos(a) * w * .5, -.02, sin(a) * h * .5 + t * 1.6)); d = V((cos(a) * .75, 0, sin(a) + .25)).normalized(); s = V((-d.z, 0, d.x)) * w * .028; p.face([b - s, b + d * w * (.24 if i % 2 else .15), b + s], lids, two=True, moss=0)
        if tear:
            for x, l, ww in ((0, tear, .05), (-w * .16, tear * .55, .03)): z = -h * .42; p.face([(x - ww * w, -.05, z), (x - ww * w * .6, -.05, z - l * .9), (x, -.05, z - l), (x + ww * w * .6, -.05, z - l * .9), (x + ww * w, -.05, z)], [G_BLD2, G_BLOOD, G_BLOOD, G_BLOOD, G_BLD2], glow=True); 
            p.light((0, -.5, -h * .4 - tear * .5), G_BLOOD, light * .7)
        if light: p.light((0, -w * .6, 0), G_GOLD, light * w, R=4.5 * max(1, w))


def ogive(w, h, k=1.):
    """altura do intradorso ogival em x (|x|<=w/2), nascença em h - rise"""
    rise = w * .95 * k; R = (rise * rise + w * w / 4) / w
    return (lambda x: h - rise + math.sqrt(max(0, R * R - (abs(x) + R - w / 2) ** 2))), h - rise


def lancet(p, w, h, at=(0, 0, 0), cols=2, rows=3, fr=.12, t=.14, frame=STONE_L, blood=.22, k=1., lk=1., seg=3, gold=True, sill=True, dim=1., side=True):
    """vitral ogival: vidros dourados/sangue por célula, moldura e caixilhos"""
    top, zs = ogive(w, h); xs = [lerp(-w / 2, w / 2, i / cols) for i in range(cols + 1)]
    with p.at(at):
        for r in range(rows):
            z0, z1 = zs * r / rows, zs * (r + 1) / rows
            for a, b in zip(xs, xs[1:]):
                f = lambda z: mixc(G_PALE, G_AMB, clamp(z / h * 1.05 + p.rnd(-.12, .12)))
                bl = p.r.random() < blood; c0, c1 = ((G_BLD2, G_BLOOD) if bl else (f(z0), f(z1))); p.face([(a, -.02, z0), (b, -.02, z0), (b, -.02, z1), (a, -.02, z1)], [mul(c0, dim), mul(c0, dim), mul(c1, dim), mul(c1, dim)], glow=True)
        N = seg * 2; X_ = [lerp(-w / 2, w / 2, i / N) for i in range(N + 1)]
        P = [(x, -.02, top(x)) for x in X_[::-1]]; c = G_BLOOD if blood > .5 else G_GOLD; p.face(P, [mul(mixc(c, G_DEEP, .35), dim)] * len(P), glow=True)
        O = [(-w / 2, 0)] + [(x, top(x)) for x in X_] + [(w / 2, 0)]; O[1] = (-w / 2, zs); O[-2] = (w / 2, zs); m = (0, h * .45)
        E = [(q[0] + (fr if q[0] > 0 else -fr) * min(1, abs(q[0]) / (w * .35)), q[1] + fr * 1.5 * (q[1] > zs * .9) * (1.6 if abs(q[0]) < .01 else .7)) for q in O]
        for i in range(len(O) - 1):
            a, b, A, B = O[i], O[i + 1], E[i], E[i + 1]; p.face([(A[0], -t, A[1]), (a[0], -t, a[1]), (b[0], -t, b[1]), (B[0], -t, B[1])], GOLD if gold else frame, [.75, 1.15, 1.15, .75], moss=.2)
            if side: p.face([(A[0], 0, A[1]), (A[0], -t, A[1]), (B[0], -t, B[1]), (B[0], 0, B[1])], frame, moss=.2)
        bw = min(.045, w * .05)
        for x in xs[1:-1]: p.face([(x - bw, -.05, 0), (x + bw, -.05, 0), (x + bw, -.05, top(x)), (x - bw, -.05, top(x))], OBS, moss=0)
        for r in range(1, rows + 1): z = zs * r / rows; p.face([(-w / 2, -.055, z - bw), (w / 2, -.055, z - bw), (w / 2, -.055, z + bw), (-w / 2, -.055, z + bw)], OBS, moss=0)
        if sill: p.box(w + fr * 2.6, t * 2, fr, (0, -t * .8, -fr), frame, back=False, bottom=True)
        p.light((0, -.6, h * .45), G_GOLD, lk * min(1.6, w * h * .8), R=5.5)


def pinnacle(p, at, w, h, col=STONE, shaft=.4, gold=True, crock=0, n=4, lean=(0, 0), gab=True, yaw=0.):
    """pináculo gótico: fuste, gabletes e agulha com cogulhos e ponta de ouro"""
    x, y, z = at; hs = h * shaft
    with p.at(at, yaw):
        if hs > .05: p.box(w, w, hs, col=col, taper=.94, top=False)
        if gab:
            for k in range(4):
                with p.at((0, 0, hs), yaw=k * pi / 2): p.face([(-w * .56, -w * .54, -w * .1), (w * .56, -w * .54, -w * .1), (0, -w * .42, w * .95)], mul(col, 1.45), [.7, .7, 1.2])
        T = V((lean[0], lean[1], h)); a = w * .62; B = [V((cos(2 * pi * i / n + pi / n) * a * (1.0 if n == 4 else .85), sin(2 * pi * i / n + pi / n) * a * (1. if n == 4 else .85), hs)) for i in range(n)]; M = [v.lerp(V((T.x, T.y, h)), .5) - V((v.x, v.y, 0)) * .10 for v in B]
        for i in range(n): j = (i + 1) % n; p.face([B[i], B[j], M[j], M[i]], col, [.85, .85, 1.25, 1.25]); p.face([M[i], M[j], T], col, [1.2, 1.2, 1.6])
        for i in range(crock):
            for k in range(n):
                f = (i + .7) / (crock + .6); q = B[k].lerp(T, f); d = V((B[k].x, B[k].y, 0)).normalized(); s = w * .2 * (1.2 - f); p.face([q - Z * s, q + d * s * 1.5 + Z * s * .9, q + Z * s * .9], GOLD if gold else mul(col, 1.4), two=True, moss=0)
        if gold: g = w * .2; p.lathe([(0, -g * .6), (g, g * .5), (0, g * 3.2)], 4, GOLD, at=T, moss=0)


def candle(p, x, y, z, h, r=.05, n=4, col=(.84, .74, .61), light=0., fl=1.):
    """vela barata: corpo com topo iluminado + chama"""
    a0 = p.rnd(0, 1.5); lx, ly = p.rnd(-.02, .02), p.rnd(-.02, .02); q = lambda a, k, zz: V((x + cos(a0 + 2 * pi * a / n) * r * k + lx * (zz - z) / h, y + sin(a0 + 2 * pi * a / n) * r * k + ly * (zz - z) / h, zz)); top = mixc(col, (1., .70, .36), .45)
    for i in range(n): p.face([q(i, 1.12, z), q(i + 1, 1.12, z), q(i + 1, .9, z + h), q(i, .9, z + h)], [mul(col, .5), mul(col, .5), top, top], moss=0)
    p.face([q(i, .9, z + h) for i in range(n)], mixc(top, G_PALE, .4), moss=0)
    f = r * 1.05 * fl; H = r * 5. * fl; b = z + h + r * .3; o = V((x + lx + p.rnd(-.3, .3) * r, y + ly, b + H))
    B = [V((x + lx + cos(2.1 * i + a0) * f * .75, y + ly + sin(2.1 * i + a0) * f * .75, b + H * .28)) for i in range(3)]; d = V((x + lx, y + ly, b - r * .25))
    for i in range(3): p.face([B[i], B[(i + 1) % 3], o], [G_PALE, G_PALE, G_AMB], glow=True); p.face([d, B[(i + 1) % 3], B[i]], [G_AMB, G_PALE, G_PALE], glow=True)
    if light: p.light((x, y, z + h + .25), G_GOLD, light)


def chain(p, a, b, l=.34, w=.09, col=IRON_L):
    """corrente: elos-losango alternados"""
    a, b = V(a), V(b); D = b - a; m = max(1, round(D.length / l)); d = D.normalized(); x = (X if abs(d.x) < .8 else Y).cross(d).normalized(); y = d.cross(x)
    for i in range(m):
        c = a + D * (i + .5) / m; u, v = (x, y) if i % 2 else (y, x); e = D.length / m * .62; P = [c - d * e, c + u * w, c + d * e, c - u * w]; t = v * w * .3
        for s in (1, -1):
            f = [c + t * s, None, None]
            for k in range(4): g = [c + t * s, P[k], P[(k + 1) % 4]]; nrm = (g[1] - g[0]).cross(g[2] - g[0]); p.face(g if nrm.dot(t * s) > 0 else g[::-1], col, [1.3, .8, .8], moss=0)


def figure(p, h=5., at=(0, 0, 0), yaw=0., robe=STONE, face=BONE, n=10, hands='pray', hood=True, weep=0., halo=1, detail=True, sway=.0, flare=1.):
    """figura velada sem rosto, proporção alongada. frente -Y"""
    with p.at(at, yaw):
        prof = [(.20 * flare, 0), (.165 * flare, .05), (.118, .32), (.098, .52), (.110, .64), (.128, .735), (.095, .79)]; R = []
        for j, (r, z) in enumerate(prof):
            pl = .15 * (1 - z / .8) + .04; sx = lerp(1., 1.28, smooth(.45, .72, z)); sy = lerp(1., .72, smooth(.45, .72, z))
            R.append([V((cos(a) * r * h * sx * (1 + pl * (1 if i % 2 else -1)) + sway * h * sin(z * 3.2), sin(a) * r * h * sy * (1 + pl * (1 if i % 2 else -1)), z * h)) for i in range(n) for a in [2 * pi * (i + .5) / n - pi / 2]])
        for A, B in zip(R, R[1:]):
            for i in range(n): j = (i + 1) % n; p.face([A[i], A[j], B[j], B[i]], robe, [.9, .9, 1.12, 1.12])
        o = V((sway * h * sin(.8 * 3.2), 0, 0)); hx, hz = .058 * h, .865 * h
        # rosto liso de porcelana
        with p.at(o + V((0, -.014 * h, hz)), rot=(.16, 0, 0)):
            p.lathe([(0, -.088 * h), (.028 * h, -.068 * h), (.045 * h, -.022 * h), (.049 * h, .025 * h), (.034 * h, .066 * h), (0, .08 * h)], 8, face, phase=pi / 8, sy=1.12, moss=.15)
            if detail: p.face([(-.004 * h, -.0565 * h, .03 * h), (0, -.0655 * h, -.02 * h), (.004 * h, -.0565 * h, .03 * h)], mul(face, 1.1), moss=0)
            if weep:
                for s in (-1, 1): x = s * .020 * h; p.face([(x - .006 * h, -.0535 * h, .022 * h), (x + .006 * h, -.0535 * h, .022 * h), (x + .008 * h, -.0565 * h, -.02 * h), (x * .85 + .003 * h, -.050 * h, -.065 * h), (x * .85 - .003 * h, -.050 * h, -.065 * h), (x - .008 * h, -.0565 * h, -.02 * h)][::-1], [G_BLD2, G_BLD2, G_BLOOD, G_BLOOD, G_BLOOD, G_BLOOD], glow=True)
                p.light((0, -.14 * h, -.02 * h), G_BLOOD, weep, R=1.2 * h)
        if hood:  # véu/capuz aberto na frente
            m = 9 if n > 8 else 7; hp = [(.150, .70), (.098, .775), (.073, .84), (.080, .90), (.062, .965), (.0, 1.0)]; H = []
            for r, z in hp:
                a_open = .55 if z < .96 else .3; H.append([o + V((sin(a) * r * h * (1.18 if z < .8 else 1), cos(a) * r * h * (1. if z < .8 else 1.12) + .012 * h, z * h)) for i in range(m) for a in [lerp(-(pi - a_open), pi - a_open, i / (m - 1))]])
            for A, B in zip(H, H[1:]):
                for i in range(m - 1):
                    f = [A[i], B[i], B[i + 1], A[i + 1]]; f = f if (B[i + 1] - B[i]).length > 1e-4 else [A[i], B[i], A[i + 1]]; p.face(f, mul(robe, 1.18), [.9, 1.12, 1.12, .9][:len(f)] if len(f) == 4 else None); p.face([v - V((0, .004 * h, 0)) for v in f[::-1]], mul(robe, .45), moss=0)
        if hands == 'pray':
            for s in (-1, 1): p.tube([o + V((s * .135 * h, -.01 * h, .70 * h)), o + V((s * .118 * h, -.085 * h, .575 * h)), o + V((s * .03 * h, -.150 * h, .635 * h))], [.036 * h, .044 * h, .026 * h], 5, mul(robe, 1.08))
            for s in (-1, 1): p.convex([[(s * .002 * h, -.170 * h, .625 * h), (s * .002 * h, -.158 * h, .735 * h), (s * .002 * h, -.132 * h, .625 * h)], [(s * .018 * h, -.160 * h, .62 * h), (s * .004 * h, -.156 * h, .73 * h), (s * .018 * h, -.134 * h, .62 * h)], [(s * .002 * h, -.170 * h, .625 * h), (s * .018 * h, -.160 * h, .62 * h), (s * .004 * h, -.156 * h, .735 * h)], [(s * .002 * h, -.132 * h, .625 * h), (s * .018 * h, -.134 * h, .62 * h), (s * .004 * h, -.156 * h, .735 * h)]], face, (s * .007 * h, -.152 * h, .65 * h), moss=0)
            p.box(.075 * h, .05 * h, .03 * h, o + V((0, -.150 * h, .60 * h)), GOLD, bottom=True, moss=0)
        if halo:
            c = o + V((0, .065 * h, .885 * h)); r = .125 * h; hn = 14 if n > 8 else 9; ring(p, c, r, r * 1.13, hn, G_GOLD, glow=True); rays(p, c, r * 1.15, r * .62, hn, r * .07, GOLD)
            p.light(c + V((0, .14 * h, 0)), G_GOLD, .5); p.light(c + V((0, -.25 * h, .12 * h)), G_GOLD, .5 * halo, R=h)


def stainrose(p, c, r, n=10, lk=1., blood=True):
    """rosácea: pétalas de vidro dourado e sangue, aro de ouro"""
    c = V(c); q = lambda a, k, y=-.03: c + V((cos(a) * r * k, y, sin(a) * r * k))
    for i in range(n):
        a, b = 2 * pi * i / n + .06, 2 * pi * (i + 1) / n - .06; m = (a + b) / 2; g = G_BLOOD if blood and i % 2 else G_GOLD
        p.face([q(a, .32), q(a, .72), q(m, .92), q(b, .72), q(b, .32)], [mixc(g, G_PALE, .4), g, mul(g, .85), g, mixc(g, G_PALE, .4)], glow=True)
    p.face([q(2 * pi * i / n, 1.02, -.01) for i in range(n)], OBS, moss=0); p.face([q(2 * pi * i / 6, .24) for i in range(6)], G_PALE, glow=True)
    ring(p, c + V((0, -.05, 0)), r, r * 1.14, n + 2, GOLD, th=.12); p.light(c + V((0, -.8, 0)), G_GOLD, lk * r * 1.2, R=6)


def thorns(p, pts, r, col=OBS, n=4, step=1, l=.35, tip=None, seed=0, rad=None, two=False, every=1):
    """galho espinhoso: tubo + espinhos (tetraedros de 3 faces)"""
    pts = [V(v) for v in pts]; R = rad or [lerp(r, r * .25, i / (len(pts) - 1)) for i in range(len(pts))]; tip = tip or mul(col, 2.2); p.tube(pts, R, n, colfn=lambda t: mixc(col, mul(col, 1.5), t), jit=.08)
    for i in range(1, len(pts) - 1, every):
        d = (pts[i + 1] - pts[i - 1]).normalized(); u = V((p.rnd(-1, 1), p.rnd(-1, 1), p.rnd(-.3, 1))); u = (u - d * u.dot(d)).normalized(); s = d.cross(u); b = R[i] * .75; L = l * p.rnd(.7, 1.3); T = pts[i] + u * (L + R[i]) + d * L * .35
        P = [pts[i] + d * b * 1.4, pts[i] - d * b * .9 + s * b, pts[i] - d * b * .9 - s * b]
        p.convex([[P[0], P[1], T], [P[1], P[2], T], [P[2], P[0], T]], [col, col, tip], pts[i] + u * L * .3, moss=0)


def arch_band(p, w, h, d, th, y=0., n=10, col=STONE, k=1., alt=None, base=0., inner=True, seg_var=.12):
    """aduelas de arco ogival: vão w x h, espessura th, profundidade d (centrado em y)"""
    top, zs = ogive(w, h, k); X_ = [w / 2 * sin(pi * (i / n - .5)) for i in range(n + 1)]; I = [V((-w / 2, y, base))] + [V((x, y, max(zs, top(x)) if 0 < i < n else zs)) for i, x in enumerate(X_)] + [V((w / 2, y, base))]
    top2, zs2 = ogive(w + 2 * th, h + th * 1.45, k); O = [V((-w / 2 - th, y, base))] + [V((x * (1 + 2 * th / w), y, max(zs, top2(x * (1 + 2 * th / w))) if 0 < i < n else zs)) for i, x in enumerate(X_)] + [V((w / 2 + th, y, base))]
    for i in range(len(I) - 1):
        a, b, A, B = I[i], I[i + 1], O[i], O[i + 1]; F = V((0, -d / 2, 0)); m = (a + b + A + B) / 4; c = mul(alt if alt and i % 2 else col, 1 + p.rnd(-seg_var, seg_var)); fs = [[a + F, b + F, B + F, A + F], [a - F, b - F, B - F, A - F], [A + F, B + F, B - F, A - F]] + ([[a + F, b + F, b - F, a - F]] if inner else []); p.convex(fs, c, m, ks=[[1.2, 1.2, .8, .8]] * 2 + [None] * 2)
    return I, O


def drape(p, a, b, z1, sag=.2, col=CRIM, n=4, tear=.25):
    """pano pendurado entre dois pontos, barra rasgada"""
    a, b = V(a), V(b)
    for i in range(n):
        u, v = i / n, (i + 1) / n; f = lambda t: a.lerp(b, t) - Z * sag * sin(pi * t); g = lambda t, e: V((*a.lerp(b, t).xy, z1 + e)) + V((0, -.05 * sin(t * 14), 0)); A, B = f(u), f(v); C, D = g(v, p.rnd(-tear, tear)), g(u, p.rnd(-tear, tear)); M = (C + D) / 2 - Z * p.rnd(0, tear); p.face([A, D, M, C, B], [mul(col, .7), mul(col, 1.1), mul(col, 1.1), mul(col, 1.1), mul(col, .7)], two=True, moss=0)
