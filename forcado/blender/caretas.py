"""Caretas dos bichos e dos encapuzados: morfos postos por campos em volta de um ponto (Part.m, somados em web/rosto.js).
campo(peças, nome, centro, raio, desloca): cada vértice anda `desloca` vezes um sino em volta do centro. desloca = (dx, dy, dz) ou função(v) -> vetor.
gira(peças, M): leva as caretas junto quando a cabeça pronta é escalada ou girada."""
from kit import *
def campo(P, nome, c, r, d, se=None):
    c = np.array(c, float); r = np.broadcast_to(np.array(r, float), (3,))
    for p in P if isinstance(P, (list, tuple)) else [P]:
        w = np.exp(-(((p.v - c) / r) ** 2).sum(1)); w[w < .02] = 0
        if se is not None: w = w * np.array([float(se(v)) for v in p.v])
        D = np.array([d(v) for v in p.v], float) if callable(d) else np.tile(np.array(d, float), (len(p.v), 1)); p.m = getattr(p, 'm', {}); p.m[nome] = p.m.get(nome, 0) + w[:, None] * D
def gira(P, M):
    for p in P:
        if getattr(p, 'm', None): p.m = {k: d @ np.array(M).T for k, d in p.m.items()}
def adensa(R, a=0, b=None):
    """anéis de loft: põe um anel no meio de cada par entre a e b, sem mudar o perfil"""
    b = len(R) - 1 if b is None else b; o = []
    for i, r in enumerate(R):
        o.append(r)
        if a <= i < b and i + 1 < len(R):
            q = R[i + 1]; m = [tuple((V(*r[0]) + V(*q[0])) / 2), (r[1] + q[1]) / 2, (r[2] + q[2]) / 2]
            if len(r) > 3 and len(q) > 3: m.append(tuple((V(*r[3]) + V(*q[3])) / 2))
            o.append(tuple(m))
    return o
def acha(P, *n): return [p for p in P if p.name in n or any(x.endswith('*') and p.name.startswith(x[:-1]) for x in n)]
"""ossos de olho e pálpebra: (nome, pai, centro, frente)"""
def ossos_olho(s, at, d, pai='head', R=None): f = R or (lambda p: p); a = V(*at); b = a + V(*d) / np.linalg.norm(V(*d)) * .15; a, b = tuple(f(a)), tuple(f(b)); return [('olho' + s, pai, a, b), ('palp' + s, pai, a, b), ('palpi' + s, pai, a, b)]
