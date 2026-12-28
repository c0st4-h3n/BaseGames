"""Casa, maquinas, plantas e mato (cenario.glb) e a posicao de cada coisa na cena (cenario.json)."""
import json, os, sys
import numpy as np
from massa import *
import glb


def paredes():
    """Corpo da casa numa peca so (parede + oitao), no lugar das duas pecas encostadas do original."""
    W, D, A, alt, zt = 3.5, 2.5, 1.95, 1.35, 2.15; bm = bmesh.new()
    perfil = [(-D / 2, .2), (D / 2, .2), (D / 2, zt), (0, zt + alt - .06), (-D / 2, zt)]
    a, b = [[bm.verts.new((x, y, z)) for y, z in perfil] for x in (-W / 2, W / 2)]; bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(5): j = (i + 1) % 5; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); massa._bisel(bm, bm.edges[:], .07); massa._quebrar(bm, Q.aresta); return Prim(*fixo(*massa._bm(bm)), 'cal', 'paredes', 0, 60)


def casa():
    P.casa()
    for n in [n for n in REG if n.startswith('paredes')]: REG[n] = [paredes().deformar(entortar) if Q.torto else paredes()]


def broto():
    c = G_('verde_claro', 'broto'); c.membro((0, 0, -.03), (.01, 0, .16), .032, .026)
    for s in (-1, 1): c.bola(.095, (s * .085, 0, .2), (1.15, .75, .38), (0, s * -28, 0))
    c.fim()


def milho_medio():
    t = G_('milho_folha', 'talo'); t.membro((0, 0, 0), (0, 0, .62), .045, .03); t.fim(); f = G_('milho_folha')
    for i in range(5): f.folha((0, 0, .08 + i * .125), i * 137, .46 - i * .035, .095, .42, .5)
    f.fim()


def repolho_medio():
    m = G_('verde_claro', 'miolo'); m.bola(.10, (0, 0, .11), (1, 1, .95)); m.fim(); f = G_('repolho')
    for k, (n, c, l, s, z) in enumerate(((4, .27, .13, .17, .03), (3, .20, .11, .25, .04))):
        for i in range(n): f.folha((0, 0, z), i * 360 / n + k * 40, c, l, s, .05, n=4, dobra=.45)
    f.fim()


def abobora_media():
    a = G_('abobora_nova', 'abobora'); k = .52; a.torno([(r * k, z * k) for r, z in [(0, .05), (.2, .015), (.33, .1), (.37, .22), (.32, .34), (.18, .42), (0, .39)]], pos=(.02, -.04, 0), gomos=8, amp=.13); a.fim(bevel=0)
    t = G_('madeira', 'cabinho'); t.membro((.02, -.04, .18), (.045, -.05, .29), .03, .022); t.fim(); f = G_('verde_folha')
    for az, c in ((200, .42), (325, .38), (80, .44)): f.folha((.05 * math.cos(R(az)), .05 * math.sin(R(az)), .04), az, c, .14, .30, .26, n=4, dobra=.35)
    f.fim()


def abobora_amassada():
    """Atacada: cacos gordos de casca, polpa no meio e a folha caida."""
    a, b = G_('laranja', 'pedacos'), G_('ipe', 'polpa')
    for x, y, r, g in ((-.20, .03, .165, 20), (.15, -.12, .14, 70), (.21, .13, .10, 10), (-.03, .21, .085, 40), (-.07, -.21, .07, 0)): a.bola(r, (x, y, r * .30), (1.2, .95, .52), (0, 0, g), quad=.8, irr=.09)
    b.bola(.13, (.02, .02, .035), (1.25, 1.0, .40), quad=.85, irr=.09); a.fim(); b.fim(); f = G_('verde_folha'); f.folha((-.05, -.05, .07), 205, .46, .14, .12, .16, n=4, dobra=.3); f.fim()


def caminho(): c = G_('caminho'); c.mancha(C.CAMINHO, -.02, .05); c.fim(bevel=.02)


def pedras_caminho():
    p = G_('areia', 'pedras_caminho')
    for i, (x, y) in enumerate(((-3.6, 1.2), (-2.75, .85), (-1.9, .35), (-1.1, -.1), (-1.35, -3.0), (-1.1, -3.9), (-1.6, -4.8), (-1.2, -5.7))): p.cone(.27, .24, .06, (x, y, .02), (0, 0, i * 40), segs=14)
    p.fim(bevel=.02)


def G_(*a, **k): return GLeve(*a, **k)
import massa

# nome: (funcao, limite, ajustes de densidade, alcance da oclusao)
arv = lambda alvo: dict(fundido=alvo, torto=.012)
PECAS = {
    'Casa': (casa, 9000, dict(aresta=.55, torto=.022, variar=.05, bisel=1, maxd=18), 1.0),
    'Torre': (P.torre, 6000, dict(aresta=.5, torto=.014, variar=.05, bisel=2, maxd=18), .7),
    'Moinho': (P.maquina, 4500, dict(aresta=.32, torto=.014, bisel=2, maxd=20), .7),
    'Esteira': (P.esteira, 6000, dict(aresta=.5, torto=.008, variar=.04, bisel=1, maxd=16), .5),
    'Canteiro': (P.canteiro, 1500, dict(aresta=.42, torto=.03, variar=.06, bisel=1, maxd=16), .4),
    'Ipe': (lambda: P.arvore('ipe', None, True), 2500, arv(1500), 1.0), 'Mangueira': (lambda: P.arvore('copa2', 'manga'), 2500, arv(1250), 1.0), 'Arvore': (lambda: P.arvore('copa'), 2500, arv(1500), 1.0),
    'Arbusto': (P.arbusto, 600, dict(fundido=560), .6), 'Pedra': (P.pedra, 400, dict(maxd=18), .4), 'Cerca': (P.cerca, 500, dict(aresta=.45, torto=.02, variar=.04), .4), 'Poste': (P.poste, 200, dict(aresta=.4, torto=.02, bisel=2), .4),
    'Tufo': (P.tufo, 120, dict(minimo=5), .2), 'Flor_branca': (lambda: P.flor('branco'), 250, dict(minimo=5), .12), 'Flor_rosa': (lambda: P.flor('flor'), 250, dict(minimo=5), .12), 'Flor_amarela': (lambda: P.flor('amarelo'), 250, dict(minimo=5), .12),
    'Lampiao': (T.lampiao, 700, dict(), .4), 'Lago': (P.lago, 1200, dict(aresta=.7, maxd=22), .3), 'Caminho': (caminho, 600, dict(), .3), 'Pedras_caminho': (pedras_caminho, 600, dict(), .3),
    'Broto': (broto, 150, dict(minimo=5), .2), 'Milho_medio': (milho_medio, 900, dict(maxd=18), .4), 'Milho': (P.milho, 900, dict(maxd=18), .4), 'Repolho_medio': (repolho_medio, 800, dict(maxd=18), .3), 'Repolho': (P.repolho, 800, dict(maxd=20), .3),
    'Abobora_media': (abobora_media, 800, dict(maxd=16), .3), 'Abobora': (P.abobora, 800, dict(maxd=18), .4), 'Abobora_amassada': (abobora_amassada, 500, dict(), .3),
}


def pecas():
    comecar(); g = glb.Glb(); tab = {}; t0 = __import__('time').time()
    for n, (fn, lim, aj, alc) in PECAS.items():
        aj = dict(aj); md = aj.pop('maxd', 26); rn = random.Random(sum(map(ord, n)))
        def faz():
            limpar(); ps = modelar(fn)[0]
            for p in ps:
                if p.nomecor == 'branco' and n.startswith('Flor'): p.alfa[:] = FOSCA
                if p.nomecor == 'olho' and n not in (): p.alfa[:] = POLIDA
            return aparar_chao(cortar_escondidos([uv_cubo(p, rn) for p in ps]))
        ps, d = caber(faz, lim, [x for x in (26, 24, 22, 20, 18, 16, 14, 12, 11, 10, 9, 8, 7, 6, 5) if x <= md], **aj)
        g.no(n, mesh=g.malha(n, fechar(ps, alc))); tab[n] = contar(ps); print(f'{n}: {tab[n]}/{lim} (densidade {d}, {__import__("time").time() - t0:.0f}s)', flush=True)
    g.salvar(os.path.join(SAIDA, 'cenario.glb')); return tab


def cena():
    """Roda cena.montar() so anotando onde cada peca vai; troca o eixo para o da Godot."""
    NOMES = {'Ipe amarelo': 'Ipe', 'Torre de defesa': 'Torre', 'Maquina': 'Moinho', 'Flor branco': 'Flor_branca', 'Flor flor': 'Flor_rosa', 'Flor amarelo': 'Flor_amarela', 'Chao': 'Caminho'}; out = []; ext = {}
    def por(n, x, y, z=0, giro=0, esc=1):
        if n in ('PERSONAGEM', 'VACA'): ext[n] = (x, y, giro); return
        i = dict(peca=NOMES.get(n, n), x=round(x, 4), y=round(z, 4), z=round(-y, 4), giro=round(R(giro), 4), escala=round(esc, 4)); out.append(i)
        if n == 'Chao': out.append(dict(i, peca='Pedras_caminho'))
    velho = C.asset, C.por; C.asset, C.por = (lambda nome, fn, *a, **k: nome), por; C.montar(); C.asset, C.por = velho
    for x, y, g in ((-5.9, 1.0, 0), (-.35, 1.05, 180), (5.75, 1.3, 180)): por('Lampiao', x, y, 0, g)
    falta = {i['peca'] for i in out} - set(PECAS); assert not falta, falta
    px, py, _ = ext['PERSONAGEM']; vx, vy, vg = ext['VACA']      # a vaca exportada olha para -Y; a original olhava para +X
    d = dict(instancias=out, personagem=[px, -py], vaca=[vx, -vy, round(R(vg + 90), 4)])
    with open(os.path.join(SAIDA, 'cenario.json'), 'w') as f: f.write('{"instancias": [\n' + ',\n'.join(json.dumps(i) for i in out) + '\n],\n"personagem": %s,\n"vaca": %s}\n' % (json.dumps(d['personagem']), json.dumps(d['vaca'])))
    print('cenario.json:', len(out), 'instancias')


def principal(): tab = pecas(); cena(); return tab


if __name__ == '__main__': cena() if '--so-json' in sys.argv else principal()
