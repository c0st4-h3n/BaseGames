"""Tira o chão das quatro zonas feitas no Blender (z_*.json) e guarda numa grade de 1 m, para o mundo aberto emendar o terreno gerado no terreno modelado.
uso: python ferramentas/chao_sitios.py   ->  web/assets/chao_sitios.json
Para cada zona: h altura (cm), g peso da trilha/calçada, a sombra assada, d distância até onde o jogador pisa (quartos de metro), casca: contorno a tantos metros da área de andar."""
import json, os, base64, numpy as np
from scipy import ndimage as ndi
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'assets')
CASCA = {'canil': 3., 'vila': 6., 'coutada': 12., 'pavilhao': 4.}; FOLGA = 34          # contorno (m) e quanto a grade passa dele
arr = lambda v, t: np.frombuffer(base64.b64decode(v), t).astype(float) if isinstance(v, str) else np.array(v, float)
b64 = lambda a, t: base64.b64encode(np.asarray(a).round().astype(t).tobytes()).decode()
def raster(P, I, V, x0, z0, n, m):
    """interpola os atributos V dos triângulos I na grade"""
    o = np.full((m, n, V.shape[1]), np.nan); T = P[I]
    for t, i in zip(T, I):
        (ax, az), (bx, bz), (cx, cz) = t; D = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
        if abs(D) < 1e-9: continue
        a0, a1 = max(0, int(np.ceil(t[:, 0].min() - x0))), min(n - 1, int(np.floor(t[:, 0].max() - x0))); b0, b1 = max(0, int(np.ceil(t[:, 1].min() - z0))), min(m - 1, int(np.floor(t[:, 1].max() - z0)))
        if a0 > a1 or b0 > b1: continue
        x, z = np.meshgrid(np.arange(a0, a1 + 1) + x0, np.arange(b0, b1 + 1) + z0); u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / D; v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / D; w = 1 - u - v; k = (u > -1e-6) & (v > -1e-6) & (w > -1e-6)
        if k.any(): q = o[b0:b1 + 1, a0:a1 + 1]; q[k] = u[k][:, None] * V[i[0]] + v[k][:, None] * V[i[1]] + w[k][:, None] * V[i[2]]
    return o
def contorno(M, x0, z0, passo):
    """contorno externo da máscara, em sentido horário visto de cima, simplificado"""
    j, i = np.argwhere(M)[0]; c = [(i, j)]; d = 0; V = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]; p = (i, j); d = 7
    for _ in range(20000):
        for k in range(8):
            e = (d + 6 + k) % 8; q = (p[0] + V[e][0], p[1] + V[e][1])
            if 0 <= q[0] < M.shape[1] and 0 <= q[1] < M.shape[0] and M[q[1], q[0]]: p, d = q, e; break
        if p == c[0] and len(c) > 8: break
        c.append(p)
    c = np.array(c, float); s = np.stack([ndi.gaussian_filter1d(c[:, k], 3, mode='wrap') for k in (0, 1)], 1)
    def simples(a, b):
        if b - a < 2: return []
        A, B = s[a], s[b % len(s)]; q = s[a + 1:b]; n = B - A; l = np.hypot(*n) or 1; e = np.abs((q[:, 0] - A[0]) * n[1] - (q[:, 1] - A[1]) * n[0]) / l; k = int(e.argmax())
        return [] if e[k] < passo else simples(a, a + 1 + k) + [a + 1 + k] + simples(a + 1 + k, b)
    h = len(s) // 2; l = [0] + simples(0, h) + [h] + simples(h, len(s)); return [[round(float(s[k][0] + x0), 1), round(float(s[k][1] + z0), 1)] for k in l]
S = {}
for z, casca in CASCA.items():
    m = json.load(open(f'{R}/z_{z}.json')); a = m['alt']; d = np.array(a['d'], float).reshape(a['m'], a['n']); y, x = np.where(d <= .4); f = FOLGA + int(casca); x0, x1, z0, z1 = int(a['x0'] + x.min()) - f, int(a['x0'] + x.max()) + f, int(a['z0'] + y.min()) - f, int(a['z0'] + y.max()) + f; n, k = x1 - x0 + 1, z1 - z0 + 1
    g = m['g']['chao_cou' if z == 'coutada' else 'chao']; P = arr(g['p'], np.int16).reshape(-1, 3) / 100; I = arr(g['i'], np.uint16).astype(int).reshape(-1, 3); V = np.c_[P[:, 1], arr(g['g'], np.int8) / 20, arr(g['c'], np.uint8) / 50]
    o = raster(P[:, [0, 2]], I, V, x0, z0, n, k); furo = np.isnan(o[..., 0]); ix = ndi.distance_transform_edt(furo, return_distances=False, return_indices=True); o = o[ix[0], ix[1]]
    M = np.zeros((k, n), bool); M[y + int(a['z0']) - z0, x + int(a['x0']) - x0] = True; D = ndi.distance_transform_edt(~M); poli = contorno(ndi.binary_fill_holes(D < casca), x0, z0, .8 if z != 'coutada' else 1.6)
    # confere: o chão modelado e a altura de andar batem dentro da área de andar?
    H = np.array(a['h'], float).reshape(a['m'], a['n'])[y, x]; e = np.abs(H - o[y + int(a['z0']) - z0, x + int(a['x0']) - x0, 0])
    S[z] = dict(x0=x0, z0=z0, n=n, m=k, h=b64(o[..., 0] * 100, np.int16), g=b64(np.clip(o[..., 1], 0, 1) * 255, np.uint8), a=b64(np.clip(o[..., 2], 0, 1) * 255, np.uint8), d=b64(np.clip(D * 4, 0, 255), np.uint8), casca=poli)
    print(z, n, 'x', k, 'furos', int(furo.sum()), 'contorno', len(poli), 'pontos; diferença andar/chão: mediana %.2f, 95%% %.2f, máx %.2f' % (np.median(e), np.percentile(e, 95), e.max()), 'relevo na casca %.1f a %.1f' % (o[..., 0][np.abs(D - casca) < 1].min(), o[..., 0][np.abs(D - casca) < 1].max()))
json.dump(S, open(f'{R}/chao_sitios.json', 'w'), separators=(',', ':')); print('chao_sitios.json', os.path.getsize(f'{R}/chao_sitios.json') // 1024, 'KB')
