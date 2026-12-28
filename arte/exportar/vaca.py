"""Vaca parada em 8 malhas de troca: respira, mastiga, balanca o rabo e mexe a orelha (vaca.glb)."""
import os, sys
import numpy as np
from massa import *
import glb
from inimigos import mrot, mtr, mesc, em, achatar

PIV, CZ = (.62, 0, 1.0), 1.2
CORPO = [((-.22, .16, 1.30), .46), ((-.74, -.30, .98), .34), ((.40, .46, .98), .27), ((.22, -.48, .74), .27), ((.48, -.24, .26), .27), ((-.50, .26, .30), .20)]
CABECA = [((1.02, .30, 1.36), .30), ((.72, -.16, 1.50), .24)]


def campo(manchas):
    c = np.array([m[0] for m in manchas]); r = np.array([m[1] for m in manchas])
    def f(v):
        d = 1 - np.linalg.norm(v[:, None] - c, axis=2) / r; s = np.log(np.exp(d * 9).sum(1)) / 9
        return s + .16 * np.array([noise.noise(V(p) * 4.2 + V((3, 8, 1))) for p in v])
    return f


def manchar(p, f, cor, alto=.012, dentro=.010):
    """Mancha como pedaco de massa grudado: corta a malha na borda da mancha, levanta e fecha com beira redonda."""
    w = f(p.v); w[np.abs(w) < .012] = .012; vn = np.zeros_like(p.v); vn[p.t] = p.cn
    v, n = [list(x) for x in p.v], [list(x) for x in vn]; topo, corte = {}, {}; base, manch, beira = [], [], []
    def novo(x, m): v.append(list(x)); n.append(list(uni(np.array(m)))); return len(v) - 1
    def em_cima(i):
        if i not in topo: topo[i] = novo(p.v[i] + vn[i] * alto, vn[i])
        return topo[i]
    def cruza(a, b):          # devolve (ponto na pele, pe da beira, beira de cima)
        k = (min(a, b), max(a, b))
        if k not in corte:
            a, b = k; t = w[a] / (w[a] - w[b]); x = p.v[a] + (p.v[b] - p.v[a]) * t; m = uni(vn[a] + (vn[b] - vn[a]) * t)
            fora = p.v[b] - p.v[a] if w[a] > 0 else p.v[a] - p.v[b]; fora = uni(fora - m * (fora @ m))
            corte[k] = novo(x, m), novo(x - m * .002, uni(fora + m * .15)), novo(x - fora * dentro + m * alto * .92, uni(m + fora * .55))
        return corte[k]
    for t in p.t:
        s = w[t] > 0
        if s.all(): manch.append([em_cima(i) for i in t]); continue
        if not s.any(): base.append(list(t)); continue
        k = next(i for i in range(3) if s[i] != s[(i + 1) % 3] and s[i] != s[(i + 2) % 3]); a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; x, y = cruza(a, b), cruza(a, c)
        if s[k]: manch.append([em_cima(a), x[2], y[2]]); base += [[x[0], b, c], [x[0], c, y[0]]]; beira += [[x[2], x[1], y[1]], [x[2], y[1], y[2]]]
        else: base.append([a, x[0], y[0]]); manch += [[x[2], em_cima(b), em_cima(c)], [x[2], em_cima(c), y[2]]]; beira += [[y[2], y[1], x[1]], [y[2], x[1], x[2]]]
    v, n = np.array(v), np.array(n); esc = manch + beira; t = np.array(base + esc); c2 = np.array(B.rgb(B.E.cores[cor])[:3])
    q = Prim(v, t, np.concatenate([np.repeat(p.cor[:1], len(base), 0), np.repeat(c2[None], len(esc), 0)]), p.nome, p.i, 180, cn=n[t]); return q


def pedacos():
    limpar(); _, obs, _ = modelar(An.vaca); rn = random.Random(6); ps = []
    for o in obs:
        if o.type != 'MESH' or o.parent.name == 'vaca_olho_pisca': continue
        dono = {'vaca_raiz': 'corpo', 'vaca_cabeca': 'cabeca', 'vaca_focinho': 'focinho', 'vaca_rabo': 'rabo', 'vaca_olho_aberto': 'cabeca'}[o.parent.name]
        for p in REG[o.name]:
            if p.nome == 'vaca': p = manchar(p, campo(CORPO), 'vaca2')
            if p.nome == 'cabeca': p = manchar(p, campo(CABECA), 'vaca2')
            p.junta = dono if p.nome != 'orelhas' else 'orelha' + ('E' if p.v[:, 1].mean() > 0 else 'D')
            if p.nome == 'focinho': p.alfa[:] = POLIDA
            ps.append(uv_cubo(p, rn))
    # olho sobre mancha escura some de longe: um aro claro por baixo resolve
    def aro(): w = GLeve('vaca', 'aro'); w.bola(.092 * 1.18, (.98 + .125 * 1.18, .160 * 1.18, CZ + .08 * 1.18), (.8, .7, 1.15), irr=0); w.fim()
    a = modelar(aro)[0][0]; a.junta = 'cabeca'; ps.append(uv_cubo(a, rn))
    return [p.mover(mtr(-.008, -.016 * np.sign(p.v[:, 1].mean()), -.004)) if p.nome == 'brilho' else p for p in ps]      # brilho encostado no olho


def poses(ps):
    out = {}
    for i in range(8):
        a = 2 * math.pi * i / 8; C_ = achatar(1 + .016 * math.sin(a)) @ em((.0, 0, .2), mrot(0, .5 * math.sin(a), 0))
        cab = C_ @ em(PIV, mrot(1.2 * math.sin(a + 1), 5 + 3.0 * math.sin(a - .6), 6))            # cabeca baixa um pouco, como quem come
        k = i % 4; mast = em((1.1, 0, CZ - .1), mtr(0, (.03, .0, -.03, 0)[k], (0, -.012, 0, .006)[k]), mesc(1, 1, (1, 1.08, 1, .94)[k]))
        rabo = C_ @ em((-.76, 0, 1.08), mrot(26 * math.sin(a), 9 + 5 * math.cos(2 * a), 0)); J = dict(corpo=C_, cabeca=cab, focinho=cab @ mast, rabo=rabo)
        for s, l, tab in ((1, 'E', (0, 0, 0, 24, -16, 8, 0, 0)), (-1, 'D', (0, 6, 0, 0, 0, 0, 10, 0))): J['orelha' + l] = cab @ em((.9, s * .24, CZ + .15), mrot(-s * tab[i], 0, s * tab[i] * .4))
        out[f'parada_{i}'] = [p.mover(mrot(0, 0, -90) @ J[p.junta]) for p in ps]         # a original olha para +X; a exportada, para -Y
    return out


def principal(limite=5000):
    comecar(); Q.minimo = 6
    for d, corpo, cabeca in ((20, 1750, 950), (18, 1600, 850), (16, 1450, 800), (14, 1300, 700), (12, 1100, 600)):
        Q.dens = d; Q.fundido = dict(vaca=corpo, cabeca=cabeca); ps = pedacos(); q = {k: cortar_escondidos(x) for k, x in poses(ps).items()}; mx = max(map(contar, q.values())); print('vaca densidade', d, '->', mx, flush=True)
        if mx <= limite: break
    g = glb.Glb()
    for k, x in q.items(): g.no(k, mesh=g.malha(k, fechar(x, .55)))
    g.salvar(os.path.join(SAIDA, 'vaca.glb')); tab = {k: contar(x) for k, x in q.items()}; print(tab); return tab


if __name__ == '__main__': principal()
