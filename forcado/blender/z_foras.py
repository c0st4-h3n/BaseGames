"""As zonas antigas vistas de fora: só o que faltava para quem anda em volta delas. Um arquivo por zona, nas medidas da própria zona: web/assets/m_fora_canil.json, m_fora_pavilhao.json, m_fora_vila.json.
Uso: ferramentas/bl.sh z_foras          as três
     FORA="canil" ferramentas/bl.sh z_foras
As paredes e o terreno já existentes entram só como sombra (lidos de z_<zona>.json) e não são gravados de novo. Nada aqui aparece para quem está dentro.
O pavilhão leva a peça móvel portao_fora, que o motor ergue quando Montaria morre."""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z_lugares import *
CLAREIA.update(muro=.4, musgo=.4, telha=.5, z_palha=.5, z_tabua=.4, casca=.36, cou_casca=.36, madeira=.36, pedra=.38, z_reboco=.4, z_linho=.5)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def terreno(id):
    """altura final do mundo (já com as estradas cavadas) numa grade de 1 m, nas medidas da zona. Vem do próprio web/mapa.js"""
    js = "const M=require(process.argv[1]+'/web/mapa.js');M.usa(JSON.parse(require('fs').readFileSync(process.argv[1]+'/web/assets/chao_sitios.json')));const s=M.SITIOS[process.argv[2]],g=[];for(let j=-50;j<=50;j++)for(let i=-50;i<=50;i++)g.push(+(M.altura(i+s.x,s.z-j)-s.y).toFixed(3));console.log(JSON.stringify(g))"
    g = np.array(json.loads(subprocess.run(['node', '-e', js, RAIZ, id], capture_output=True, text=True, check=True).stdout)).reshape(101, 101)
    def h(x, y): x, y = np.clip(np.asarray(x, float) + 50, 0, 99.99), np.clip(np.asarray(y, float) + 50, 0, 99.99); i, j = x.astype(int), y.astype(int); a, b = x - i, y - j; return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    return h
def zona(id):
    """começa um arquivo: terreno em Hh e a zona inteira como oclusor, dentro da malha 'chao' (que salva joga fora)"""
    novo(sum(map(ord, id))); m = json.load(open(os.path.join(DESTINO, f'z_{id}.json'))); cena.hgt = terreno(id)
    for n, g in m['g'].items():
        if '|' in n or n in SEM or n.startswith('longe_') or n in ('capim', 'cartoes', 'folhas'): continue
        q = np.array(g['p'], float).reshape(-1, 3) / 100; f = np.array(g['i']).reshape(-1, 3); add('chao', [(a, -c, b) for a, b, c in q], [list(map(int, t)) for t in f], [[(0, 0)] * 3] * len(f), 30)
# ================================================================== peças de fora
def pano(m, a, b, z0, z1, sc=.36, nx=None, nz=3):
    """face única para a direita de quem anda de a até b. z0 e z1: altura ou função(t), t de 0 a 1"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); nx = nx or max(1, round(L / 2.2)); f0, f1 = [(z if callable(z) else (lambda t, z=z: z)) for z in (z0, z1)]; v, uv = [], []
    for i in range(nx + 1):
        t = i / nx; p = a + (b - a) * t
        for j in range(nz + 1): z = f0(t) + (f1(t) - f0(t)) * j / nz; v.append((*p, z)); uv.append((t * L * sc, z * sc))
    r = nz + 1; f = [[i * r + j, i * r + r + j, i * r + r + j + 1, i * r + j + 1] for i in range(nx) for j in range(nz)]; add(m, v, f, [[uv[k] for k in q] for q in f], 30)
def meia_agua(L, m, w, d, alto, baixo, bei=.4, esp=.2, sc=.4, cols=5, cede=.08):
    """telhado de uma água só: encosta em y = 0 na altura alto e desce para -Y local"""
    xs = np.linspace(-w / 2 - .25, w / 2 + .25, cols); inc = (alto - baixo) / d; ye = d + bei; s_ = lambda x, t: -cede * (1 - (2 * x / (w + .5)) ** 2) * (1 - t); f = lambda x, t, e=0.: (x, -ye * (1 - t), alto - ye * inc * (1 - t) + s_(x, t) + e)
    L.folha(m, [[f(x, .01, -esp) for x in xs], [f(x, 0) for x in xs], [f(x, .5) for x in xs], [f(x, 1.) for x in xs]], sc, ang=50); L.folha('z_tabua', [[f(x, .01, -esp) for x in xs][::-1], [f(x, 1., -esp) for x in xs][::-1]], .6)
    for k in (-1, 1): L.viga('z_tabua', f(k * (w / 2 + .25), 0, -.12), f(k * (w / 2 + .25), 1, -.12), .12, .26)
def lenha(L, x, y, w=2.2, n=4, r=.14, l=.62):
    """pilha de lenha encostada numa parede (parede em y, pilha para -Y local)"""
    for j in range(n):
        q = int(w / (2 * r)) - j
        for i in range(q): e = r * R.uniform(.8, 1.12); c = (x - q * r + r + i * 2 * r, y - l / 2 - .06 + R.uniform(-.06, .06), r + j * r * 1.75); L.part('casca', lathe('l', [(e, -l / 2), (e, l / 2)], n=5, R=eul(-90, 0, 0)), 1., c, 0, 50); disco(L, 'z_tabua', c[0], c[1] - l / 2, c[2], e * 1.02, 5, 1.6)
    [L.viga('z_tabua', (x + k * (w / 2 + .05), y - l / 2, -.1), (x + k * (w / 2 + .1), y - l / 2, n * r * 1.7 + .2), .09) for k in (-1, 1)]; L.seg((x - w / 2, y - l / 2), (x + w / 2, y - l / 2), l / 2 + .1)
def tapada(L, x, y, z, w=.72, h=.75, n=3):
    """janela apagada e pregada com tábuas, virada para -Y local"""
    janela_(L, x, y, z, w, h, acesa=False)
    for i in range(n): L.bx('z_tabua', (x + R.uniform(-.05, .05), y - .16, z + h * (i + .3) / n), (w + .5, .05, .17), 0, (0, R.uniform(-11, 11)), sc=.8)
def ameias_(a, b, h, th=.9, passo=1.45):
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; n = max(2, round(L / passo)); r = math.degrees(math.atan2(d[1], d[0]))
    for i in range(n): p = a + d * L * (i + .5) / n; bx('muro', (p[0], p[1], h - .02), (.78, th, .82 + R.uniform(-.12, .06)), r + R.uniform(-1.5, 1.5), sc=.45)
# ================================================================== canil: corpo do solar por trás da fachada e portão do lado da estrada
def canil():
    N = Loc(0, 15.3, 180, 0.)                       # parede do fundo do solar, virada para o norte
    muro([(3.3, 12.6), (3.3, 14.9), (-3.3, 14.9), (-3.3, 12.6)], 10.9, th=.8, fundo=1., cortes=(3.3, 5.4, 8.2), capa=None, costas=False)
    pano('muro', (3.7, 15.3), (-3.7, 15.3), 10.88, lambda t: 10.9 + 4.62 * (1 - abs(2 * t - 1)), nx=6); bx('pedra', (0, 15.36, 10.74), (7.8, .34, .26), sc=.5, fundo=True)
    for k in (-1, 1): bx('muro', (k * 3.35, 15.75, 1.), (1.15, 1.15, 5.6), sc=.4); bx('muro', (k * 3.35, 15.6, 6.55), (.95, .8, 2.6), sc=.4, taper=.7)
    bx('muro', (1.5, 15.75, 1.), (2.0, 1.1, 9.4), sc=.4); bx('muro', (1.5, 15.7, 10.35), (1.5, 1.0, 6.6), sc=.4, taper=.88); bx('pedra', (1.5, 15.7, 16.9), (1.7, 1.2, .24), sc=.5, fundo=True)          # chaminé
    win(-1.5, 15.3, 7.9, 180, .34, 1.5); arch((-1.5, 15.32, 7.85), 0, .8, 1.7, .3, bw=.18, N=3); bx('ferro', (-1.5, 15.42, 7.9), (.05, .05, 1.4)); [bx('ferro', (-1.5, 15.42, 7.9 + z), (.68, .05, .05)) for z in (.4, .85)]; tapada(N, 1.6, 0, 4.4, .9, 1.1)
    # alas baixas encostadas na muralha
    muro([(-3.9, 15.2), (-12.5, 15.2), (-12.5, 12.3)], 4.72, th=.8, fundo=1., cortes=(3.2,), capa=None, costas=False); pano('muro', (-12.9, 15.6), (-12.9, 12.2), 4.7, lambda t: 4.7 + 1.1 * t, nz=1); meia_agua(Loc(-8.35, 12.2, 180, 0.), 'telha', 9.1, 3.4, 5.9, 4.8)
    A = Loc(-8.35, 15.6, 180, 0.); [A.viga('z_tabua', (x, -.05, 3.), (x, -.05, 4.7), .2) for x in (-3.9, -1.3, 1.3, 3.9)]; A.viga('z_tabua', (-4.3, -.06, 4.55), (4.3, -.06, 4.55), .2); tapada(A, .1, -.02, 3.75, .8, .6, 2)
    muro([(10.4, 12.3), (10.4, 15.2), (3.9, 15.2)], 7.2, th=.8, fundo=1., cortes=(3.3, 5.), capa=None, costas=False); pano('muro', (10.8, 12.2), (10.8, 15.6), 7.18, lambda t: 8.6 - 1.38 * t, nz=1); meia_agua(Loc(7.3, 12.2, 180, 0.), 'telha', 7., 3.4, 8.75, 7.3)
    B = Loc(7.1, 15.6, 180, 0.); [B.bx('muro', (x, -.35, 1.), (.8, .8, 4.9), sc=.4, taper=.8) for x in (-1.6, 2.6)]; [janela_(B, x, -.02, 5.3, .6, .95, acesa=False) for x in (.5,)]; col(12.6, 14.6, 3.05)
    # portão da estrada: frente de pedra na boca do túnel
    X = -19.25; wall((X, .9), (X, 8.5), 5.1, .94, 0, m='muro', holes=[(3.8, 2.94, 3.3, 0)], seed=77, step=1.3, collide=False, base=-.5 + .5); arch((X, 4.7, 0), 90, 2.8, 3.5, 1.3, bw=.4, N=5); cantos((X, 4.7, 0), 90, 2.8, 3.5, 2.94, 3.3, .9, bw=.4); bx('pedra', (X, 4.7, 5.06), (1.25, 7.9, .2), sc=.5, fundo=True); ameias_((X, .9), (X, 8.5), 5.24)
    seg((X, .8), (X, 3.0), .6); seg((X, 6.4), (X, 8.6), .6); P = Loc(X - .47, 4.7, -90, 0.)
    for k in (-1, 1): P.bx('muro', (k * 3.3, -.35, -.6), (1.15, 1.0, 4.3), sc=.42); P.bx('pedra', (k * 3.3, -.3, 3.6), (1.0, .8, .9), sc=.5, taper=.45)
    o = [(-.62, .58), (.62, .58), (.62, 0), (.48, -.38), (.25, -.62), (0, -.78), (-.25, -.62), (-.48, -.38), (-.62, 0)]; P.part('pedra', plate('e', o, .26), .6, (0, -.08, 4.35), ang=30); P.pinta('raspado', 0, -.24, 4.28, 1.16, 1.3)
    for k in (-1, 1):                                # dois cães de pedra sem focinho, como os do Solar
        q = P.xy(k * 2.75, -2.3); z = Hh(*q); D = Loc(*q, -90 + k * 12, z); D.bx('pedra', (0, 0, -.7), (1.15, 1.5, 1.35), sc=.5); D.bx('pedra', (0, 0, .62), (1.3, 1.65, .16), sc=.5, fundo=True); cao(D, 0, .1, .78, .86, m='pedra'); D.col(0, 0, .95); corrente('ferro', D.p(0, -.3, 2.05), P.p(k * 3.3, -.86, 2.7), .35, 6, .03)
    [P.tubo('ferro', [(x, -.5, 3.1), (x, -.5, 2.72)], .02, n=3) for x in (-2.35, 2.35)]; [P.part('z_couro', lathe('c', [(.17, -.05), (.2, -.05), (.2, .05), (.17, .05)], n=9, R=eul(80, 0, 0)), 1., (x, -.5, 2.55)) for x in (-2.35, 2.35)]
    pedrinhas([(-21.4, 1.2), (-20.7, .7), (-21.2, 8.6), (-20.4, 9.1)], (.18, .4))
# ================================================================== pavilhão: telhados, oitões, madeiramento e a casa do portão
def pavilhao():
    FY = -4.6
    for k in (-1, 1):
        o = lambda *p: [(k * x, y) for x, y in (p if k > 0 else p[::-1])]
        # alas da fachada: fundo e lado sob os telhados que boiavam
        muro(o((12.05, -4.2), (12.05, -1.95), (5.0, -1.95)), 4.15, th=.6, fundo=-.8, cortes=(.8, 2.4), capa=None, costas=False); pano('muro', *o((12.35, -4.9), (12.35, -1.65)), 4.13, lambda t: 4.15 + 2.2 * (1 - abs((t if k > 0 else 1 - t) * 3.25 - 1.6) / 1.7), nx=6, nz=2)
        E = Loc(k * 8.6, -1.65, 180, 0.); [E.viga('z_tabua', (x, -.04, 1.6), (x, -.04, 4.2), .2) for x in (-3.4, 0, 3.4)]; E.viga('z_tabua', (-3.6, -.05, 1.7), (3.6, -.05, 1.7), .2)
        # parte alta do salão: tábuas e esteios
        x = 4.95; pano('z_tabua', *o((x, FY + .4), (x, 20.4)), 5.36, 9.3, .5, 11, 2); F = lambda y, z, e=.06: (k * (x + e), y, z); ys = np.linspace(-3.6, 19.8, 7)
        for y in ys: viga('z_tabua', F(y, 5.2), F(y, 9.35), .24, .3, pontas=False)
        for i, (a, b) in enumerate(zip(ys, ys[1:])): viga('z_tabua', F(a, 5.6 if i % 2 else 8.9, .04), F(b, 8.9 if i % 2 else 5.6, .04), .16, pontas=False) if i in (0, 2, 3, 5) else janela_(Loc(k * (x + .02), (a + b) / 2, 90 * k, 0.), 0, 0, 6.5, .9, 1.15)
        viga('z_tabua', F(FY + .4, 5.42), F(20.4, 5.42), .26, .3); viga('z_tabua', F(FY + .4, 9.0), F(20.4, 9.0), .2, .24)
        # faixa entre a sala do Barão e o telhado, na frente
        pano('muro', *((k * a, 20.4) for a in ((4.9, 9.6) if k > 0 else (9.6, 4.9))), 7.6, 8.12, .4, 2, 1)
    # despensa e nicho do altar
    meia_agua(Loc(-4.9, 8.5, -90, 0.), 'telha', 5.9, 5.3, 4.75, 3.12); pano('musgo', (-10.2, 5.6), (-4.9, 5.6), 2.88, lambda t: 2.95 + 1.6 * t, .4, 3, 1); pano('musgo', (-4.9, 11.4), (-10.2, 11.4), 2.88, lambda t: 4.55 - 1.6 * t, .4, 3, 1)
    meia_agua(Loc(4.9, 14.0, 90, 0.), 'telha', 5.5, 4.3, 6.0, 4.8); pano('muro', (4.9, 11.3), (9.2, 11.3), 4.58, lambda t: 5.8 - 1.18 * t, .4, 3, 1); pano('muro', (9.2, 16.7), (4.9, 16.7), 4.58, lambda t: 4.62 + 1.18 * t, .4, 3, 1); viga('pedra', (7.2, 14, 5.2), (7.2, 14, 6.5), .16); viga('pedra', (7.2, 13.7, 6.1), (7.2, 14.3, 6.1), .14)
    # sala do Barão: oitões e faixa dos fundos
    tp = lambda y: 7.85 + 7.5 * (1 - abs(y - 28.4) / 8.2); pano('muro', (9.6, 20.4), (9.6, 35.6), 7.6, lambda t: tp(20.4 + 15.2 * t), .4, 10, 4); pano('muro', (-10.2, 35.4), (-10.2, 21.4), 8.98, lambda t: max(9., tp(35.4 - 14 * t)), .4, 10, 3); pano('muro', (9.6, 35.6), (-10.2, 35.6), 7.6, 8.66, .4, 8, 1); seg((-10, 20.4), (-10, 36), .5)
    for x, k in ((9.6, 1), (-10.2, -1)):
        f = lambda y, z, e=.08: (x + k * e, y, z); [viga('z_tabua', f(28.4 + s * 7.3, 8.4), f(28.4, 15.05), .3, .34, pontas=False) for s in (-1, 1)]; viga('z_tabua', f(21.2, 9.0), f(35.6, 9.0), .3, .34); viga('z_tabua', f(28.4, 9.), f(28.4, 15.), .3, .3, pontas=False); viga('z_tabua', f(24.7, 11.9), f(32.1, 11.9), .24, .3); [viga('z_tabua', f(28.4 + s * 4.6, 9.1, .05), f(28.4 + s * 1.2, 11.8, .05), .2, pontas=False) for s in (-1, 1)]
        G_ = Loc(x, 28.4, 90 * k, 0.); cranio(G_, 0, -.55, 12.6, 3.0, tilt=-8, chifre=.7); [win(x + k * .02, 28.4 + s * 2.1, 9.35, 90 * k, .3, 1.5) for s in (-1, 1)] if k > 0 else None
    [bx('muro', (x, 36.0, -.6), (1.1, .95, 6.4), sc=.42, taper=.85) for x in (-6.4, 6.4)]
    casa_do_portao()
def casa_do_portao(y=-28.0, L=4.4, h=3.5):
    """em volta da grade: dois troncos, caixa de tábuas onde a grade some quando sobe, telhado, crânio e presas viradas para a estrada"""
    for k in (-1, 1):
        part('casca', loft('t', [((k * 2.72, y, -1.), .60, .60), ((k * 2.68, y, 1.8), .50, .50), ((k * 2.66, y, 7.7), .42, .42)], n=8), .7, (0, 0, 0)); col(k * 2.7, y, .72)
        tubo('z_osso', [(k * 2.9, y - .55, 2.7), (k * 4.0, y - 1.2, 2.9), (k * 4.75, y - 1.3, 4.3), (k * 4.3, y - 1.0, 5.9), (k * 3.75, y - .8, 6.7)], [.33, .31, .24, .13, 0.], 7, 1.); part('ferro', lathe('a', [(.40, -.12), (.44, -.12), (.44, .12), (.40, .12)], n=8, R=eul(0, 90, 0)), 1., (k * 3.05, y - .62, 2.72))
        for i in range(8): x = 3.35 + i * .6; p = (k * x, y + R.uniform(-.08, .08) + .05 * i); e = 2.5 + R.uniform(-.3, .3) - .04 * i; part('casca', loft('e', [((0, 0, -.7), .29, .27), ((0, 0, e - .45), .25, .23), ((R.uniform(-.05, .05), 0, e), 0, 0)], n=5), .7, (*p, Hh(*p)), R.uniform(0, 90), 50)
        seg((k * 3.1, y), (k * 7.9, y + .4), .45)
    for s in (-1, 1):                                # duas faces de tábuas com pontas desiguais, e o vão da grade no meio
        Y = y + s * .62; viga('casca', (-3.25, Y - s * .02, 3.86), (3.25, Y - s * .02, 3.82), .34, .44); viga('casca', (-3.25, Y + s * .1, 7.45), (3.25, Y + s * .1, 7.45), .26, .3)
        for i in range(12): x = -3.0 + 6.0 * (i + .5) / 12; b = R.uniform(-.16, .1); bx('z_tabua', (x, Y + s * R.uniform(.12, .17), 3.62 + b), (.485, .08, 4.1 - b), R.uniform(-1, 1), sc=.6, fundo=True)
    for k in (-1, 1): bx('z_tabua', (k * 3.08, y, 3.7), (.1, 1.5, 4.0), sc=.6, fundo=True); pano('z_tabua', *([(3.13, y - .8), (3.13, y + .8)] if k > 0 else [(-3.13, y + .8), (-3.13, y - .8)]), 7.66, lambda t: 7.7 + 1.35 * (1 - abs(2 * t - 1)), .5, 2, 1)
    telhado(Loc(0, y, 0, 0.), 'telha', 6.3, 1.7, 7.66, 1.5, bei=.5, cede=.1, cols=5, sc=.4); Z = Loc(0, y - .85, 0, 0.); cranio(Z, 0, -.4, 5.75, 5.2, tilt=-10); viga('ferro', (-1.9, y - .85, 5.05), (1.9, y - .85, 5.05), .08); [corrente('ferro', (k * 1.8, y - .86, 5.05), (k * 2.5, y - .86, 7.1), .12, 5, .035) for k in (-1, 1)]
    with peca('portao_fora', 0, y, 0, 0.):
        for i in range(8): X = -L / 2 + L * (i + .5) / 8; bx('z_tabua', (X, y + .13, .1), (L / 8 + .01, .1, h - .12 + R.uniform(-.06, .02)), 0, sc=.6, fundo=True); part('cou_casca', loft('b', [((X, y, .12), .13, .13), ((X, y, h - .02), .12, .12)], n=5), .8, (0, 0, 0)); part('ferro', loft('p', [((X, y, .32), .15, .15), ((X, y, -.1), 0, 0)], n=5), 1, (0, 0, 0))
        for k in (.7, 1.9, 3.): viga('madeira', (-L / 2, y - .16, k), (L / 2, y - .16, k), .16, .2); viga('ferro', (-L / 2, y - .27, k), (L / 2, y - .27, k), .05, .09)
        bx('ferro', (0, y - .3, 1.65), (.62, .12, .62), sc=1.); part('ferro', lathe('ar', [(.17, -.03), (.22, 0), (.17, .03)], n=10, R=eul(84, 0, 0)), 1., (0, y - .42, 1.85))
# ================================================================== vila: fundos das casas
def fundo(x, y, rot, w, d): L = Loc(x, y, rot, 0.); z = min(Hh(*L.xy(a, b)) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)) - .05; p = L.p(0, d / 2 + .11); return Loc(p[0], p[1], rot + 180, z)          # -Y local sai da parede dos fundos
def remendo(x, y, rot, w, d, h, hr, m, bei=.45, cede=.14):
    """segunda camada de cobertura na aba de trás: por ali o topo da parede furava o telhado. A altura certa é achada com um raio na zona"""
    L = Loc(x, y, rot, 0.); inc = hr / (d / 2); ye = d / 2 + bei; ze = h - bei * inc; s_ = lambda x: -cede * (1 - (2 * x / (w + 2 * bei)) ** 2) + .05 * math.sin(x * 2.3 + L.x)
    f = lambda x, t, e: (x, ye * (1 - t), ze + (h + hr - ze) * t + s_(x) * (.4 + .6 * t) + .10 * math.sin(t * math.pi) + e); xs = np.linspace(-w / 2 - bei * .96, w / 2 + bei * .96, 6); q = f(-w * .3, .62, 0); hit = raio('chao', (*L.xy(q[0], q[1]), 30.), (0, 0, -1)); L.z = float(hit[2]) - q[2]
    L.folha(m, [[f(x, t, e + R.uniform(-.015, .015)) for x in xs][::-1] for t, e in ((-.005, -.12), (-.02, .07), (.09, .21), (.24, .2), (.38, .0))], .5, ang=50)
def vila():
    for a in ((-16, 5.2, 74, 6.2, 4.6, 2.5, 2.7, 'z_palha'), (-10.6, 14.8, 38, 5.6, 4.4, 2.5, 2.5, 'telha'), (8.2, 16.6, -26, 6.7, 5.3, 4.675, 2.6, 'z_palha'), (17.6, 7.2, -64, 6., 4.6, 2.5, 2.6, 'z_palha'), (8.4, -18.6, 206, 5.6, 4.4, 2.4, 2.5, 'z_palha'), (-7.0, -18.0, 158, 6., 4.6, 2.5, 2.6, 'telha'), (-13.2, -13.2, 135, 6.4, 5., 2.6, 2.9, 'z_palha')): remendo(*a)
    remendo(16.6, -2.4, -90, 6.4, 4.6, 2.8, 2.3, 'telha', .55, .18)
    A = fundo(-16, 5.2, 74, 6.2, 4.6); lenha(A, -1.2, -.05, 2.3, 5); tapada(A, 1.5, -.02, 1.1)
    A = fundo(-10.6, 14.8, 38, 5.6, 4.4); tapada(A, .9, -.02, 1.1); A.pinta('riscos', -1.1, -.05, 1.35, 1.2, 1.2); barril(*A.xy(-2.2, -.6), z=A.z + .1)
    A = fundo(8.2, 16.6, -26, 6., 4.6); [A.viga('z_tabua', (x, -.42, 2.52), (x, 0, 1.75), .12) for x in (-2.4, 0, 2.4)]          # sobrado: alguém desceu por lençóis e não voltou
    janela_(A, -.6, -.40, 3.3, .8, .95, acesa=False); A.bx('z_tabua', (-1.3, -.62, 3.28), (.72, .06, 1.0), -62, sc=.8); A.tubo('z_linho', [(-.6, -.5, 3.4), (-.58, -.78, 3.2), (-.66, -.74, 2.3), (-.52, -.72, 1.4), (-.62, -.78, .55)], [.10, .15, .09, .14, .08], n=5); [A.part('z_linho', lathe('no', [(0, -.14), (.18, 0), (0, .14)], n=6), 1., p) for p in ((-.63, -.75, 2.55), (-.56, -.73, 1.5))]; tapada(A, 1.6, -.02, 1.05)
    A = fundo(17.6, 7.2, -64, 6., 4.6); tapada(A, -1.2, -.02, 1.1, .9, .8, 4); lenha(A, 1.4, -.05, 1.9, 4)
    A = fundo(8.4, -18.6, 206, 5.6, 4.4); janela_(A, .8, -.02, 1.05, .75, .72, acesa=False); balde(*A.xy(-1.4, -.6), 1.1, A.z + .1); barril(*A.xy(-2.1, -.55), z=A.z + .1); saco(*A.xy(1.9, -.5), 1., A.z + .15)
    A = fundo(-7.0, -18.0, 158, 6., 4.6); tapada(A, 1.2, -.02, 1.1); [A.viga('z_tabua', (-1.9 + i * .28, -.75, -.1), (-1.6 + i * .25, -.06, 2.2), .1) for i in range(3)]
    A = fundo(-13.2, -13.2, 135, 6.4, 5.); tapada(A, -1.3, -.02, 1.1, .85, .85, 4); A.pinta('riscos', 1.2, -.05, 1.3, 1.5, 1.5); A.pinta('marca', .1, -.05, 1.5, .8, .8)
    # capela: rosácea emparedada e sacristia baixa atrás do altar
    C = Loc(0, 31.45, 180, 0.); anel(C, 'pedra', 0, 0, 6.6, 1.15, .32, .26, 14); disco(C, 'musgo', 0, -.03, 6.6, 1.2, 14, .5); C.bx('pedra', (0, -.05, 4.7), (9.6, .3, .24), sc=.5, fundo=True)
    muro([(2.3, 31.5), (2.3, 33.2), (-2.3, 33.2), (-2.3, 31.5)], 2.7, th=.5, fundo=-.6, cortes=(.7,), capa=None, costas=False, colide=False); seg((-2.3, 32.4), (2.3, 32.4), 1.2); [pano('muro', *p, 2.68, z, nz=1, nx=1) for p, z in ((((2.55, 31.45), (2.55, 33.45)), lambda t: 4.0 - 1.27 * t), (((-2.55, 33.45), (-2.55, 31.45)), lambda t: 2.73 + 1.27 * t))]; meia_agua(C, 'telha', 5.1, 2.0, 4.1, 2.83)
    S = Loc(0, 33.45, 180, 0.); win(-1.2, 33.45, 1.55, 180, .2, .75); S.bx('pedra', (-.9, -.1, .2), (.16, .2, 2.0))
    [S.bx('muro', (k * 2.4, -.1, -.4), (.6, .6, 2.6), sc=.42, taper=.8) for k in (-1, 1)]
    # forja: carvão, ferro velho e uma roda
    F = Loc(19.05, -2.4, 90, Hh(19.6, -2.4)); [F.viga('ferro', (-1.9 + i * .17, -.7 + R.uniform(-.1, .1), -.1), (-1.7 + i * .13, -.04, 1.9 + R.uniform(-.3, .3)), .06) for i in range(5)]; roda(F, 1.0, -.25, .55, .55, 0, -14); barril(*F.xy(2.3, -.5), z=F.z)
    F.part('z_escuro', loft('carvao', [((0, 0, -.1), .85, .6), ((0, 0, .25), .6, .42), ((.05, 0, .5), 0, 0)], n=8, shape=lambda u, v: 1 + .16 * math.sin(u * 19) + .1 * math.sin(u * 41)), .9, (-.35, -.62, 0), ang=20); F.seg((-2., -.4), (2.4, -.4), .45)
if __name__ == '__main__':
    for n_ in os.environ.get('FORA', '').split() or ('canil', 'pavilhao', 'vila'):
        try: zona(n_); globals()[n_](); salva('fora_' + n_, None, teto=6000)
        except Exception: import traceback; print('## FALHOU', n_); traceback.print_exc()
