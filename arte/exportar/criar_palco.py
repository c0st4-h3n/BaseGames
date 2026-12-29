"""A bancada onde se faz o personagem (criar_palco.glb): a mesa giratoria, o pe dela, o tampo da oficina e o que ficou por cima.

Mesmo jeito e mesmos ajudantes de enfeites.py. Frente = -Y do Blender. A roda gira na origem. O tampo tem o topo em z = .16 (o que fica abaixo do chao o exportador corta): o jogo desce ele.
Uso: python criar_palco.py [--saida PASTA] [Nome Nome*]
"""
from enfeites import *
from enfeites import P_, V, R

ALTO = .30                      # da bancada ate onde o boneco pisa (o jogo usa o mesmo numero: criar_palco.gd)
BOLAS = ('laranja', 'azul', 'amarelo', 'mata2', 'petala', 'lilas')


def roda(m):
    """O prato que gira: madeira, massa creme amassada em volta e uma bolinha de cor por hora, para se ver girar."""
    m('madeira', .02).torno([(0, .135), (.90, .135), (.95, .165), (.94, .215), (0, .215)], segs=26)
    n = 26; anel(((.90, .205), (.865, .262), (.80, .288)), 'leite', n, tons=(1, .95)); anel(((.80, .288), (.42, ALTO), (.05, ALTO)), 'leite', n, tons=(1, .97))
    leque([(.055 * math.cos(w), .055 * math.sin(w), ALTO) for w in np.arange(n)[::2] * 2 * math.pi / n], (0, 0, ALTO), 'leite', 'meio')
    # sulco em espiral, de quem passou o dedo com a roda andando
    q = [((.30 + .33 * i / 40) * math.cos(i * .33), (.30 + .33 * i / 40) * math.sin(i * .33), ALTO - .006 + .002 * (i % 2)) for i in range(41)]; palito(q, .013, .010, 'grao', 4)
    for i in range(12): x, y, _ = polar(.868, 30 * i + 8); bolota((x, y, .275), .056 if i % 3 else .070, BOLAS[i % 6], (1, 1, .82), None, 9, 5)
    for a in (100, 112, 125): x, y, _ = polar(.70, a); leque([(x + .040 * math.cos(w), y + .030 * math.sin(w), .2925) for w in np.arange(7) * 2 * math.pi / 7], (x, y, .288), 'grao', 'dedo')


def pe(m):
    """O eixo e o pe de ferro pintado, com o parafuso torto."""
    m('noite', .02).torno([(0, 0), (.62, 0), (.60, .05), (.26, .085), (.20, .15), (0, .15)], segs=20); m.fim()
    for a in (35, 155, 275): x, y, _ = polar(.48, a); bolota((x, y, .062), .042, 'ouro', (1, 1, .6), None, 8, 4)


def tampo(m):
    """Seis tabuas largas, uma mais clara, e a beirada da frente."""
    rn = random.Random(5); y = -2.1
    for i in range(6):
        w = (.92, .78, .98, .84, .90, .80)[i]; c = ('madeira', 'madeira2', 'madeira')[i % 3]; m(c, .03, f'tabua{i}').caixa((9.6, w - .022, .16), (0, y + w / 2, .08), (0, 0, rn.uniform(-.12, .12))); y += w
    m.fim()
    for x, y, a in ((-3.6, -.9, 12), (2.9, -1.3, -20), (3.4, .7, 40), (-1.9, 1.7, 0)): leque([(x + .075 * math.cos(w), y + .048 * math.sin(w), .164) for w in np.arange(9) * 2 * math.pi / 9], (x, y, .166), 'casca', 'no')


def tralha(m):
    """O que quem faz massinha larga na mesa: rolo, esteca, pote de palitos, bolotas e um rabisco de minhoca."""
    # rolo de abrir massa, com um pedaco ja aberto embaixo
    monte((-2.05, .50, 0), .62, .40, .05, 'petala', 16, 3); A = onde((-2.05, .56, .165), 0, 90, 16); m('saco', .02).torno([(0, -.42), (.105, -.42), (.115, 0), (.105, .42), (0, .42)], M=A, segs=12); m.fim()
    for s in (-1, 1): palito([A @ V((0, 0, s * .40)), A @ V((0, 0, s * .62))], .042, .050, 'rubro', 7)
    # pote com esteca, pincel e palito
    pote(m, 'azul', 'leite', .22, .34, (2.05, .72, 0), 12, 'noite'); m.fim()
    for dx, dy, a, c, h in ((-.06, .02, -9, 'madeira', .74), (.05, .05, 8, 'saco', .82), (.02, -.05, 16, 'madeira2', .64)): b = V((2.05 + dx, .72 + dy, .26)); t = b + V((math.sin(R(a)) * h, .05, math.cos(R(a)) * h)); palito([b, t], .024, .028, c, 6); bolota(tuple(t), .058, {'madeira': 'laranja', 'saco': 'azul', 'madeira2': 'amarelo'}[c], (1, .7, 1.25), None, 8, 5)
    # bolotas de massa, amassadas de um lado
    for x, y, r, c in ((1.52, -.34, .21, 'laranja'), (1.90, -.12, .155, 'amarelo'), (1.70, -.66, .115, 'mata2'), (-1.50, -.52, .175, 'azul'), (-1.80, -.30, .12, 'lilas'), (-1.28, -.72, .095, 'petala')): bolota((x, y, r * .78), r, c, (1.08, 1, .80), None, 12, 7)
    for i, (x, y) in enumerate(((2.30, -.42), (2.42, -.52), (2.36, -.30), (-2.20, -.62), (-2.32, -.52))): grao((x, y, .028), .034, BOLAS[(i * 2) % 6])
    palito([(1.98, -.98, .035), (2.12, -.90, .035), (2.22, -1.00, .035), (2.36, -.92, .035), (2.48, -1.0, .035)], .034, .024, 'mata2', 6)      # minhoca
    palito([(-1.95, -.98, .03), (-1.62, -1.08, .03)], .026, .026, 'madeira2', 6); placa((.24, .10, .022), 'metal', onde((-1.50, -1.115, .012), 0, 0, -17), .3)      # esteca


PALCO = {'Criar_roda': P_(roda, 1700, .30, torto=0.), 'Criar_pe': P_(pe, 500, .3, torto=0.), 'Criar_tampo': P_(tampo, 700, .2, torto=.01), 'Criar_tralha': P_(tralha, 2200, .3)}


def livre(ps, meia, parado): return ps      # aqui nada tem que caber num quadrado


if __name__ == '__main__':
    import enfeites; enfeites.encaixar = livre
    principal(PALCO, 'criar_palco')
