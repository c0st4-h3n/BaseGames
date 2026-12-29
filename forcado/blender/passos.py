"""Pés e cabeça no espaço do mundo, por cima de anima.py. Feito para o sabujo e o monteiro; serve a qualquer bicho.
A diferença para planta(): as chaves dos pés são posições no CHÃO DO MUNDO. Quando o jogo empurra o corpo (`avanco` do golpe), o pé firme
recua na mesma medida dentro do clipe, e não escorrega. O pé gira em torno da ponta (calcanhar levanta), não do tornozelo."""
from anima import *

def _qt(R): return Matrix(np.asarray(R, float).tolist()).to_quaternion()
def meio(A, B, w):
    """rotação entre duas matrizes"""
    return np.array(_qt(A).slerp(_qt(B), float(w)).to_matrix())
def desl(av):
    """metros que o jogo já empurrou o corpo para a frente em t: a mesma conta do `avanco` do golpe"""
    return lambda t: sum(q[2] * min(1., max(0., (t - q[0]) / (q[1] - q[0]))) for q in (av or ()))
def curva(ks, laco=False):
    """curva de um número só: [(t, valor)]"""
    f = chaves([(t, {'v': (v, 0, 0)}) for t, v in ks], laco); return lambda t: f(t)[0]['v'][0]
def espelho(f):
    """troca direita e esquerda do clipe inteiro, inclusive matrizes do IK"""
    M = np.diag([-1., 1., 1.]); tr = lambda b: b[:-1] + ('L' if b[-1] == 'R' else 'R') if b[-2:] in ('.R', '.L') else b
    def h(t): p, r = f(t); return {tr(b): (M @ e @ M if isinstance(e, np.ndarray) and e.shape == (3, 3) else (e[0], -e[1], -e[2])) for b, e in p.items()}, (-r[0], r[1], r[2])
    return h
def cabeca(E, f, osso='head', atraso=.045, dur=None):
    """os ângulos de `osso` valem no mundo (o olhar não balança com o tronco) e chegam um pouco depois. Chave 'HL': (1, 0, 0) volta a prender no corpo."""
    par = E.b[osso][0]
    def h(t):
        pose, raiz = f(t); pose = dict(pose); u = t - atraso; q = f(u % dur if dur else max(0., u))[0]; w = pose.pop('HL', (0, 0, 0))[0]; R = eul(*q.get(osso, (0, 0, 0)))
        L = E.fk({k: v for k, v in pose.items() if k in E.b}, raiz)[1][par].T @ R; pose[osso] = L if w < .01 else meio(L, R, min(1., w)); return pose, raiz
    return h
def pisa(E, f, pernas, pes=None, av=None, arco=.10, erro=None):
    """pernas = [(coxa, canela, pé, ponta do pé em repouso, polo)]. pes = {pé: [(t, x, y, {giro, tip, z, m, alto})]}: deslocamento da ponta em relação ao repouso.
    m: 'm' chão do mundo (padrão), 'l' anda junto com o corpo (pé no ar), 'c' preso ao tronco (bicho caído). tip > 0 levanta o calcanhar. Entre chaves diferentes no chão o pé dá um passo em arco."""
    s = desl(av); pes = pes or {}
    def poe(L, k, t, P, Q):
        a, b, c, T0, polo = L; o = k[3] if len(k) > 3 else {}; m = o.get('m', 'm'); d = V(k[1], k[2], o.get('z', 0.)); R = eul(o.get('tip', 0.), o.get('rol', 0.), o.get('giro', 0.)); par = E.b[a][0]; pl = V(*polo)
        if m == 'c': return P[par] + Q[par] @ (V(*T0) + d - E.b[par][1]), Q[par] @ R, Q[par] @ pl
        fr = Q[par] @ V(0, -1, 0); y = math.atan2(fr[0], -fr[1]) * .5 + rad(o.get('giro', 0.)) * .5; pl = eul(0, 0, math.degrees(y)) @ pl
        return V(*T0) + d + V(0, s(t) if m == 'm' else 0., 0), R, pl
    def h(t):
        pose, raiz = f(t); pose = {k: v for k, v in pose.items() if k in E.b}; P, Q = E.fk(pose, raiz)
        for L in pernas:
            a, b, c, T0, polo = L; ks = pes.get(c) or [(0, 0, 0)]; i = max(0, sum(1 for k in ks if k[0] <= t + 1e-9) - 1); k0 = ks[i]; k1 = ks[min(i + 1, len(ks) - 1)]; w = 0. if k1 is k0 else min(1., max(0., (t - k0[0]) / max(1e-6, k1[0] - k0[0]))); e = w * w * (3 - 2 * w)
            p0, R0, q0 = poe(L, k0, t, P, Q); p1, R1, q1 = poe(L, k1, t, P, Q); o0, o1 = (k[3] if len(k) > 3 else {} for k in (k0, k1)); p = p0 * (1 - e) + p1 * e; R = meio(R0, R1, e) if k1 is not k0 else R0; pl = q0 * (1 - e) + q1 * e
            if o0.get('m', 'm') == 'm' == o1.get('m', 'm'):
                mov = math.hypot(k1[1] - k0[1], k1[2] - k0[2])
                if mov > .03 and not o0.get('z') and not o1.get('z'): p = p + V(0, 0, o1.get('alto', min(arco, mov * .45)) * math.sin(math.pi * w ** .85)); R = R @ eul(24 * math.sin(math.pi * w) * (1 - w * .7), 0, 0)
            alvo = p + R @ (E.b[c][1] - V(*T0)); E.ik(pose, raiz, a, b, c, alvo, tuple(pl), R, polo0=polo)
            if erro is not None:
                g = np.linalg.norm(E.fk(pose, raiz)[0][c] - alvo); k = erro.setdefault(c, [0, 0])
                if g > k[0]: k[:] = [round(float(g), 3), round(t, 2)]
        return pose, raiz
    return h
def marcha(E, dur, vel, corpo, pernas, toca, contato, altura, tips, centro=None, atraso=.03):
    """passada de quadrúpede. pernas como em pisa(); toca = {pé: fase em que encosta}; contato, altura e tips por pé (ou um valor para todos).
    tips = [(g, graus)] com g 0..1 no apoio e 1..2 no ar. No ar o pé sai e chega com a velocidade do chão, sem solavanco. O corpo baixa sozinho se a perna não alcança.
    A cabeça do corpo(fase 0..1) usa ângulos do mundo, como em cabeca()."""
    pega = lambda o, c: o[c] if isinstance(o, dict) else o; T = {}
    for L in pernas:
        c = L[2]; ks = pega(tips, c); T[c] = curva(ks, True)
    def pe(L, fz):
        c, T0 = L[2], V(*L[3]); k = pega(contato, c); P = vel * dur * k; g = (fz - toca[c]) % 1; cx, cy = (centro or {}).get(c, (0, 0))
        if g < k: x = g / k; y = P * (.5 - x); z = 0; u = x
        else: x = (g - k) / (1 - k); m = -vel * dur * (1 - k) * .55; x2, x3 = x * x, x ** 3; y = (2 * x3 - 3 * x2 + 1) * -P / 2 + (x3 - 2 * x2 + x) * m + (-2 * x3 + 3 * x2) * P / 2 + (x3 - x2) * m; z = pega(altura, c) * math.sin(math.pi * x ** .82) ** 1.15; u = 1 + x
        R = eul(T[c](u), 0, 0); return T0 + V(cx, cy - y, z) + R @ (E.b[c][1] - T0), R, g < k
    base = cabeca(E, lambda u: corpo((u / dur) % 1), atraso=atraso, dur=dur)
    N = 48; baixa = np.zeros(N); LL = {L[2]: np.linalg.norm(E.b[L[1]][1] - E.b[L[0]][1]) + np.linalg.norm(E.b[L[2]][1] - E.b[L[1]][1]) for L in pernas}
    for i in range(N):
        H, _ = E.fk(*base(i / N * dur))
        for L in pernas:
            alvo, _, chao = pe(L, i / N); r = H[L[0]] - alvo; m = LL[L[2]] * .985
            if chao: baixa[i] = max(baixa[i], r[2] - math.sqrt(max(1e-4, m * m - r[0] ** 2 - r[1] ** 2)))
    mx = np.max([np.roll(baixa, k) for k in range(-3, 4)], 0); baixa = np.mean([np.roll(mx, k) for k in range(-3, 4)], 0)
    def f(t):
        fz = (t / dur) % 1; pose, raiz = base(fz * dur); u = fz * N; i = int(u) % N; raiz = (raiz[0], raiz[1], raiz[2] - baixa[i] - (baixa[(i + 1) % N] - baixa[i]) * (u % 1)); Q = E.fk(pose, raiz)[1]
        for L in pernas: alvo, R, _ = pe(L, fz); E.ik(pose, raiz, L[0], L[1], L[2], alvo, tuple(V(*L[4])), R, polo0=L[4])
        return pose, raiz
    f.baixa = baixa.max(); return (dur, 1, f, dict(v=round(abs(vel), 3)))
def confere(E, parts, anims, lim=.035):
    """avisa onde a malha afunda no chão: clipe, quanto, quando e que peça"""
    P = [p for p in parts() if len(p.v)]; v = np.concatenate([p.v for p in P]); dono = np.concatenate([[i] * len(p.v) for i, p in enumerate(P)]); W = np.zeros((len(v), len(E.ordem)))
    for i, b in enumerate([b for p in P for b in p.bones]):
        for k, w in b.items(): W[i, E.ordem.index(k)] = w
    W /= W.sum(1, keepdims=True); usa = [(j, n) for j, n in enumerate(E.ordem) if W[:, j].any()]
    for nm, a in anims.items():
        pior = (0, 0, 0)
        for t in np.linspace(0, a[0] * .999, max(8, int(a[0] * 16))):
            p, r = a[2](t); H, Q = E.fk(p, r); z = sum(W[:, j] * (H[n][2] + (v - E.b[n][1]) @ Q[n][2]) for j, n in usa); k = int(np.argmin(z))
            if z[k] < pior[0]: pior = (float(z[k]), t, k)
        if pior[0] < -lim: print(f'## afunda: {nm} {pior[0]:.2f} m em {pior[1]:.2f}s, {P[dono[pior[2]]].name}', flush=True)
def faz(nome, parts, bones, size, anims, **kw):
    """build() completo, ou só as animações se a variável SO_ANIMA estiver ligada (segundos em vez de minuto; não mexe no .blend)"""
    arq = os.path.join(OUT, nome + '.json')
    if os.environ.get('SO_ANIMA') and os.path.exists(arq):
        d = json.load(open(arq)); assert [b[0] for b in d['bones']] == [b[0] for b in bones], 'ossos mudaram: rode sem SO_ANIMA'; res = {}
        for nm, an in anims.items():
            dur, loop, src = an[:3]; meta = an[3] if len(an) > 3 else {}; N = max(2, int(round(dur * 24))); tr = {b[0]: [] for b in bones}; rt = []; ant = {}
            for f in range(N + 1):
                pose, root = src(f / N * dur)
                for b in bones:
                    q = _qt(rot3(pose.get(b[0], (0, 0, 0))))
                    if b[0] in ant and q.dot(ant[b[0]]) < 0: q.negate()
                    ant[b[0]] = q.copy(); tr[b[0]].append([q.x, q.z, -q.y, q.w])
                rt.append([root[0], root[2], -root[1]])
            res[nm] = dict(n=N, d=round(dur, 4), loop=int(loop), q={k: [int(round(float(x) * 2000)) for x in np.array(q).ravel()] for k, q in enumerate(tr.values()) if np.abs(np.array(q)[:, :3]).max() > 1e-3}, s=.001, r=[int(round(float(x) * 1000)) for x in np.array(rt).ravel()], **meta)
        d['anims'] = res; open(arq + '.tmp', 'w').write(json.dumps(d, separators=(',', ':'))); os.replace(arq + '.tmp', arq)
    else: build(nome, parts(), bones, size, anims=anims, **kw)
    print(f'## {nome}: {os.path.getsize(arq) / 1024:.0f} KB, {len(anims)} clipes, {sum(a[0] for a in anims.values()):.1f} s de animação', flush=True)
