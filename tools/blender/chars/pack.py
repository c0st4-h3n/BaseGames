"""Compacta o GLB do Blender: normais i8, pesos u8, cor u8 (linear), rotacoes i16 (KHR_mesh_quantization),
remove trilhas constantes iguais ao repouso e reduz quadros-chave redundantes. Sem dependencias alem de numpy."""
import json, struct
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def read(path):
    b = open(path, 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]
    return json.loads(b[20:20 + jl]), b[20 + jl + 8:]
def acc(js, bn, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    t = CT[a['componentType']]; n = NC[a['type']]; x = np.frombuffer(bn, t, a['count'] * n, o).reshape(a['count'], n)
    if a.get('normalized'): x = x.astype(np.float32) / np.iinfo(t).max
    return x

def slerp(a, b, t):
    d = np.dot(a, b)
    if d < 0: b, d = -b, -d
    if d > .9995: r = a + (b - a) * t; return r / np.linalg.norm(r)
    th = np.arccos(min(1, d)); return (a * np.sin((1 - t) * th) + b * np.sin(t * th)) / np.sin(th)
def reduce(ts, tracks, tol_rot, tol_pos):
    """Escolhe quadros-chave comuns a todas as trilhas do clipe, dentro da tolerancia."""
    n = len(ts); keep = [0]; i = 0
    def ok(i, k):
        for v, rot, soft in tracks:
            if rot and abs(np.dot(v[i], v[k])) < .60: return False   # nunca pular mais de ~105 graus
            for m in range(i + 1, k):
                t = (ts[m] - ts[i]) / (ts[k] - ts[i])
                if rot: e = 2 * np.arccos(min(1, abs(np.dot(slerp(v[i], v[k], t), v[m])))) / (tol_rot * soft)
                else: e = np.abs(v[i] + (v[k] - v[i]) * t - v[m]).max() / tol_pos
                if e > 1: return False
        return True
    while i < n - 1:
        j = i + 1
        while j + 1 < n and j - i < 6 and ok(i, j + 1): j += 1
        keep.append(j); i = j
    return keep

def run(src, dst, rest_drop=True, tol_deg=3.0, tol_pos=.007, durs=None):
    js, bn = read(src); out = bytearray(); bvs, acs = [], []; memo = {}; streams = {}
    def put(x, ctype, typ, norm=False, target=None, minmax=False):
        raw = x.tobytes(); key = (raw, ctype, typ, norm, target); vk = (ctype, typ, norm, target)
        if key in memo: return memo[key]
        if vk not in streams: streams[vk] = (len(bvs), bytearray()); bvs.append({'buffer': 0, 'byteOffset': 0, 'byteLength': 0, **({'target': target} if target else {}), **({'byteStride': len(raw) // len(x)} if target == 34962 else {})})
        bi, st = streams[vk]
        while len(st) % 4: st.append(0)
        a = {'bufferView': bi, 'componentType': ctype, 'count': len(x), 'type': typ}
        if st: a['byteOffset'] = len(st)
        st.extend(raw)
        if norm: a['normalized'] = True
        if minmax: a['min'] = [round(float(q), 5) for q in x.min(0)]; a['max'] = [round(float(q), 5) for q in x.max(0)]
        acs.append(a); memo[key] = len(acs) - 1; return memo[key]
    geo = 0
    for m in js['meshes']:
        for p in m['primitives']:
            A = p['attributes']; N = {}
            pos = acc(js, bn, A['POSITION']); nor = acc(js, bn, A['NORMAL']); col = acc(js, bn, A['COLOR_0'])
            jo = acc(js, bn, A['JOINTS_0']); we = acc(js, bn, A['WEIGHTS_0']); idx = acc(js, bn, p['indices']).ravel()
            if col.shape[1] == 3: col = np.hstack([col, np.ones((len(col), 1), np.float32)])
            n8 = np.zeros((len(nor), 4), np.int8); n8[:, :3] = np.round(nor * 127)
            c8 = np.maximum(np.round(np.clip(col, 0, 1) * 255), 1).astype(np.uint8); c8[:, 3] = 255   # linear
            w8 = np.floor(we * 255 + .5).astype(np.int32); r = np.arange(len(w8)); w8[r, w8.argmax(1)] += 255 - w8.sum(1)
            j8 = np.where(w8 > 0, jo, 0).astype(np.uint8); w8 = w8.astype(np.uint8)
            # solda vertices identicos
            rec = np.hstack([np.ascontiguousarray(np.round(pos, 5).astype(np.float32)).view(np.uint8).reshape(len(pos), 12), n8.view(np.uint8), c8, j8, w8])
            _, first, inv = np.unique(np.ascontiguousarray(rec).view(np.dtype((np.void, rec.shape[1]))).ravel(), return_index=True, return_inverse=True)
            order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); first = first[order]; idx = rank[inv.ravel()[idx]]
            q = lambda x: np.ascontiguousarray(x[first])
            N['POSITION'] = put(q(np.round(pos, 5).astype(np.float32)), 5126, 'VEC3', target=34962, minmax=True)
            N['NORMAL'] = put(q(n8), 5120, 'VEC4', True, 34962); acs[N['NORMAL']]['type'] = 'VEC3'
            N['COLOR_0'] = put(q(c8), 5121, 'VEC4', True, 34962)
            N['JOINTS_0'] = put(q(j8), 5121, 'VEC4', False, 34962); N['WEIGHTS_0'] = put(q(w8), 5121, 'VEC4', True, 34962)
            p['attributes'] = N; p['indices'] = put(idx.astype(np.uint16).reshape(-1, 1), 5123, 'SCALAR', target=34963)
    geo = sum(len(s) for _, s in streams.values())
    for s in js['skins']: s['inverseBindMatrices'] = put(acc(js, bn, s['inverseBindMatrices']).copy(), 5126, 'MAT4')
    rest = {'rotation': [0, 0, 0, 1], 'translation': [0, 0, 0], 'scale': [1, 1, 1]}
    for an in js.get('animations', []):
        T = []
        for ch in an['channels']:
            sm = an['samplers'][ch['sampler']]; path = ch['target']['path']; ts = acc(js, bn, sm['input']).ravel().astype(np.float64); v = acc(js, bn, sm['output']).astype(np.float64)
            base = np.array(js['nodes'][ch['target']['node']].get(path, rest[path])); rot = path == 'rotation'
            dev = np.minimum(np.abs(v - base).max(1), np.abs(v + base).max(1)) if rot else np.abs(v - base).max(1)
            if rest_drop and dev.max() < 1e-3: continue
            T.append((ch['target'], ts, v, rot))
        n = max(len(t[1]) for t in T); ts = next(t[1] for t in T if len(t[1]) == n)
        assert all(len(t[1]) == n for t in T), an['name']
        if durs: ts = ts * (durs[an['name']] / ts[-1])   # duracao exata mesmo fora da grade de 30 qps
        k = reduce(ts, [(t[2], t[3], 4 if js['nodes'][t[0]['node']]['name'].startswith('cape') else 1.4 if 'arm' in js['nodes'][t[0]['node']]['name'] else 1) for t in T], np.radians(tol_deg), tol_pos); print(f"  {an['name']:8s} {ts[-1]:.2f}s {n} -> {len(k)} chaves, {len(T)} trilhas")
        i = put(ts[k].astype(np.float32).reshape(-1, 1), 5126, 'SCALAR', minmax=True); S, Cn = [], []
        while len(out) % 4: out.append(0)
        st = len(out); bvs.append({'buffer': 0, 'byteOffset': st, 'byteLength': 0}); bi = len(bvs) - 1
        for tg, _, v, rot in T:
            x = np.round(v[k] * 32767).astype(np.int16) if rot else v[k].astype(np.float32)
            a = {'bufferView': bi, 'byteOffset': len(out) - st, 'componentType': 5122 if rot else 5126, 'count': len(k), 'type': 'VEC4' if rot else 'VEC3'}
            if rot: a['normalized'] = True
            out.extend(x.tobytes()); acs.append(a); Cn.append({'sampler': len(S), 'target': tg}); S.append({'input': i, 'output': len(acs) - 1})
        bvs[bi]['byteLength'] = len(out) - st
        an['channels'], an['samplers'] = Cn, S
    for bi, st in streams.values():
        while len(out) % 4: out.append(0)
        bvs[bi].update(byteOffset=len(out), byteLength=len(st)); out.extend(st)
    # todas as malhas com o mesmo esqueleto usam UMA skin (uma unica textura de ossos no three.js)
    uniq, remap = [], {}
    for i, sk in enumerate(js['skins']):
        key = {k: v for k, v in sk.items() if k != 'name'}
        if key not in [{k: v for k, v in u.items() if k != 'name'} for u in uniq]: uniq.append(sk)
        remap[i] = [{k: v for k, v in u.items() if k != 'name'} for u in uniq].index(key)
    js['skins'] = uniq
    for nd in js['nodes']:
        if 'skin' in nd: nd['skin'] = remap[nd['skin']]
        for k in ('rotation', 'translation', 'scale'):
            if k in nd:
                nd[k] = [round(x, 5) + 0.0 for x in nd[k]]
                if np.allclose(nd[k], rest[k], atol=1e-5): del nd[k]
    js['accessors'], js['bufferViews'] = acs, bvs
    while len(out) % 4: out.append(0)
    js['buffers'] = [{'byteLength': len(out)}]
    for k in ('extensionsUsed', 'extensionsRequired'): js[k] = sorted(set(js.get(k, [])) | {'KHR_mesh_quantization'})
    js['extensionsRequired'] = ['KHR_mesh_quantization']
    t = json.dumps(js, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    with open(dst, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(t) + 8 + len(out)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(out), b'BIN\0') + out)
    print(f'pack: geometria {geo / 1024:.0f} KB, animacao {(len(out) - geo) / 1024:.0f} KB, json {len(t) / 1024:.0f} KB, {len(js["skins"])} skin(s)')
