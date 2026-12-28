"""Simulador da economia da V0: em que dia cada coisa fica ao alcance, e da para reagir a um ataque?

Uso: python3 economia_v0.py
E uma conta de planejamento, nao o jogo. O jogador tem um tempo util por dia, gasto em colher, regar,
plantar e abastecer. Automacao devolve tempo: a esteira tira o abastecer, o irrigador tira o regar.
"""
from itertools import product

SEMENTE = dict(repolho=2, milho=4, abobora=8)
DIAS = dict(repolho=1, milho=2, abobora=3)
VENDA = dict(repolho=8, milho=16, abobora=36, fuba=26, broa=70, doce=64)
PRECO = dict(moinho=60, forno=60, esteira=30, irrigador=60, virote=40, besta=50, cerca=15, canteiros=20, enfeite=20)
PESQUISA = dict(forno=dict(fuba=2), esteira=dict(fuba=2), irrigador=dict(doce=1), virote=dict(raspas=5))
INICIO, CONSERTO = 102, 2                            # 90 moedas + 6 sementes de repolho; consertar maquina custa raspas
CANTEIROS, LOTE, MAXIMO = 12, 6, 36
IRRIGA = 24                                          # canteiros cobertos pelo irrigador
ONDAS = (4, 10, 18)
NOITES = list(product((3,), (5, 6), (8, 9)))
SEG = dict(colher=1.5, plantar=1.5, regar=1.5, abastecer=4)   # segundos por item, contando a caminhada
META = dict(moinho=2, forno=5, esteira=7, irrigador=8, virote=9)
ORDEM = dict(economico=['moinho', 'forno', 'esteira', 'irrigador', 'canteiros', 'virote'],
             equilibrado=['moinho', 'forno', 'esteira', 'virote', 'irrigador', 'canteiros'],
             defensor=['cerca', 'moinho', 'virote', 'forno', 'esteira', 'irrigador', 'canteiros'])


def jogar(perfil, foco, perda, noites=(3, 6, 9), sem=()):
    """foco: parte dos 240 s do dia que vira trabalho. perda: parte da plantacao perdida por ataque."""
    d, canteiros = INICIO, CANTEIROS
    plantas = [['repolho', 1] for _ in range(6)]        # [tipo, dias que faltam]
    est = dict.fromkeys(('milho', 'abobora', 'fuba', 'broa', 'doce', 'raspas'), 0)
    tem = dict.fromkeys(PRECO, 0); tem['besta'] = 1; sabe, dia_de, reagiu, feitos = set(), {}, [], dict(broa=0, doce=0)
    livre = []
    for dia in range(1, 11):
        t = 240 * foco
        for p in [p for p in plantas if p[1] <= 0]:
            if t < SEG['colher']: break
            t -= SEG['colher']; plantas.remove(p)
            if p[0] == 'repolho': d += VENDA['repolho']
            else: est[p[0]] += 1
        abast = 0 if tem['esteira'] else SEG['abastecer']
        reserva_t = len(plantas) * SEG['regar'] * .5     # nao deixa a plantacao sem agua para cuidar da maquina

        def usar(origem, destino, por, maximo):
            nonlocal t
            n = min(est[origem] // por, maximo, int(max(0, t - reserva_t) / (abast * por)) if abast else 999)
            est[origem] -= n * por; est[destino] += n; t -= n * por * abast; return n
        if tem['moinho']: usar('milho', 'fuba', 1, 20)
        if tem['forno']:
            n = usar('abobora', 'doce', 1, 12); m = usar('fuba', 'broa', 2, 12 - n); feitos['doce'] += n; feitos['broa'] += m
        if dia - 1 in noites[1:] and tem['moinho']: est['raspas'] = max(0, est['raspas'] - CONSERTO)
        for nome, custo in PESQUISA.items():
            if nome not in sabe and (nome != 'esteira' or 'forno' in sabe) and all(est[i] >= q for i, q in custo.items()):
                for i, q in custo.items(): est[i] -= q
                sabe.add(nome)
        guardar = dict(milho=0 if tem['moinho'] and dia > 4 else 6, abobora=0 if dia > 6 and tem['forno'] else 2,
                       fuba=0 if 'esteira' in sabe else 4, broa=0, doce=0 if 'irrigador' in sabe else 1)
        for i, q in guardar.items():
            v = max(0, est[i] - q); d += v * VENDA[i]; est[i] -= v

        def comprar(nome, maximo=1, sobra=24):
            nonlocal d
            if nome in sem or (nome in PESQUISA and nome not in sabe) or tem[nome] >= maximo or d - PRECO[nome] < sobra: return False
            d -= PRECO[nome]; tem[nome] += 1; dia_de.setdefault(nome if maximo == 1 else f'{nome} {tem[nome]}', dia); return True
        if dia - 1 in noites:                            # manha seguinte ao ataque: reforca
            reagiu.append(max((n for n in ('besta', 'virote', 'cerca') if (n not in PESQUISA or n in sabe) and d - PRECO[n] >= 12), key=PRECO.get, default='nada'))
            if perfil != 'economico': comprar('besta', 3, 12) or comprar('cerca', 3, 12)
        for nome in ORDEM[perfil]: comprar(nome, 4 if nome == 'canteiros' else 1)
        canteiros = min(MAXIMO, CANTEIROS + LOTE * tem['canteiros'])
        if perfil != 'economico': comprar('enfeite', 6, 90)
        mistura, i = (['repolho', 'milho'] if dia == 1 else ['milho', 'abobora', 'milho', 'repolho']), 0
        coberto = IRRIGA if tem['irrigador'] else 0
        while len(plantas) < canteiros and d >= SEMENTE['repolho']:
            falta_regar = max(0, len(plantas) + 1 - coberto) * SEG['regar']
            if t - SEG['plantar'] < falta_regar: break
            c = mistura[i % len(mistura)]; i += 1
            if d < SEMENTE[c]: c = 'repolho'
            d -= SEMENTE[c]; t -= SEG['plantar']; plantas.append([c, DIAS[c]])
        for n, p in enumerate(plantas):                  # so cresce o que recebeu agua
            if n < coberto: p[1] -= 1
            elif t >= SEG['regar']: t -= SEG['regar']; p[1] -= 1
        livre.append(t)
        if dia in noites:
            est['raspas'] += int(ONDAS[noites.index(dia)] * .7); plantas = plantas[int(len(plantas) * perda):]
    bens = d + sum(VENDA[k] * v for k, v in est.items() if k in VENDA) + sum(VENDA[p[0]] for p in plantas)
    return dia_de, d, reagiu, feitos, bens, sum(livre[5:]) / 5


NIVEIS = (('experiente', .65, .1), ('mediano', .45, .3), ('com dificuldade', .32, .5))

if __name__ == '__main__':
    for nome, foco, perda in NIVEIS:
        for perfil in ORDEM:
            casos = [jogar(perfil, foco, perda, n) for n in NOITES]
            dias = {k: [c[0].get(k) for c in casos] for k in (*META, 'besta 2')}
            txt = '  '.join(f"{k} {min(x for x in v if x)}-{max(x for x in v if x) if all(v) else 'nunca'}" if any(v) else f'{k} nunca' for k, v in dias.items())
            print(f'{nome:16}{perfil:12} {txt}  | sobra {min(c[1] for c in casos)}-{max(c[1] for c in casos)}'
                  f"  broas+doces {min(sum(c[3].values()) for c in casos)}+  | reforco possivel: {' / '.join('/'.join(sorted({c[2][i] for c in casos})) for i in range(2))}")
    ruim = [(p, n, k) for p in ORDEM for n in NOITES for k, m in META.items() if jogar(p, .45, .3, n)[0].get(k, 99) > m]
    print('\nMetas do jogador mediano, nas 4 combinacoes de noites:', 'ok' if not ruim else ruim)
    for sem in ((), ('esteira',), ('irrigador',), ('esteira', 'irrigador')):
        r = [jogar('equilibrado', .45, .3, n, sem) for n in NOITES]
        print(f"Mediano sem {' e '.join(sem) or 'cortar nada':22} broas+doces {sum(sum(x[3].values()) for x in r) / 4:5.1f}   patrimonio no fim {sum(x[4] for x in r) / 4:5.0f}   tempo livre por dia (6 a 10) {sum(x[5] for x in r) / 4:3.0f} s")
