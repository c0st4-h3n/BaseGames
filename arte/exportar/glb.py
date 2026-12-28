"""Escreve .glb direto do numpy: uma superficie por malha, cor RGBA de vertice, tangente, pele e animacao em degraus.

Feito a mao para nao depender do que o exportador do Blender resolve descartar (alfa da cor, chave por pose).
Entra no eixo do Blender (Z para cima) e sai no do glTF/Godot (Y para cima).
"""
import json, struct
import numpy as np

EIXO = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)     # Blender -> glTF


def girar(a): return np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
def matriz(M): return EIXO @ np.asarray(M, float) @ EIXO.T


def decompor(M):
    """Matriz (sem cisalhamento) -> translacao, quaternio xyzw, escala."""
    M = np.asarray(M, float); A = M[:3, :3]; e = np.linalg.norm(A, axis=0); r = A / e
    k = np.array([[r[0, 0] - r[1, 1] - r[2, 2], 0, 0, 0], [r[0, 1] + r[1, 0], r[1, 1] - r[0, 0] - r[2, 2], 0, 0],
                  [r[0, 2] + r[2, 0], r[1, 2] + r[2, 1], r[2, 2] - r[0, 0] - r[1, 1], 0],
                  [r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1], r[0, 0] + r[1, 1] + r[2, 2]]]) / 3
    w, v = np.linalg.eigh(k); q = v[:, np.argmax(w)]
    return M[:3, 3], q if q[3] >= 0 else -q, e


class Glb:
    def __init__(s):
        s.bin = bytearray(); s.d = dict(asset=dict(version='2.0', generator='BaseGames arte/exportar'), scene=0, scenes=[dict(nodes=[])],
                                        nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[],
                                        materials=[dict(name='massa', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))])

    def dado(s, a, tipo, comp, alvo=None, norm=False, limites=False):
        a = np.ascontiguousarray(a); s.bin += b'\0' * (-len(s.bin) % 4); bv = dict(buffer=0, byteOffset=len(s.bin), byteLength=a.nbytes)
        if alvo: bv['target'] = alvo
        s.bin += a.tobytes(); s.d['bufferViews'].append(bv)
        ac = dict(bufferView=len(s.d['bufferViews']) - 1, componentType=comp, count=len(a), type=tipo)
        if norm: ac['normalized'] = True
        if limites: b = a.reshape(len(a), -1); ac['min'], ac['max'] = [float(x) for x in b.min(0)], [float(x) for x in b.max(0)]
        s.d['accessors'].append(ac); return len(s.d['accessors']) - 1

    def malha(s, nome, m, pele=False):
        f = lambda a: a.astype('<f4'); n = len(m['pos'])
        at = dict(POSITION=s.dado(f(girar(m['pos'])), 'VEC3', 5126, 34962, limites=True), NORMAL=s.dado(f(girar(m['nor'])), 'VEC3', 5126, 34962),
                  TANGENT=s.dado(f(np.concatenate([girar(m['tg']), np.ones((n, 1))], 1)), 'VEC4', 5126, 34962), TEXCOORD_0=s.dado(f(m['uv']), 'VEC2', 5126, 34962),
                  COLOR_0=s.dado(np.round(m['cor'] * 65535).astype('<u2'), 'VEC4', 5123, 34962, True))
        if 'tinge' in m and m['tinge'].any():        # UV2.x = 1 onde a cor muda no jogo; quem nao tem, le 0
            at['TEXCOORD_1'] = s.dado(f(np.stack([m['tinge'], np.zeros(n)], 1)), 'VEC2', 5126, 34962)
        if pele:
            j = np.zeros((n, 4), 'u1'); j[:, 0] = m['junta']; w = np.zeros((n, 4), '<f4'); w[:, 0] = 1
            at['JOINTS_0'] = s.dado(j, 'VEC4', 5121, 34962); at['WEIGHTS_0'] = s.dado(w, 'VEC4', 5126, 34962)
        i = s.dado(m['idx'].astype('<u2' if n < 65535 else '<u4'), 'SCALAR', 5123 if n < 65535 else 5125, 34963)
        s.d['meshes'].append(dict(name=nome, primitives=[dict(attributes=at, indices=i, material=0)])); return len(s.d['meshes']) - 1

    def no(s, nome, raiz=True, **k):
        s.d['nodes'].append(dict(name=nome, **k)); i = len(s.d['nodes']) - 1
        if raiz: s.d['scenes'][0]['nodes'].append(i)
        return i

    def salvar(s, arq):
        s.bin += b'\0' * (-len(s.bin) % 4); s.d['buffers'] = [dict(byteLength=len(s.bin))]
        j = json.dumps(s.d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
        with open(arq, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.bin)))
            f.write(struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.bin), 0x004E4942) + s.bin)
