"""O que so existe dentro da casa (movel_casa.glb): a estante com lugar para lembranca, e o que faz as vezes de cama e de guarda-roupa no comeco.

Mesmo jeito e mesmos ajudantes de moveis.py. Frente = -Y do Blender; origem no meio do quadrado, no chao.
Uso: python movel_casa.py [--saida PASTA] [Nome Nome*]
"""
from moveis import *
from moveis import P_, V, R


def estante_livre(m):
    """A mesma estante, com as tres prateleiras de cima vazias: nove lugares. Os livros foram para baixo."""
    y = .24; c = m('tinge', .022); f = y - .04
    for s in (-1, 1): c.caixa((.055, .38, 1.16), (s * .420, y, .58))
    m('tinge2', .01).caixa((.82, .035, 1.10), (0, y + .175, .58))
    c.caixa((.88, .40, .050), (0, y - .005, 1.135)); m.fim(); [placa((.80, .36, .050), 'tinge', onde((0, y - .005, z - .025)), .28) for z in (.085, .435, .785)]
    for i, (x, w, h, c_, t) in enumerate(((-.355, .055, .235, 'rubro', 0), (-.295, .050, .200, 'amarelo', 0), (-.240, .045, .250, 'azul', 0), (-.180, .055, .215, 'mata', 0), (-.095, .045, .230, 'roxo', -16))): livro(x, f, .110, w, h, .22, c_, t)
    [livro(.20 + .02 * (-1) ** i, f, .110 + .052 * i, .27 - .02 * i, .050, .20, c_, 0, True) for i, c_ in enumerate(('turquesa', 'laranja', 'petala'))]


def colchonete(m):
    """Cama de quem acabou de chegar: palha costurada em saco, manta de retalho e uma trouxa de travesseiro."""
    m('saco', .05).caixa((.86, .90, .13), (0, 0, .065)); m.fim()
    for x, y, a in ((-.44, -.30, 200), (.44, -.12, 10), (-.43, .22, 160), (.42, .34, 30), (.10, -.46, 265), (-.22, -.46, 280)): [palito([(x, y, .07), (x + .07 * math.cos(R(a + d)), y + .07 * math.sin(R(a + d)), .05 + .02 * k)], .010, .006, 'palha', 3) for k, d in enumerate((-24, 0, 22))]
    X = [-.46, -.44, -.22, 0, .22, .44, .46]; Y = [-.42, -.20, .0, .16]
    grade(X, Y, lambda x, y: .075 if abs(x) > .45 else .165 + .014 * math.cos(x * 4) + .010 * math.sin(y * 9 + x * 6), lambda i, j: ('azul', 'leite', 'amarelo', 'rubro', 'leite', 'mata2')[(i * 2 + j * 3) % 6], estufa=.022)
    travesseiro(onde((.02, .325, .125), 8, 0, -6), .25, .105, .095, 'rubro'); grao((.20, .42, .19), .045, 'leite'); [grao((.02 + .11 * k, .28 + .03 * (k % 2), .222), .016, 'leite') for k in (-1, 0, 1)]


def cabideiro(m):
    """Tabua com tres pinos na parede: uma bolsa, um pano e um pino livre, para a roupa do dia."""
    c = COSTAS; m('madeira2', .02).caixa((.74, .05, .13), (0, c - .025, 1.34)); m.fim()
    for x in (-.25, 0, .25): palito([(x, c - .04, 1.34), (x, c - .15, 1.37)], .024, .028, 'madeira', 6); grao((x, c - .155, 1.372), .034, 'ouro')
    # bolsa de feira
    palito([(-.33, c - .12, 1.02), (-.30, c - .14, 1.24), (-.25, c - .15, 1.385), (-.20, c - .14, 1.24), (-.17, c - .12, 1.02)], .014, .014, 'couro', 5, ponta=False)
    m('mata', .03).torno([(0, 0), (.115, 0), (.145, .13), (.125, .27), (0, .27)], pos=(-.25, c - .115, .76), esc=(1, .62, 1), segs=10); m.fim(); [grao((-.25 + dx, c - .205, .89 + dz), .022, 'amarelo') for dx, dz in ((-.05, .02), (.05, .02), (0, -.05), (0, .08))]
    # toalha xadrez caida
    grade([.13, .19, .25, .31, .37], [0, .10, .20, .30, .40], lambda x, y: (x + .012 * math.sin(y * 20), c - .10 - .035 * math.cos((x - .25) * 14) * (1 - y * .8), 1.36 - y), lambda i, j: 'leite' if (i + j) % 2 else 'rubro', estufa=.012)


PECAS = {'Estante_livre': P_(estante_livre), 'Colchonete': P_(colchonete), 'Cabideiro': P_(cabideiro)}
if __name__ == '__main__': principal(PECAS, 'movel_casa')
