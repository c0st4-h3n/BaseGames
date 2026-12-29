"""Candelabro (ramo do Mago), quatro estágios. Os dentes do forcado viram espetos de vela, como nos castiçais de igreja. O topo da chama mais alta fica em z = 1.06.
1 Dentes Acesos: uma vela torta espetada em cada dente. 2 Laço de Luz: ferro retorcido, três velas e um laço no meio. 3 Fogo-fátuo: anel solto girando no pescoço, com tocos acesos.
4 Clarão: rosácea de vitral com um olho de chama. PAVIO[estágio] = onde nascem as chamas (x, z), para o jogo pôr o brilho."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g_comum import *
PAVIO = {}; INC = V(0, -.57, .82)      # a vela fica quase em pé quando a arma está na guarda
def vela(i, o, h, r=.020, pan=.034, fl=.105, n=5, inc=0.):
    """aparador + vela + chama. o = centro do aparador; a chama nasce em o + INC * h"""
    d = INC + V(inc, 0, 0); d /= np.linalg.norm(d); o = V(*o); p = lambda a: tuple(o + d * a); k = fl / .105
    a = tubo(f'vela{i}', [p(-.012), p(0), p(.007), p(.011), p(h)], [0, pan, pan * .85, r * 1.15, r * .92], n=n, front=(0, -1, -.6), paint='vela', k=.36, seed=i, res=1.6, angle=50, tint='#62665f', glow=.30)
    f = tubo(f'chama{i}', [p(h - .004), p(h + fl * .10), tuple(o + d * (h + fl * .36) + V(.004, -.002, 0)), tuple(o + d * (h + fl) + V(-.006, .012, .008))], [.0025, .0075 * k, .0200 * k, 0], n=5, front=(0, -1, -.6), paint='chama', glow=1., res=1.3, tampa=False, angle=90); return a, f, tuple(np.round(p(h + fl * .3), 3))
def pingos(nome, L, sem=1, n=3, r=.007, cai=(0, .30, -1), meio=None):
    """cera escorrida: L = (x, y, z, comprimento)"""
    g = np.random.default_rng(sem); return repete([cone(f'{nome}{i}', (x, y, z), (g.uniform(-.08, .08), cai[1], cai[2]), h, r, n=n, meio=meio, paint='cera', res=1.3, glow=.30) for i, (x, y, z, h) in enumerate(L)])
def saia(o, L, inc=0.):
    """pingos na borda do aparador: L = (ângulo, comprimento)"""
    d = INC / np.linalg.norm(INC); X = V(1, 0, 0); F = np.cross(d, X); return [tuple(V(*o) + X * .027 * math.sin(rad(a)) - F * .027 * math.cos(rad(a))) + (h,) for a, h in L]
def candelabro(s):
    P = [cabo(-.62, .56, .0205, n=6 if s == 4 else 7, col=['#6b4a30', '#54392a', '#43302a', '#352a2c'][s - 1], fase=0., res=.85, lv=.8)]; PAVIO[s] = []; F = []
    P.append(tubo('punho', [(0, 0, -.09), (0, 0, 0), (0, 0, .085)], [.0232, .0250, .0230], n=6, paint='leather' if s < 3 else 'tira', col='#3c281e' if s < 3 else '#574a3a', tampa=False, res=1.3))
    P.append(tubo('luva', [(0, 0, .468), (0, 0, .482), (0, 0, .585), (0, 0, .605)], [.025, .030, .028, .018], n=7, res=1.4, tint='#626a66', rust=.6, tampa=False))
    def acende(i, o, h, **k): v, f, w = vela(i, o, h, **k); P.append(v); F.append(f); PAVIO[s].append(w)
    if s == 1:
        a, b = (.090, -.036, .862), (-.092, -.030, .818)
        for q, o in ((1, a), (-1, b)): P.append(tubo('dente' + 'ED'[q < 0], [(0, 0, .58), (.045 * q, .006, .604), (.084 * q, .018, .660), (.098 * q, .016, .765), o], [.0155, .0165, .0150, .0130, .0105], n=6, res=1.5, seed=4 + q, tint='#8a948e', rust=.5, angle=70))
        acende(1, a, .125); acende(2, b, .085, r=.0235, inc=-.10)
        P += pingos('pingo', saia(a, [(20, .06), (110, .085), (-70, .05), (190, .045)]) + saia(b, [(0, .075), (-100, .10), (80, .05), (170, .05)]), r=.0085); P += pingos('fio', [(.012, -.0235, .598, .11), (-.019, -.019, .596, .075)], 3, r=.0085, cai=(0, 0, -1), meio=1.1)
        return P + repete(F)
    X = [0, 0, .135, .155, .190][s]; E, D = (X, -.036, .820), (-X, -.030, .795)
    # dentes de ferro retorcido
    r = [.0150, .0150, .0145, .0135, .0125, .0110]
    for q, o in ((1, E), (-1, D)): P.append(tubo('dente' + 'ED'[q < 0], [(0, 0, .585), (X * .45 * q, .006, .590), (X * .88 * q, .016, .628), (X * 1.05 * q, .020, .700), (X * 1.03 * q, .004, .765), o], r, n=4, twist=560 * q, res=1.6, angle=25, seed=4, tint='#7d8782', rust=.42, tampa=False))
    repete(P[-2:])
    if s < 4:
        C = (0, -.040, .862); P.append(tubo('haste', [(0, 0, .60), (0, .014, .68), (0, .010, .78), C], [.0135, .0125, .0115, .0100], n=4, twist=500, res=1.6, angle=25, tint='#7d8782', rust=.42, tampa=False)); acende(1, C, .125)
        P.append(tubo('laco', [(.056 * math.sin(a), -.020 - .034 * math.cos(a), .705 + .044 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .0085, n=4 if s == 2 else 3, closed=True, front=(0, -1, 0), res=1.5, tint='#a07c3a', rust=.4))
    acende(2, E, .110, inc=.10); acende(3, D, .075, r=.0235, inc=-.14)
    k = [0, 0, 1., 1.25, 1.55][s]; g = saia(E, [(20, .07 * k), (110, .055 * k), (-80, .05 * k), (170, .045 * k)]) + saia(D, [(0, .06 * k), (-105, .085 * k), (75, .05 * k)] + ([(190, .05)] if s < 4 else [])) + (saia(C, [(30, .06), (-60, .085), (180, .05)]) if s < 4 else [])
    P += pingos('pingo', g, r=.0078 + .0006 * s); P += pingos('fio', [(.012, -.0235, .598, .12), (-.019, -.019, .596, .080), (.0255, -.005, .596, .095)], 3, r=.0085, cai=(0, 0, -1), meio=1.1)
    if s == 2:   # volutas para fora
        v = [(.050, .006, .596), (.112, .010, .568), (.164, .004, .588), (.172, -.018, .634), (.140, -.034, .644)]; P += repete([tubo('voluta' + 'ED'[q < 0], espelha(v, q), [.0105, .0105, .0098, .0080, 0], n=4, res=1.4, tint='#626a66', rust=.6, tampa=False) for q in (1, -1)])
    if s >= 3:   # anel solto em volta do pescoço, inclinado como quem gira
        R_ = .150 if s == 3 else .168; ti = rad(-32); cz = .515 if s == 3 else .500; an = lambda a: V(R_ * math.sin(a), -R_ * math.cos(a) * math.cos(ti), cz + R_ * (math.sin(a) * .22 + math.cos(a) * math.sin(ti)))
        P.append(tubo('anel', [an(a) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], (.012, .0055), n=3, side=(0, 0, 1), closed=True, res=1.4, tint='#a07a36', rust=.4, angle=40)); m = 4 if s == 3 else 3; t, f = [], []
        for i in range(m):
            o = an(2 * math.pi * (i + .5) / m); q = lambda a: o + INC * a; t.append(tubo(f'toco{i}', [q(-.010), q(.034)], [.0145, .0120], n=4, front=(0, -1, -.6), paint='cera', res=1.3, glow=.30)); f.append(tubo(f'fogo{i}', [q(.030), q(.060), q(.112)], [.003, .0145, 0], n=4, front=(0, -1, -.6), paint='chama', glow=1., tampa=False, angle=90)); PAVIO[s].append(tuple(np.round(q(.06), 3)))
        P += repete(t) + repete(f)
    if s == 4:   # rosácea com olho de chama, virada para o jogador
        ti = 34; c = V(0, -.014, .768); Ro = .118; M = eul(ti); w = lambda x, y, z: tuple(M @ V(x, y, z) + c); an = np.linspace(0, 2 * math.pi, 10)[:-1]
        P.append(plate('rosacea', [(Ro * math.sin(a), Ro * math.cos(a)) for a in an], .010, at=c, R=M, bone='r', paint='vitral', glow=.5, res=1.8)); P.append(tubo('caixilho', [w(Ro * math.sin(a), 0, Ro * math.cos(a)) for a in an], (.013, .014), n=3, closed=True, front=tuple(M @ V(0, -1, 0)), res=1.4, tint='#6b716c', rust=.45, angle=40))
        P.append(tubo('haste', [(0, 0, .60), w(0, .004, -Ro)], [.017, .014], n=4, tampa=False, tint='#626a66', rust=.55)); P.append(eye('olho', w(0, -.004, 0), tuple(M @ V(0, -1, 0)), .044, 'r', ('#d8f0a0', '#1c7a40'), slit=.9, n=6, flat_=.55)); PAVIO[s].append(tuple(np.round(w(0, -.04, 0), 3)))
        C = w(0, 0, Ro + .008); acende(1, C, .080, fl=.140)
    return P + repete(F)
if __name__ == '__main__': faz('g_candelabro', candelabro, size={4: 512}); print('## pavios', {k: v for k, v in PAVIO.items()})
