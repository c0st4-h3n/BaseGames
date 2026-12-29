"""Prova numérica de anima.py: pé que não escorrega, pé plantado, mão na arma, curva sem salto. Rode: ferramentas/bl.sh teste_anima"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anima import *
bones = humanoid(); E = Esq(bones); ruim = 0
def ve(nome, v, lim):
    global ruim; ok = v <= lim; ruim += not ok; print('##', 'ok  ' if ok else 'RUIM', nome, round(float(v), 4), 'limite', lim)
def pe(E, f, t, o): p, r = f(t); return E.ponto(p, r, o, E.b[o][1])
def escorrega(E, clipe, pes, contato, fr=(0, -1, 0)):
    """no começo do apoio mede o tornozelo; no fim, a ponta do pé, que é onde ele gira"""
    dur, _, f, m = clipe; contato = f.contato; pior = 0; dt = dur / 240
    for o, fa in pes:
        for i in range(240):
            t = i * dt; g = ((t / dur + fa) % 1) / contato; g2 = (((t + dt) / dur + fa) % 1) / contato
            for ini, fim, rep in ((.2, .54, E.b[o][1]), (.56, .97, E.b[o][2])):
                if ini < g < fim and ini < g2 < fim: A, B = [E.ponto(*f(u), o, rep) for u in (t, t + dt)]; d = (B - A) / dt; pior = max(pior, np.linalg.norm(d[:2] + V(*fr)[:2] * m['v']))
    return pior
corpo = lambda f: ({'hips': (4, 0, 7 * S(f)), 'chest': (5, 0, -9 * S(f))}, (.02 * S(f), 0, .02 * abs(S(f, .25)) - .03))
ve('andar: pé no chão escorrega (m/s)', escorrega(E, anda(E, 1.0, 1.4, corpo), (('foot.R', 0), ('foot.L', .5)), .58), .06)
ve('correr: pé no chão escorrega (m/s)', escorrega(E, anda(E, .62, 3.6, corpo, contato=.36, altura=.2), (('foot.R', 0), ('foot.L', .5)), .36), .12)
lado = anda(E, .9, 1.1, corpo, desvio=90); ve('de lado: pé no chão escorrega (m/s)', escorrega(E, lado, (('foot.R', 0), ('foot.L', .5)), .58, (1, 0, 0)), .06)
prep, golpe = {'hips': (6, 0, 24), 'chest': (-8, 0, 30), 'arm.R': (-120, 0, 30), 'fore.R': (-60, 0, 0)}, {'hips': (14, 0, -20), 'chest': (22, 0, -34), 'arm.R': (-60, 0, -20), 'fore.R': (-15, 0, 0)}
f = chaves([(0, {}), (.42, prep, (0, .08, -.04)), (.55, prep, (0, .10, -.05)), (.66, golpe, (0, -.25, -.12), 'acel'), (.8, golpe, (0, -.27, -.13), 'freia'), (1.15, {})])
g = planta(E, f, {'foot.L': [(0, (0, 0), 0), (.45, (0, 0), 0), (.62, (0, -.35), 0), (.95, (0, -.35), 0), (1.15, (0, 0), 0)]}); ve('plantado: pé direito sai do lugar (m)', max(np.linalg.norm(pe(E, g, t, 'foot.R') - E.b['foot.R'][1]) for t in np.linspace(0, 1.15, 60)), .03)
ve('plantado: passo do pé esquerdo (erro, m)', np.linalg.norm(pe(E, g, .8, 'foot.L') - E.b['foot.L'][1] - V(0, -.35, 0)), .03)
m0 = E.b['hand.R'][1]; cabo = (m0 + V(0, .5, -.3), m0 + V(0, -.5, .3)); h = segura(E, f, 'hand.R', 'L', ponto=m0 + V(0, -.25, .15), cabo=cabo)
def longe(t): x = E.ponto(*h(t), 'hand.L', E.b['hand.L'][1]); a, b = E.ponto(*f(t), 'hand.R', cabo[0]), E.ponto(*f(t), 'hand.R', cabo[1]); u = (b - a) / np.linalg.norm(b - a); k = np.clip((x - a) @ u, 0, np.linalg.norm(b - a)); L = np.linalg.norm(E.b['fore.L'][1] - E.b['arm.L'][1]) + np.linalg.norm(E.b['hand.L'][1] - E.b['fore.L'][1]); o = E.ponto(*h(t), 'arm.L', E.b['arm.L'][1]); perto = min(np.linalg.norm(a + (b - a) * j / 60 - o) for j in range(61)); return max(0, np.linalg.norm(x - a - u * k) - max(0, perto - L * .97))
ve('duas mãos: distância até o cabo, além do alcance do braço (m)', max(longe(t) for t in np.linspace(0, 1.15, 40)), .06)
q = [('root', None, (0, 0, 0), (0, 0, .3)), ('hips', 'root', (0, .4, .7), (0, 0, .75)), ('chest', 'hips', (0, 0, .75), (0, -.4, .75))]
for n, x, y, pai in (('F.R', -.14, -.35, 'chest'), ('F.L', .14, -.35, 'chest'), ('T.R', -.14, .4, 'hips'), ('T.L', .14, .4, 'hips')): b = .06 if n[0] == 'T' else -.04; q += [('c' + n, pai, (x, y, .66), (x, y + b, .36)), ('k' + n, 'c' + n, (x, y + b, .36), (x, y, .08)), ('p' + n, 'k' + n, (x, y, .08), (x, y - .1, .02))]
Q = Esq(q); trote = anda(Q, .5, 2.2, lambda f: ({'chest': (3 * S(2 * f), 0, 4 * S(f))}, (0, 0, .02 * S(2 * f))), pernas=(('cF.R', 'kF.R', 'pF.R', 0., (0, 1, 0)), ('cT.L', 'kT.L', 'pT.L', .05), ('cF.L', 'kF.L', 'pF.L', .5, (0, 1, 0)), ('cT.R', 'kT.R', 'pT.R', .55)), contato=.45, altura=.09, ponta=18)
ve('quadrúpede: pata no chão escorrega (m/s)', escorrega(Q, trote, (('pF.R', 0), ('pT.L', .05), ('pF.L', .5), ('pT.R', .55)), .45), .15)
def salto(f, dur): xs = [np.concatenate([rot3(m).ravel() for m in [f(t)[0].get(b, (0, 0, 0)) for b in ('chest', 'arm.R', 'thigh.L', 'shin.L', 'thigh.R')]]) for t in np.linspace(0, dur, 230)]; return max(np.abs(b - a).max() for a, b in zip(xs, xs[1:]))
for o in ('chest', 'arm.R', 'thigh.L', 'shin.L', 'thigh.R'): ve('golpe: maior salto em 5 ms, ' + o, max(np.abs(rot3(g(t + .005)[0].get(o, (0, 0, 0))) - rot3(g(t)[0].get(o, (0, 0, 0)))).max() for t in np.linspace(0, 1.14, 230)), .24)
c = anda(E, 1.0, 1.4, corpo); a, b = c[2](0), c[2](.99999); ve('laço do andar fecha', max(np.abs(rot3(a[0][k]) - rot3(b[0][k])).max() for k in a[0]), .02)
w = arrasta(lambda t: ({'head': (10 * S(t / 3), 0, 0)}, (0, 0, 0)), {'head': .12}, dur=3.); ve('arrasta: laço fecha', abs(w(0)[0]['head'][0] - w(2.99999)[0]['head'][0]), .05)
print('##', 'TUDO CERTO' if not ruim else f'{ruim} PROBLEMA(S)')
