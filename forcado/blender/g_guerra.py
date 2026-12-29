"""Forcado de Guerra (ramo do Guerreiro), quatro estágios: um por nó comprado.
1 Dentes de Ferro: três dentes largos de ferreiro. 2 Aparo: aro de barril e dois ganchos que prendem a arma do outro.
3 Couro Grosso: couro e cerdas de javali no pescoço, cravos por fora. 4 Colheita: dentes serrilhados, os de fora virados em foice, peso de balança na base."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g_comum import *
FE = dict(tint='#8d9790'); ESC = dict(tint='#656c69')
def dente(nome, pts, w, e, n=6, paint='fio', **kw): return tubo(nome, pts, [(a, b) if a else 0 for a, b in zip(w, e)], n=n, paint=paint, angle=48, res=1.7, tampa=False, **{**FE, **kw})
def serra(pts, w, e, dentes, ent=.62):
    """serrilha: entre a raiz e a ponta, alterna largo e estreito (dente voltado para a base, como de serrote)"""
    P = [V(*p) for p in pts]; L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P, P[1:])]); L /= L[-1]; f = lambda t, a: np.array([np.interp(t, L, [q[i] for q in a]) for i in range(len(a[0]))]) if np.ndim(a[0]) else float(np.interp(t, L, a))
    op, ow, oe = [], [], []; ts = np.linspace(.20, .86, dentes + 1)
    for t in [0, .10]: op.append(f(t, P)); ow.append(f(t, w)); oe.append(f(t, e))
    for a, b in zip(ts, ts[1:]): op += [f(a, P), f(a + (b - a) * .80, P)]; ow += [f(a, w) * 1.12, f(a + (b - a) * .80, w) * ent]; oe += [f(a, e), f(a + (b - a) * .8, e) * .9]
    op += [f(ts[-1], P), P[-1]]; ow += [f(ts[-1], w) * 1.05, 0]; oe += [f(ts[-1], e), 0]; return [tuple(p) for p in op], ow, oe
def guerra(s):
    larg = [1, 1.08, 1.12, 1.][s - 1]; P = [cabo(-.62, .56, [.0205, .021, .0215, .0225][s - 1], col=['#74502f', '#6b4a2e', '#5c3f2a', '#4a3324'][s - 1], torto=.005, fase=0., res=.85, lv=.85)]
    # luva: cone de ferro com cravos
    if s < 3: P.append(tubo('luva', [(0, 0, .468), (0, 0, .478), (0, 0, .56), (0, 0, .625), (0, 0, .655)], [.026, .031, .029, .034, (.026, .018)], n=8, rust=.55, riv=((.25, .5, .75, 0), (.32,), .007), res=1.5, tampa=False, **ESC))
    else: P.append(tubo('luva', [(0, 0, .59), (0, 0, .635), (0, 0, .665)], [.036, .037, (.026, .018)], n=7, rust=.5, res=1.4, **ESC))
    if s < 3: P.append(tubo('punho', [(0, 0, -.095), (0, 0, -.08), (0, 0, .07), (0, 0, .085)], [.0215, .0250, .0245, .0215], n=7, paint='leather', col='#3c281e', folds=7, tampa=False, res=1.3))
    else: P.append(tubo('punho', [(0, 0, -.115), (0, 0, -.10), (0, 0, .10), (0, 0, .115)], [.0225, .0268, .0262, .0225], n=7, paint='javali', col='#5a3a26', faixas=7, tampa=False, res=1.3))
    # travessa e dentes
    if s < 4:
        k = larg; w, e = .0225 + .0025 * s, .0115 + .001 * s; nd = 6 if s < 3 else 4; T = dict(n=nd)
        P.append(dente('meio', [(0, 0, .61), (0, .008, .67), (0, .018, .78), (0, 0, .93), (0, -.050, 1.06)], [.018, w, w * 1.02, w * 1.10, 0], [.018, e, e, e * .75, 0], rust=.42, seed=2, **T))
        lado = [[(0, 0, .628), (.055 * k, .004, .628), (.094 * k, .010, .665), (.106 * k, .018, .75), (.102 * k, .002, .90), (.088 * k, -.045, 1.035)], [.016, .021, w, w, w * 1.08, 0], [.016, .014, e, e, e * .8, 0]]
        if s == 1:   # serviço de vila: um dente quebrou e foi refeito mais curto e torto
            P += [dente('ladoE', *lado, rust=.40, seed=5, **T), dente('ladoD', [(0, 0, .628), (-.050, .004, .622), (-.098, .010, .650), (-.116, .018, .735), (-.124, .006, .85), (-.112, -.020, .965)], [.016, .020, .023, .027, .022, 0], [.016, .013, .012, .012, .010, 0], rust=.75, seed=9, **T)]
            P.append(tubo('remendo', [(-.111, .015, .702), (-.119, .015, .772)], [(.0305, .018), (.0295, .017)], n=6, tint='#5b5f5c', rust=.5, riv=((.5,), (.25, .75), .006), res=1.6))
        else: P += repete([dente('ladoE', *lado, rust=.48, seed=5, **T), dente('ladoD', espelha(lado[0], -1), *lado[1:], rust=.48, seed=5, **T)])
    else:
        P.append(dente('meio', *serra([(0, 0, .61), (0, .008, .67), (0, .018, .77), (0, .002, .92), (0, -.028, 1.01), (0, -.055, 1.06)], [.020, .032, .040, .038, .026, 0], [.018, .014, .013, .011, .008, 0], 3, .66), n=4, rust=.34, seed=2, corte=.9))
        f = serra([(0, 0, .63), (.07, .004, .618), (.128, .012, .65), (.166, .018, .73), (.172, .008, .84), (.200, -.018, .93), (.262, -.055, .985)], [.018, .028, .036, .042, .042, .030, 0], [.016, .014, .013, .012, .011, .008, 0], 4, .66); P += repete([dente('ladoE', *f, n=4, rust=.38, seed=5, corte=.9), dente('ladoD', espelha(f[0], -1), *f[1:], n=4, rust=.38, seed=5, corte=.9)])
    if s >= 2:
        # aro de barril abraçando os três dentes
        def aro(z, rx, ry, nm): return tubo(nm, [(rx * math.sin(a), -ry * math.cos(a) + .016, z + .006 * math.sin(a * 2)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], (.017, .0045), n=4, side=(0, 0, 1), closed=True, rust=.7, tint='#77706a', res=1.5, angle=40)
        P.append(aro(.735 if s < 4 else .70, [0, .142, .148, .172][s - 1], .027, 'aro'))
        # ganchos do aparo
        g = [[(.012, 0, .575), (.075, 0, .548), (.140, 0, .545), (.186, 0, .585), (.196, -.012, .655), (.178, -.035, .715)], [.014, .017, .016, .0145, .011, 0]] if s == 2 else [[(.012, 0, .575), (.08, 0, .540), (.155, 0, .530), (.212, 0, .568), (.226, -.012, .645), (.200, -.040, .725)], [.015, .021, .0205, .019, .015, 0]] if s == 3 else [[(.012, 0, .570), (.08, 0, .528), (.150, 0, .500), (.215, 0, .512), (.262, -.012, .575), (.266, -.045, .655)], [.016, .023, .0235, .022, .017, 0]]
        r = [(a, a * .8) if a else 0 for a in g[1]]; P += repete([tubo('ganchoE', g[0], r, n=5 if s == 2 else 4, rust=.5, res=1.4, tampa=False, **ESC), tubo('ganchoD', espelha(g[0], -1), r, n=5 if s == 2 else 4, rust=.5, res=1.4, tampa=False, **ESC)])
        # cravos: cabeças de prego no aro
        if s < 4: P += repete([cone(f'cravo{i}', (x, -.008 if x == 0 else -.003, .735), (0, -1, .1), .020, .011, n=5, tint='#a9aaa0', rust=.3, res=1.5) for i, x in enumerate((0, .105, -.105))])
    if s >= 3:
        # manta de couro no pescoço, com cerdas caindo para a mão
        P.append(tubo('manta', [(0, 0, .466), (0, 0, .485), (0, 0, .545), (0, 0, .605)], [.026, .044, .052, .034], n=7, paint='javali', faixas=3, col='#5e3d24', res=1.4, tampa=False)); P += gola('cerda', .565, .050, 15 if s == 3 else 20, .115 if s == 3 else .135, .0135, 'cerda', abre=.85, var=.4, semente=4, res=1.5, fino=.5)
        # cravos compridos por fora dos dentes
        if s == 3: c = [(.128, .790, 1., .14), (.126, .865, 1., .22)]
        else: c = [(.085, .595, .35, -1.)]
        P += repete([cone(f'cravao{i}{q}', (x * q, .010, z), (dx * q, 0, dz), .066 if s == 3 else .05, .0135, n=4, tint='#a0a69c', rust=.35, res=1.6) for i, (x, z, dx, dz) in enumerate(c) for q in (1, -1)])
    if s == 1: P.append(tubo('ponteira', [(0, 0, -.628), (0, 0, -.575), (0, 0, -.57)], [.0255, .0245, .021], n=7, rust=.7, **ESC))
    if s == 2: P.append(tubo('ponteira', [(0, 0, -.655), (0, 0, -.60), (0, 0, -.56)], [.030, .034, .024], n=7, rust=.7, **ESC))
    if s == 3: P.append(tubo('peso', [(0, 0, -.70), (0, 0, -.665), (0, 0, -.61), (0, 0, -.55)], [0, .036, .044, .026], n=6, rust=.65, **ESC))
    if s == 4:
        P.append(tubo('peso', [(0, 0, -.735), (0, 0, -.64), (0, 0, -.60), (0, 0, -.575), (0, 0, -.545)], [.066, .058, .034, .036, .024], n=6, rust=.55, res=1.1, **ESC))
        P += repete([cone(f'espora{i}', (.05 * math.sin(a), -.05 * math.cos(a), -.688), (math.sin(a), -math.cos(a), 0), .045, .016, n=4, tint='#a0a69c', rust=.35) for i, a in enumerate(np.linspace(0, 2 * math.pi, 4)[:-1] + math.pi / 6)])
    return P
if __name__ == '__main__': faz('g_guerra', guerra)
