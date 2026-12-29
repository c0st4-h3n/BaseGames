"""O que os vizinhos levam e mostram: balao de emocao, malinha de quem chega, martelo e o toquinho de sentar (vizinhos.glb).

O balao olha para a camera de cima (43 graus) e a origem dele e a ponta de baixo: basta por acima da cabeca.
Uso: python vizinhos.py [--saida PASTA] [Nome Nome*]      (com nomes, gera so essas pecas: use outra pasta)
"""
import numpy as np
from massa import *
from plantas import UMIDA, cor, pedaco, haste, conta, principal
from itens import CORES as CORES_ITENS, frente, torno, caixa, placa, disco, onda_solta
from fazenda import soltar

CORES = dict(CORES_ITENS, balao='#FFFBF0', coracao_b='#E8374F', nota_b='#7C55C8', gota_b='#4FA8E0', exclama_b='#F0892B', zzz_b='#5E7BC6', fala_b='#8A6A55', brilho_b='#FFC93C',
             couro_mala='#C9743A', couro_mala2='#E39A5C', fita_mala='#7A4326', fivela='#F2C14B', remendo='#E86A8A', remendo2='#5DB7A8', cabo='#D9A66C', cabeca_m='#8FA3B5', cabeca_m2='#B9C8D4', casca_toco='#9A6A45', topo_toco='#EBCB96')
SOBE = 41           # tomba o balao para o ceu: fica de frente para a camera de jogo


def balao(ps, nome):
    """Bolha de massa branca com a ponta torta; a figura vem por cima, gorda."""
    M = frente((0, 0, 0), SOBE); a = np.arange(16) * 2 * math.pi / 16
    c = [(.265 * math.cos(x) * (1 + .03 * math.sin(3 * x)), .375 + .225 * math.sin(x) * (1 + .03 * math.cos(2 * x + 1))) for x in a]
    b = [placa(c, M, 'balao', .035, .060, .035, 180, 'bolha')]
    b.append(haste([M @ V((.02, .19, .0)), M @ V((-.02, .09, .0)), M @ V((-.075, .0, .0))], .062, .012, n=6, c='balao', nome='ponta', ponta=True))
    soltar(b + ps(M @ Matrix.Translation((0, .375, .075))), nome)


def balao_coracao():
    q = [(0, -.125), (.075, -.058), (.128, .015), (.112, .080), (.058, .098), (.014, .072), (0, .046)]; c = q + [(-x, y) for x, y in reversed(q[1:-1])]
    balao(lambda M: [placa(c, M, 'coracao_b', .022, .052, .030, 180, 'coracao', alfa=UMIDA), conta((0, 0, 0), .018, 'balao', n=6, aneis=2, M=M @ Matrix.Translation((-.062, .052, .056)), nome='luz')], 'balao')


def balao_nota():
    def f(M):
        ps = [conta((0, 0, 0), .044, 'nota_b', n=9, aneis=4, esc=(1.2, .9, .75), M=M @ Matrix.Translation((x, y, .012)) @ Matrix.Rotation(R(20), 4, 'Z'), nome='cabeca', i=i) for i, (x, y) in enumerate(((-.070, -.075), (.070, -.055)))]
        ps += [caixa((.026, .165, .036), M @ Matrix.Translation((x + .036, y + .082, .012)), 'nota_b', .009, nome='haste', i=i) for i, (x, y) in enumerate(((-.070, -.075), (.070, -.055)))]
        return ps + [placa([(-.046, .055), (.119, .076), (.119, .120), (-.046, .099)], M, 'nota_b', .020, .036, .010, 180, 'barra')]
    balao(f, 'balao')


def balao_gota():
    c = [(0, .135), (.040, .060), (.082, -.012), (.084, -.070), (.050, -.112), (0, -.124), (-.050, -.112), (-.084, -.070), (-.082, -.012), (-.040, .060)]
    balao(lambda M: [placa(c, M, 'gota_b', .022, .055, .030, 180, 'gota', alfa=UMIDA), conta((0, 0, 0), .020, 'balao', n=6, aneis=2, M=M @ Matrix.Translation((-.034, -.040, .056)), nome='luz')], 'balao')


def balao_exclama():
    c = [(-.040, .135), (.040, .135), (.046, .110), (.026, -.030), (-.026, -.030), (-.046, .110)]
    balao(lambda M: [placa(c, M, 'exclama_b', .024, .046, .012, 180, 'traco'), conta((0, 0, 0), .040, 'exclama_b', n=9, aneis=4, M=M @ Matrix.Translation((0, -.092, .014)), nome='ponto')], 'balao')


def balao_zzz():
    def z(M, k, i):
        w = .052 * k; h = .056 * k; e = .017 * k; f = [(-w, h), (w, h), (w, h - e * 1.7), (-w * .30, -h + e * 1.9), (w, -h + e * 1.9), (w, -h), (-w, -h), (-w, -h + e * 1.7), (w * .30, h - e * 1.9), (-w, h - e * 1.9)]
        return placa(f[::-1], M, 'zzz_b', .018, .024, .003, 60, 'z', i)
    balao(lambda M: [z(M @ Matrix.Translation(p + (.012,)) @ Matrix.Rotation(R(g), 4, 'Z'), k, i) for i, (p, k, g) in enumerate((((-.105, -.055), .85, 8), ((.000, -.005), 1.10, -4), ((.120, .060), 1.35, 6)))], 'balao')


def balao_fala():
    balao(lambda M: [conta((0, 0, 0), .036, 'fala_b', n=9, aneis=4, M=M @ Matrix.Translation((x, y, .010)), nome='ponto', i=i) for i, (x, y) in enumerate(((-.110, -.012), (0, .012), (.110, -.006)))], 'balao')


def balao_brilho():
    def f(M):
        ps = []
        for i, (x, y, r) in enumerate(((-.030, -.010, .105), (.125, .075, .052), (.095, -.085, .038))):
            c = [((r if k % 2 == 0 else r * .36) * math.sin(k * math.pi / 4), (r if k % 2 == 0 else r * .36) * math.cos(k * math.pi / 4)) for k in range(8)][::-1]; ps.append(placa(c, M @ Matrix.Translation((x, y, .004)), 'brilho_b', .018, .040, .012, 180, 'brilho', i))
        return ps
    balao(f, 'balao')


def malinha():
    """Mala gorda de couro com duas cintas, remendo e alca. Fica em pe, de lado para quem chega."""
    ps = [caixa((.44, .17, .30), Matrix.Translation((0, 0, .155)), 'couro_mala', .035, nome='corpo'), caixa((.452, .060, .312), Matrix.Translation((0, 0, .155)), 'couro_mala2', .020, nome='emenda', i=1)]
    ps += [caixa((.045, .186, .316), Matrix.Translation((s * .125, 0, .155)), 'fita_mala', .010, nome='cinta', i=s) for s in (-1, 1)]; ps += [caixa((.056, .020, .044), Matrix.Translation((s * .125, -.094, .215)), 'fivela', .008, .62, 'fivela', s) for s in (-1, 1)]
    ps.append(haste([(-.075, 0, .300), (-.066, 0, .360), (0, 0, .378), (.066, 0, .360), (.075, 0, .300)], .018, .018, n=5, c='fita_mala', nome='alca'))
    M = frente((0, -.086, .125), 0, 14); ps.append(caixa((.105, .095, .012), M, 'remendo', .008, nome='remendo')); ps.append(disco(frente((.185, -.087, .085), 0), .030, 'remendo2', 7, .3, 'selo')); soltar(ps, 'mala')


def martelo():
    """Origem na mao; a cabeca para cima e para a frente. Cabo grosso, cabeca de ferro."""
    ps = [haste([(0, 0, -.075), (0, 0, .10), (0, .003, .285)], .024, .020, n=6, c='cabo', nome='cabo', ponta=True)]
    M = Matrix.Translation((0, -.012, .275)); ps.append(caixa((.078, .100, .078), M, 'cabeca_m', .012, .62, 'olho')); ps += torno([(0, -.045), (.050, -.045), (.056, -.030), (.056, .010), (.040, .030)], 9, 'cabeca_m2', M=M @ Matrix.Translation((0, -.075, 0)) @ Matrix.Rotation(R(90), 4, 'X') @ Matrix.Rotation(R(180), 4, 'Y') @ Matrix.Translation((0, 0, -.02)), alfa=.62, suave=50, nome='boca')
    ps.append(caixa((.062, .100, .028), M @ Matrix.Translation((0, .088, -.004)) @ Matrix.Rotation(R(-16), 4, 'X'), 'cabeca_m2', .008, .62, 'unha', 1, (1.15, .6))); soltar(ps, 'martelo')


def toquinho():
    """O banquinho que cada um traz para a mesa: toco baixo com os aneis no topo."""
    ps = torno([(0, -.01), (.205, -.01), (.190, .06), (.180, .17), (.192, .225), (.176, .250)], 12, 'casca_toco', onda={1: (.010, 0), 2: (.007, .004), 3: (.006, 0)}, luz=[.6, .72, .9, 1, 1.1, .9], suave=70, nome='casca'); T = Matrix.Translation((0, 0, .248))
    ps.append(disco(T, .180, 'topo_toco', 12, .07, 'topo')); ps.append(disco(T @ Matrix.Translation((.008, .004, .009)), .100, 'cabo', 9, .06, 'anel')); ps.append(disco(T @ Matrix.Translation((.010, .006, .014)), .052, 'topo_toco', 7, .06, 'miolo')); soltar(ps, 'toco')


PECAS = {n: (f, 420, a, 'solta') for n, f, a in (('Balao_coracao', balao_coracao, .05), ('Balao_nota', balao_nota, .05), ('Balao_gota', balao_gota, .05), ('Balao_exclama', balao_exclama, .05),
         ('Balao_zzz', balao_zzz, .05), ('Balao_fala', balao_fala, .05), ('Balao_brilho', balao_brilho, .05), ('Malinha', malinha, .12), ('Martelo', martelo, .10), ('Toquinho', toquinho, .14))}

if __name__ == '__main__': principal(PECAS, CORES, 'vizinhos')
