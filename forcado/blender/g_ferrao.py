"""Ferrão (ramo do Assassino), quatro estágios. Cabo curto e escuro enrolado em pano, ponta em z = .92.
1 Dente Fino: os dois dentes do forcado batidos até virarem duas garras finas, curvas para o mesmo lado. 2 Passo de Raposa: gancho de podar e rabo de raposa.
3 Arremesso: três dentes soltos no pescoço e um dente do meio que se destaca. 4 Sombra: garras de vidro escuro lascado e gola de penas de corvo."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g_comum import *
def garra(nome, pts, w, e, paint='fio', n=4, **kw): return tubo(nome, pts, [(a, b) if a else 0 for a, b in zip(w, e)], n=n, paint=paint, angle=40, res=kw.pop('res', 1.9), tampa=False, **kw)
def ferrao(s):
    pano = ['#6a5a5e', '#574a56', '#463c4e', '#2a2536'][s - 1]; P = [cabo(-.40, .505, .0165, torto=.003, n=7, col=['#3a2a20', '#33251e', '#2a1f1c', '#1f1a1e'][s - 1], fase=1.2, res=.9, lv=.6)]
    P.append(tubo('pano', [(0, 0, -.125), (0, 0, -.11), (0, 0, .08), (0, 0, .25), (0, 0, .405), (0, 0, .425)], [.0175, .0218, .0203, .0196, .0210, .0178], n=7, paint='tira', col=pano, tampa=False, res=1.2, lv=.8))
    P.append(tubo('pescoco', [(0, 0, .435), (0, 0, .450), (0, 0, .505), (0, 0, .540)], [.0185, .0250, .0230, (.026, .013)], n=7, tint='#5d6462', rust=.5, res=1.5)); P.append(tubo('pomo', [(0, 0, -.425), (0, 0, -.405), (0, 0, -.375)], [.010, .0215, .0185], n=6, tint='#5d6462', rust=.6))
    # duas garras paralelas: sobem retas e fecham para a esquerda, como foicinhas gêmeas
    E = .0055; pt = 'fio' if s < 4 else 'vidro'; G = dict(tint='#a3aca5', rust=[.34, .28, .24, 0][s - 1], corte=1.) if s < 4 else dict(glow=.30)
    if s < 4:
        A = [(.012, 0, .515), (.034, .008, .575), (.055, .016, .665), (.060, .012, .760), (.038, -.006, .845), (-.014, -.034, .900), (-.092, -.066, .920)]; B = [(-.012, 0, .515), (-.022, .008, .560), (-.020, .016, .625), (-.028, .010, .690), (-.056, -.004, .742), (-.104, -.026, .770), (-.172, -.052, .772)]
        wa, wb = [.010, .0125, .0185, .0215, .0200, .0135, 0], [.010, .0125, .0165, .0190, .0175, .0115, 0]; k = [1., 1.08, 1.12][s - 1]
    else:   # vidro lascado: mais largo, quebrado em degraus
        A = [(.010, 0, .515), (.040, .008, .570), (.070, .016, .655), (.066, .014, .690), (.074, .008, .780), (.050, -.008, .850), (.020, -.024, .880), (-.030, -.044, .898), (-.130, -.080, .920)]; B = [(-.010, 0, .515), (-.028, .008, .555), (-.034, .016, .620), (-.050, .012, .655), (-.060, .004, .715), (-.112, -.020, .758), (-.130, -.030, .776), (-.232, -.066, .780)]
        wa, wb, k = [.010, .0170, .0310, .0220, .0345, .0320, .0225, .0215, 0], [.010, .0160, .0260, .0190, .0290, .0245, .0165, 0], 1.
    for nm, L, w, sd in (('garraA', A, wa, 3), ('garraB', B, wb, 8)): P.append(garra(nm, L, [x * k for x in w], [.011] + [E * (1 if s < 4 else 1.5)] * (len(w) - 2) + [0], pt, seed=sd, **G))
    # ponta solta do pano: pende para o chão (na guarda, o chão é -.6 z + .74 y)
    P.append(fita('ponta_pano', [(.012, -.018, .420), (.030, -.014, .408), (.040, .016, .372), (.036, .060, .340), (.046, .108, .300)], .0105, col=pano, res=1.1, lv=.8))
    if s in (2, 3):
        # gancho de poda em forma de anzol, ferro bruto
        P.append(tubo('gancho', [(.012, 0, .482), (.064, .004, .500), (.112, .004, .488), (.132, 0, .446), (.110, -.006, .410), (.070, -.012, .418)], [.0105, .0100, .0098, .0090, .0078, 0], n=4, tint='#6a706a', rust=.65, res=1.5, tampa=False))
        P.append(tubo('rabo', [(-.012, .002, .470), (-.040, .012, .470), (-.074, .040, .446), (-.094, .086, .404), (-.098, .128, .352), (-.088, .158, .296)], [.007, .014, .026, .034, .027, 0], n=5, paint='raposa', glow=.20, res=1.4, angle=80, tampa=False))
    if s >= 3:
        # três dentes de osso para arremesso, retos, amarrados no pescoço; o do meio tem argola para arrancar
        def solto(nm, x, z1, lado, w): d = V(lado, -.05, 1.); d /= np.linalg.norm(d); o = V(x, -.020, .455); L = z1 - .455; q = lambda t: tuple(o + d * L * t + V(0, .030 * math.sin(t * math.pi), 0)); return tubo(nm, [q(0), q(.30), q(.62), q(1)], [(w * .62, .008), (w, .0085), (w * .8, .007), 0], n=5, paint='bone', col='#cdbf98' if s == 3 else '#8d8398', res=1.7, tampa=False, glow=.16)
        P.append(solto('solto0', 0, .855, 0, .0145)); P += repete([solto('solto1', .020, .700, .16, .0125), solto('solto2', -.020, .700, -.16, .0125)]); P.append(tubo('cinta', [(0, -.004, .462), (0, -.004, .478), (0, -.004, .500)], [(.034, .034), (.039, .038), (.035, .034)], n=7, paint='javali', col='#5a2620', res=1.5, faixas=2))
    if s == 3: P.append(tubo('argola', [(.019 * math.sin(a), -.018, .552 + .019 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], .0040, n=3, closed=True, front=(0, -1, 0), tint='#8a8f88', rust=.4, res=1.6))
    if s == 4:
        # penas de corvo: dois maços que caem para os lados, não uma gola redonda
        g = np.random.default_rng(5); L = [(-95, .235, .55), (-70, .205, .72), (-118, .20, .62), (-48, .155, .60), (100, .215, .58), (74, .165, .74), (126, .170, .50)]
        P += repete([cone(f'pena{i}', (.022 * math.sin(rad(a)), .010 - .022 * math.cos(rad(a)), .480 + g.uniform(-.012, .012)), (math.sin(rad(a)) * ab, .34 - math.cos(rad(a)) * ab * .5, -.80), h, (.0225, .0022), n=4, meio=1.05, bend=(0, .03, -.02), front=(math.sin(rad(a)) * .5, -1, 0), paint='pena', res=1.3, lv=.8, angle=30) for i, (a, h, ab) in enumerate(L)])
    return P
if __name__ == '__main__': faz('g_ferrao', ferrao)
