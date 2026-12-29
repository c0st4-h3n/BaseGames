"""Batedor: camponês forçado a espantar a caça. Saco de aniagem na cabeça, trompa de chifre costurada na boca, matraca, tocha apagando.
Traz também as ajudas de animação usadas por ele e pelo besteiro: maos() (mão por alvo) e pisa() (pé preso ao chão do mundo, mesmo com avanço)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *; from anima import *; from caretas import *

# ------------------------------------------------------------------ ajudas de animação
nrm = lambda v: V(*v) / (np.linalg.norm(V(*v)) + 1e-9)
def _mistura(q0, q1, w):
    a = Matrix(np.asarray(q0).tolist()).to_quaternion(); b = Matrix(np.asarray(q1).tolist()).to_quaternion(); return np.array(a.slerp(b, w).to_matrix())
def _quadro2(y, z): y = nrm(y); z = nrm(z); z = z + V(0, 0, -1) * .25 * max(0, abs(y.dot(z)) - .7); z = z - y * y.dot(z); z = nrm(z); return np.stack([np.cross(y, z), y, z], 1)
def _quadro3(y, u): y = nrm(y); u = V(*u); u = nrm(u - y * y.dot(u)); return np.stack([np.cross(y, u), y, u], 1)
def maos(E, f, eixo, cima={}):
    """braços por alvo. Chaves extras na pose, todas no espaço do peito em repouso: mR/mL = onde fica o pulso, dR/dL = para onde aponta a arma,
    cR/cL = para onde aponta o cotovelo. cab = rotação da cabeça no mundo (ela olha para a frente enquanto o tronco gira).
    esp = (1, 1, 0) diz que os alvos daquela chave estão no espaço do personagem, e não no do peito (posição, direção): use nos impactos.
    uR/uL = para onde aponta o lado de cima da arma (besta); precisa de cima = {'R': esse lado em repouso}.
    eixo = {'R': direção da arma em repouso, 'L': ...}. Quem não tem mR/mL fica com os ângulos comuns."""
    r0 = {}
    for s in 'RL':
        h0, k0, w0 = (E.b[n + s][1] for n in ('arm.', 'fore.', 'hand.')); u = nrm(w0 - h0); r0[s] = (tuple(nrm((k0 - h0) - u * (k0 - h0).dot(u))), w0, nrm(w0 - k0))
    def h(t):
        pose, raiz = f(t); X = {k: V(*pose[k]) for k in pose if k in ('mR', 'mL', 'dR', 'dL', 'cR', 'cL', 'cab', 'esp', 'uR', 'uL')}; pose = {k: v for k, v in pose.items() if k not in X}
        P, Q = E.fk(pose, raiz); Pc, Qc, c0 = P['chest'], Q['chest'], E.b['chest'][1]
        if 'cab' in X: pose['head'] = Q[E.b['head'][0]].T @ eul(*X['cab'])
        wp, wd, _ = X.get('esp', V(0, 0, 0)); pos = lambda m: (Pc + Qc @ (m - c0)) * (1 - wp) + m * wp; dr = lambda d: nrm(Qc @ nrm(d) * (1 - wd) + nrm(d) * wd)
        for s in 'RL':
            if 'm' + s not in X: continue
            a, b, c = 'arm.' + s, 'fore.' + s, 'hand.' + s; p0, w0, f0 = r0[s]; E.ik(pose, raiz, a, b, c, pos(X['m' + s]), Qc @ nrm(X.get('c' + s, p0)), polo0=p0)
            P2, Q2 = E.fk(pose, raiz); ant = nrm(P2[c] - P2[b])
            if 'u' + s in X: pose[c] = Q2[b].T @ (_quadro3(dr(X['d' + s]), dr(X['u' + s])) @ _quadro3(eixo[s], cima[s]).T)
            elif 'd' + s in X: pose[c] = Q2[b].T @ (_quadro2(dr(X['d' + s]), ant) @ _quadro2(eixo[s], f0).T)
        return pose, raiz
    return h
def avancou(av, t):
    """deslocamento que o jogo já deu ao corpo (golpe.avanco = [[t0, t1, metros, graus]]) no instante t, em (x, y) do Blender"""
    d = np.zeros(2)
    for q in av: k = min(1, max(0, (t - q[0]) / (q[1] - q[0]))) * q[2]; a = rad(q[3] if len(q) > 3 else 0); d += V(math.sin(a), -math.cos(a)) * k
    return d
def pisa(E, f, pes=None, av=(), pernas=PERNAS, arco=.11, polo=(0, -1, 0), solto=None):
    """como planta(), mas as posições dos pés são do MUNDO: com `av` igual ao avanco do golpe, o pé de apoio não escorrega.
    pes = {'foot.R': [(t, (dx, dy), giro, altura, ponta)]}: ponta em graus gira o pé sobre os dedos (80 = ajoelhado, 150 = peito do pé no chão). solto(t) 0..1 (ou {pé: função}) larga o chão e usa os ângulos da pose (mortes, chute)."""
    def h(t):
        pose, raiz = f(t); pose = dict(pose); w0 = V(*avancou(av, t), 0)
        for L in pernas:
            a, b, c = L[:3]; so = solto(t) if callable(solto) else (solto or {}).get(c, lambda t: 0)(t)
            if so > .995: continue
            ks = (pes or {}).get(c, [(0, (0, 0), 0)]); i = max(0, sum(1 for k in ks if k[0] <= t) - 1); k0 = ks[i]; k1 = ks[min(i + 1, len(ks) - 1)]; w = 0 if k1 is k0 else (t - k0[0]) / max(1e-6, k1[0] - k0[0]); w = min(1, max(0, w)); e = w * w * (3 - 2 * w)
            d = V(*k0[1]) * (1 - e) + V(*k1[1]) * e; g = k0[2] * (1 - e) + k1[2] * e; mov = np.linalg.norm(V(*k1[1]) - V(*k0[1])); z = min(arco, mov * .45) * math.sin(math.pi * w); dz = (k0[3] if len(k0) > 3 else 0) * (1 - e) + (k1[3] if len(k1) > 3 else 0) * e; pt = (k0[4] if len(k0) > 4 else 0) * (1 - e) + (k1[4] if len(k1) > 4 else 0) * e
            o = {n: pose.get(n, (0, 0, 0)) for n in (a, b, c)}; P, _ = E.fk(pose, raiz); alvo = E.b[c][1] + V(d[0], d[1], z + dz) - w0
            # pé longe demais: levanta o calcanhar (gira na ponta do pé) em vez de esticar a perna
            L1 = np.linalg.norm(E.b[b][1] - E.b[a][1]) + np.linalg.norm(E.b[c][1] - E.b[b][1]); D = alvo - P[a]; tip = min(50, max(0, np.linalg.norm(D) - L1 * .985) * 460) if D[1] > -.05 and pt < 5 else 0; dp = E.b[c][2] - E.b[c][1]; dp = V(0, dp[1], dp[2]); giro = eul(0, 0, g)
            E.ik(pose, raiz, a, b, c, alvo + giro @ (dp - eul(tip, 0, 0) @ dp), giro @ V(*polo), giro @ eul(18 * math.sin(math.pi * w) * (mov > .02 and pt < 5) + tip + pt, 0, 0), polo0=polo)
            if so > .005:
                for n in o: pose[n] = _mistura(rot3(pose[n]), rot3(o[n]), so)
        return pose, raiz
    return h
def treme(f, ossos, k=1., hz=11, env=lambda t: 1.):
    """tremor fino por cima de tudo (medo, esforço)"""
    def h(t):
        p, r = f(t); e = env(t) * k; return soma(p, {b: (a * e * S(t * hz, i * .37), a * .6 * e * S(t * hz * 1.31, i * .21), a * .5 * e * S(t * hz * .83, i * .53)) for i, (b, a) in enumerate(ossos.items())}), r
    return h
def trilhas(bones, anims, fps=24):
    res = {}
    for nm, an in anims.items():
        dur, loop, src = an[:3]; meta = dict(an[3]) if len(an) > 3 else {}; N = max(2, int(round(dur * meta.pop('fps', fps)))); tr = {b[0]: [] for b in bones}; rt = []; ant = {}
        for f in range(N + 1):
            pose, root = src(f / N * dur)
            for b in bones:
                q = Matrix(rot3(pose.get(b[0], (0, 0, 0))).tolist()).to_quaternion()
                if b[0] in ant and q.dot(ant[b[0]]) < 0: q.negate()
                ant[b[0]] = q.copy(); tr[b[0]].append([q.x, q.z, -q.y, q.w])
            rt.append([root[0], root[2], -root[1]])
        tracks = {}
        for k, (b, q) in enumerate(tr.items()):
            q = np.array(q)
            if np.abs(q[:, :3]).max() > 1e-3: tracks[k] = [int(round(float(x) * 2000)) for x in q.ravel()]
        res[nm] = dict(n=N, d=round(dur, 4), loop=int(loop), q=tracks, s=.001, r=[int(round(float(x) * 1000)) for x in np.array(rt).ravel()], **meta)
    return res
def so_anima(nome, bones, anims):
    """troca só as animações do JSON já pronto (rápido, para ajustar movimento). Use ANIMA=1 ferramentas/bl.sh nome"""
    arq = os.path.join(OUT, nome + '.json'); d = json.load(open(arq)); d['anims'] = trilhas(bones, anims); d.update(p=[round(x, 3) for x in d['p']], n=[round(x, 2) for x in d['n']], w=[round(x, 2) for x in d['w']], g=[int(x) if x in (0, 1) else x for x in d['g']]); json.dump(d, open(arq, 'w'), separators=(',', ':')); print(f'## {nome}: só animação, {sum(a["d"] for a in d["anims"].values()):.1f}s em {len(anims)} clipes, {os.path.getsize(arq) // 1024} KB', flush=True)
def confere(E, partes, anims, avs={}):
    """para cada clipe: ponto mais baixo da malha, por peça, e escorregão do pé de apoio (m/s no mundo)"""
    VV = [(p.name, p.v[::2], [max(b.items(), key=lambda x: x[1])[0] for b in p.bones][::2]) for p in partes if not p.name.startswith('chama')]; VV = [(n, {k: v[[i for i, q in enumerate(ks) if q == k]] for k in set(ks)}) for n, v, ks in VV]
    for nm, an in anims.items():
        dur, loop, f = an[:3]; meta = an[3] if len(an) > 3 else {}; lo = (9, '', 0); fundo = []; esc = [(0, 0, '')]; ant = None; N = max(8, int(dur * 24))
        for i in range(N + 1):
            t = dur * i / N; pose, raiz = f(t); P, Q = E.fk(pose, raiz)
            for n, d in VV:
                for k, v in d.items():
                    m = (P[k][2] + (v - E.b[k][1]) @ Q[k][2]).min()
                    if m < lo[0]: lo = (m, n, t)
                    if m < -.045: fundo.append((round(t, 2), n, round(m, 2)))
            w0 = V(*avancou(avs.get(nm, []), t), 0); ft = {s: P['foot.' + s] + Q['foot.' + s] @ (E.b['foot.' + s][2] - E.b['foot.' + s][1]) + w0 for s in 'RL'}
            if ant is not None and not meta.get('v'): esc += [(np.linalg.norm((ft[s] - ant[s])[:2]) / (dur / N), t, s) for s in 'RL' if ft[s][2] < .045 and ant[s][2] < .045]
            ant = ft
        e = max(esc); print(f'## {nm:10s} chão {lo[0]:+.3f} em {lo[1]} t={lo[2]:.2f}  escorrega {e[0]:.2f} m/s pé {e[2]} t={e[1]:.2f}' + (f'  FUNDO {sorted(fundo, key=lambda q: q[2])[:3]} {len(set(q[0] for q in fundo))} quadros {min(fundo)[0]}-{max(fundo)[0]}' if fundo else ''), flush=True)

def tubo(name, pts, n=8, ini=None, **kw):
    """loft que pode subir, descer e dobrar sem torcer: pts = [(centro, r1, r2[, eixo])]; ini = para onde aponta r2 no começo"""
    C = [V(*q[0]) for q in pts]; m = len(C); L = [0.]; Ts = []
    for i, q in enumerate(pts): Ts.append(nrm(q[3]) if len(q) > 3 else nrm(C[min(i + 1, m - 1)] - C[max(i - 1, 0)]))
    for i in range(1, m): d = C[i] - C[i - 1]; L.append(L[-1] + (np.linalg.norm(d) + 1e-4) * (1 if d.dot(Ts[i]) >= 0 else -1))
    p = loft(name, [((0, 0, l), q[1], q[2], (0, 0, 1)) for l, q in zip(L, pts)], n=n, **kw); B = nrm(ini or (0, -1, .01)); k = 0; v = p.v.copy()
    for i, q in enumerate(pts):
        T = Ts[i]; B = nrm(B - T * T.dot(B)); A = np.cross(B, T); c = 1 if q[1] <= 1e-6 else n
        for j in range(k, k + c): x, y, _ = p.v[j]; v[j] = C[i] + A * x + B * y
        k += c
    p.v = v; return p

# ------------------------------------------------------------------ pintura
def remendos(c, lista):
    """remendos costurados: (u, v, largura, altura, graus, cor)"""
    for i, (u, v, w, h, a, cor) in enumerate(lista):
        x = ((c.u - u + .5) % 1 - .5) * c.w; y = (c.v - v) * c.h; ca, sa = math.cos(rad(a)), math.sin(rad(a)); x, y = x * ca + y * sa, y * ca - x * sa
        q = c.noise(9, 3, i + 60) * .012; dx, dy = np.abs(x) - w / 2 + q, np.abs(y) - h / 2 - q; d = np.maximum(dx, dy); m = sm(.003, -.003, d); a_ = rgb(cor); tr = np.sin(x * 260) * np.sin(y * 260) * .25 + .8
        c.over(a_[None, :] * (tr * (.55 + .9 * c.noise(24, 3, i)))[:, None], m); c.H += .010 * m; c.dark(sm(.012, .0, np.abs(d - .003)), .6)
        al = np.where(dx > dy, y, x); pt = (np.sin(al * 2 * math.pi / .034) > .15) * sm(.011, .006, np.abs(d + .004)); c.over(rgb('#d8c9a0') * .9, pt * .9)
@painter
def trapo(c, col='#5c4a36', col2='#17100b', seed=0, rem=None, folds=8, lama=.5, trama=0.):
    PAINT['cloth'](c, col=col, col2=col2, folds=folds, amp=.035, seed=seed, k=.9)
    if trama: c.mul(.70 + .58 * (np.sin(c.s * trama) * np.sin(c.t * trama) * .5 + .5))
    if rem: remendos(c, rem)
    c.over(rgb('#2a1c12') * .8, sm(.48, .7, c.noise(8, 4, seed + 5) + .20 * sm(.95, .35, c.z)) * lama); c.dark(sm(.60, .76, c.streak(22, 1.4, 3, seed + 7)), .55)
OLHO = {'R': [(-.166, 1.590), (-.112, 1.634), (-.052, 1.612), (-.036, 1.558), (-.082, 1.524), (-.146, 1.540)], 'L': [(.040, 1.560), (.074, 1.584), (.116, 1.578), (.134, 1.540), (.100, 1.512), (.052, 1.520)]}
@painter
def saco(c, rosto=True):
    PAINT['cloth'](c, col='#c49a54', col2='#5e4222', folds=6, amp=.028, seed=4, fray=False, k=.62); c.mul(.66 + .62 * (np.sin(c.s * 270) * np.sin(c.t * 270) * .5 + .5)); q = desfaz(c.p); x, z, f = q[:, 0], q[:, 2], q[:, 1] < -.20
    c.over(rgb('#3a2416'), sm(.52, .72, c.noise(7, 4, 9)) * .7); c.dark(sm(1.40, 1.32, z), .35)
    if not rosto: return
    for s, dx in (('R', -.10), ('L', .088)):       # lágrimas sujas que escorreram dos buracos
        r = np.abs(x - dx - .012 * np.sin(z * 60) - (z - 1.52) * .12) - .010 - .010 * c.noise(30); c.dark(sm(.016, 0, r) * sm(1.35, 1.47, z) * (z < 1.55) * f, .55)
    for s in 'RL':
        d = poly_sd(x, z, OLHO[s]) + (c.noise(48, 2, 3) - .5) * .014; c.dark(sm(.028, .0, d) * f, .45); c.mul(1 + 1.3 * f * sm(.010, 0, np.abs(d - .008))); c.over(V(.006, .004, .004), sm(.003, -.004, d) * f)
    # boca: rasgo costurado à força em volta do chifre
    zb = 1.440 + .8 * x * x + .02 * np.sin(x * 14); d = np.maximum(np.abs(z - zb) - .010, np.abs(x) - .150); c.dark(sm(.020, 0, d) * f, .5); c.over(V(.01, .005, .004), sm(.004, -.003, d) * f); c.mul(1 + .8 * f * sm(.008, 0, np.abs(d - .010)))
    pt = sm(.0065, .003, np.abs(((x + .005) / .032 + .5) % 1 - .5) * .032) * sm(.052, .044, np.abs(z - zb - .006 * np.sin(x * 190))) * (np.abs(x) < .155) * f; c.over(rgb('#1c0f0a'), pt * .95)
    # marca do barão, a ferro quente: duas presas
    for k in (-1, 1): r = np.hypot(x - .012 - k * .040, z - 1.705); a = np.abs(r - .036); m = ((x - .012) * k > .008) * (q[:, 1] < -.16); c.dark(sm(.022, .0, a) * m, .3); c.over(rgb('#3a0f0a'), sm(.011, .004, a) * m * .9)
@painter
def pele(c, seed=0): PAINT['skin'](c, col='#97795a', col2='#2e1e18', seed=seed, wr=1.3); c.over(rgb('#1c120c'), sm(.5, .72, c.noise(13, 4, seed + 4)) * .75); c.over(rgb('#7a3428'), sm(.6, .74, c.noise(17, 3, seed + 14)) * .45)
@painter
def chifre(c): k = sm(.30, .0, c.x); c.col(rgb('#2a1c14'), rgb('#d2bb90'), k); c.mul(.6 + .75 * c.streak(20, 7, 3, 2)); c.H += .006 * (np.sin(c.t * 170) * .5 + .5); c.dark(sm(.55, .75, c.noise(20, 3, 6)), .5); blotch(c, 16, .6, 3); c.dark(c.v < .16, .9)
@painter
def tabua(c, col='#9a6430'):
    PAINT['wood'](c, col=col, seed=3, cracks=1.3); r = np.hypot((c.u - .5) * c.w, (c.v - .47) * c.h); c.dark(sm(.055, .02, r), .6); c.mul(1 + .5 * sm(.012, .004, np.abs(r - .05)))   # onde o martelo bate, gasto
    c.over(rgb('#4a1410'), sm(.56, .70, c.noise(12, 4, 31) + .22 * sm(.55, 1, c.v)) * .7); c.rivets([.14, .86], [.10, .24, .9], .012, 1.6)
@painter
def fogo(c): d = np.abs(c.u - .5) * 2; c.col(rgb('#d8380a'), rgb('#ffc04a'), sm(.95, .15, d + c.v * .6)); c.over(V(1, .96, .72), sm(.55, .08, d + np.abs(c.v - .20) * 1.6)); c.mul(sm(1.35, .5, c.v + d * .3) * .7 + .3)
@painter
def brasa(c): n = c.noise((26, 26, 18), 4, 3); c.col(rgb('#120806'), rgb('#ff6a14'), sm(.52, .62, n) + .8 * sm(.55, .95, c.v)); c.over(rgb('#ffd070'), sm(.66, .74, n))
@painter
def corda(c): c.col(rgb('#3c2e1a'), rgb('#a48a58'), (np.sin(c.s * 190 + c.t * 150) * .5 + .5)); c.mul(.55 + .8 * c.noise(30))

# ------------------------------------------------------------------ malha
pR, pL = nrm((.06, -.50, .86)), nrm((.10, -.30, .95)); gR, gL = V(-.385, -.33, .84), V(.385, -.34, .91)
def zigue(z0, amp, n, seed=0, faixa=.03):
    """barra rasgada: puxa os vértices perto de z0 em dentes irregulares"""
    def f(p):
        if p[2] < z0 + faixa: a = math.atan2(p[0], -p[1]); p[2] += amp * (.5 * math.sin(a * n + seed) + .35 * math.sin(a * (n * 1.7) + seed * 2.1) + .5)
        return p
    return f
_cM, _cO, _cE, _cD = eul(3, 3.5, 0), V(0, -.10, 1.34), V(1.12, 1.10, 1.10), V(0, -.015, 0)
def cabeca(p): return _cM @ ((p - _cO) * _cE) + _cO + _cD                       # aumenta e tomba a cabeça, com pivô no pescoço
def desfaz(p): return ((p - _cO - _cD) @ _cM) / _cE + _cO                        # volta ao espaço em que o rosto é pintado
def parts():
    P = []; H = 'head'
    # ---- cabeça
    def amassa(p):
        a = math.atan2(p[0], -(p[1] + .2)); k = 1 + .035 * math.sin(a * 3 + p[2] * 9) + .05 * math.sin(a * 7) * max(0, 1 - abs(p[2] - 1.36) / .07); p[0] *= k; p[1] = (p[1] + .2) * k - .2; return p
    P.append(loft('saco', adensa([((0, -.12, 1.262), .185, .175, (0, 0, 1)), ((0, -.13, 1.325), .112, .108, (0, 0, 1)), ((0, -.165, 1.385), .165, .168, (0, 0, 1)), ((0, -.20, 1.465), .205, .205, (0, 0, 1)), ((.004, -.21, 1.56), .214, .212, (0, 0, 1)), ((.008, -.20, 1.655), .200, .192, (0, 0, 1)), ((.008, -.18, 1.728), .182, .140, (0, 0, 1)), ((.008, -.165, 1.782), .160, .060, (0, 0, 1)), ((.008, -.16, 1.796), 0, 0)], 2, 6), n=18, bone=H, paint='saco', deform=amassa, res=1.6, angle=66))
    P.append(loft('no', [((0, -.13, 1.305), .118, .114, (0, 0, 1)), ((0, -.13, 1.325), .134, .130, (0, 0, 1)), ((0, -.13, 1.345), .120, .116, (0, 0, 1))], n=10, bone=H, paint='corda', res=1.1)); P.append(plate('no_p', [(-.012, 0), (.012, 0), (.016, -.13), (.004, -.16), (-.014, -.12)], .014, at=(-.055, -.262, 1.325), R=eul(6, 9, -12), bone=H, paint='corda'))
    # pontas do saco: uma em pé, outra caída (mola)
    P.append(tubo('ponta.R', [((-.090, -.168, 1.735), .060, .062), ((-.165, -.162, 1.752), .046, .034), ((-.232, -.152, 1.742), .027, .017), ((-.268, -.146, 1.722), 0, 0)], n=6, ini=(0, -1, 0), bone=[H, 'ponta.R', 'ponta.R', 'ponta.R'], paint='saco', rosto=False, angle=75)); P.append(tubo('ponta.L', [((.105, -.168, 1.735), .060, .062), ((.182, -.160, 1.738), .048, .036), ((.236, -.150, 1.690), .030, .020), ((.252, -.145, 1.628), 0, 0)], n=6, ini=(0, -1, 0), bone=[H, 'ponta.L', 'ponta.L', 'ponta.L'], paint='saco', rosto=False, angle=75))
    P.append(eye('olho.R', (-.094, -.399, 1.570), (-.34, -1, .03), .024, H, ('#ffe48a', '#b8500a'), n=8, flat_=.45)); P.append(eye('olho.L', (.084, -.405, 1.543), (.30, -1, .0), .0185, H, ('#ffe48a', '#b8500a'), n=8, flat_=.45))
    # trompa: sai da boca costurada e vira para a esquerda dele
    tr = [(.0, -.36, 1.445), (.018, -.445, 1.412), (.066, -.530, 1.382), (.140, -.590, 1.374), (.222, -.622, 1.402), (.285, -.634, 1.462)]; rr = [.024, .030, .037, .046, .057, .074]
    P.append(tubo('trompa', [(q, r, r) for q, r in zip(tr, rr)] + [((.281, -.633, 1.458), .058, .058, (.063, -.012, .06)), ((.215, -.618, 1.396), .02, .02, (.075, -.025, .035))], n=8, bone='trompa', paint='chifre', res=1.15, angle=62)); P.append(tubo('aro', [((.268, -.632, 1.444), .074, .074), ((.284, -.634, 1.462), .083, .083), ((.290, -.635, 1.470), .075, .075)], n=8, bone='trompa', paint='metal', tint='#8a6a3a', rust=.5)); P.append(tubo('laco', [((.050, -.505, 1.392), .040, .040), ((.066, -.530, 1.383), .046, .046), ((.082, -.546, 1.379), .042, .042)], n=7, bone='trompa', paint='corda'))
    # caretas: o pano da boca suga e estufa com o fôlego, a testa do saco franze, os furos dos olhos apertam
    sa, ol = acha(P, 'saco'), acha(P, 'olho.R', 'olho.L'); tudo = sa + ol; campo(tudo, 'sopro', (.0, -.40, 1.475), (.12, .12, .060), (0, -.046, 0)); campo(tudo, 'franze', (-.005, -.42, 1.625), (.12, .12, .045), (0, -.020, -.030)); campo(sa, 'lab_i', (0, -.38, 1.42), (.09, .12, .04), (0, -.012, -.020))
    for s, k in (('.R', -1), ('.L', 1)):
        campo(tudo, 'sopro', (k * .15, -.32, 1.465), (.07, .11, .070), (k * .036, -.016, 0)); campo(tudo, 'sob_d' + s, (k * .045, -.42, 1.61), (.05, .1, .045), (0, 0, .026)); campo(tudo, 'sob_f' + s, (k * .13, -.39, 1.61), (.05, .1, .045), (0, 0, .026))
        for p in acha(P, 'olho' + s): c = p.v.mean(0); campo(p, 'fecha' + s, c, 9, lambda v, c=c: (0, 0, (c[2] - v[2]) * .88)); campo(p, 'abre' + s, c, 9, lambda v, c=c: tuple((v - c) * V(.35, 0, .35)))
    gira(P, np.array(_cM) @ np.diag(_cE))
    for p in P: p.v = np.array([cabeca(v) for v in p.v])
    # ---- tronco
    def cor(p): k = math.exp(-((p[0] + .07) ** 2 + (p[1] - .27) ** 2 + (p[2] - 1.25) ** 2) / .022); p += V(-.02, .13, .085) * k; return p
    P.append(loft('tronco', [((0, .03, .79), .190, .155), ((0, .045, .91), .186, .152), ((0, .08, 1.04), .220, .180), ((0, .105, 1.16), .258, .215), ((0, .08, 1.275), .258, .215), ((0, -.01, 1.355), .196, .17), ((0, -.10, 1.385), .11, .11)], n=13, bone=['hips', {'hips': .6, 'chest': .4}, 'chest', 'chest', 'chest', 'chest', 'chest'], paint='trapo', col='#7c4c2c', col2='#1c0f0a', seed=2, deform=cor, res=1.15, lv=.95,
        rem=[(.40, .30, .13, .12, 8, '#b09258'), (.62, .52, .15, .11, -14, '#46605a'), (.10, .55, .20, .17, 10, '#a8864c'), (.80, .30, .12, .14, 20, '#8a3a2a')]))
    def ombro(p): cor(p); return zigue(1.10, .075, 7, 1.)(p)
    P.append(weigh(loft('manto', [((0, .075, 1.085), .345, .300, (0, 0, 1)), ((0, .07, 1.20), .335, .290, (0, 0, 1)), ((0, .03, 1.315), .270, .235, (0, 0, 1)), ((0, -.06, 1.395), .155, .150, (0, -.3, 1))], n=16, paint='trapo', col='#7d7a3c', col2='#22200e', lv=1.05, seed=8, trama=250., folds=5, deform=ombro, two=True, res=1.05, rem=[(.22, .45, .13, .11, 12, '#4c4038')]),
        lambda v: (lambda k: {'chest': 1 - k, 'arm.' + ('L' if v[0] > 0 else 'R'): k} if k > .01 else {'chest': 1.})(min(.55, max(0, abs(v[0]) - .17) * 3.4))))
    P.append(grid('capa', [[(x * w + .02, y, z) for x in (-1, -.35, .35, 1)] for w, y, z in ((.17, .405, 1.22), (.19, .405, 1.02), (.18, .37, .84))] + [[(-.17, .345, .70), (-.05, .34, .60), (.075, .34, .73), (.185, .35, .63)]], bone='capa', paint='trapo', col='#6e5a38', seed=12, trama=250., two=True, folds=4)); P[-1].bones = [{'chest': 1.}] * 4 + [{'chest': .4, 'capa': .6}] * 4 + [{'capa': 1.}] * 8
    # ---- saia, trapos soltos, cinto de corda, chocalho
    P.append(weigh(loft('saia', [((0, .035, .455), .285, .245), ((0, .035, .63), .245, .205), ((0, .035, .85), .194, .160)], n=15, paint='trapo', col='#5a3430', col2='#140a0a', lv=.8, seed=16, folds=9, two=True, deform=zigue(.455, .12, 6, 2.), rem=[(.36, .55, .11, .12, -8, '#7a5a3a'), (.72, .6, .12, .1, 10, '#6a3a2c')]), skirt(.86, .25, .92)))
    for n, x, y, w, z1, sd in (('trapoF', -.045, -.178, .075, .36, 21), ('trapoL', .19, .04, .07, .43, 23)): fr = n == 'trapoF'; P.append(grid(n, [[(x - w, y, .83), (x + w, y - .004, .83)], [(x - w * 1.1, y - .03 * fr, .66), (x + w * 1.05, y - .03 * fr, .67)], [(x - w * .9, y - .04 * fr, .50), (x + w * 1.1, y - .04 * fr, .52)], [(x - w * .2, y - .04 * fr, z1), (x + w * .7, y - .04 * fr, z1 + .09)]], bone=n, paint='trapo', lv=1.05, col='#a8401e' if fr else '#6c5a3a', seed=sd, two=True, folds=2))
    P.append(loft('cinto', [((0, .035, .825), .204, .170), ((0, .035, .85), .216, .182), ((0, .035, .875), .204, .170)], n=13, bone='hips', paint='corda', res=1.1))
    P.append(lathe('chocalho', [(.066, 0), (.060, .05), (.046, .115), (.018, .135), (0, .137)], at=(-.205, -.06, .665), n=7, squash=.72, bone='chocalho', paint='metal', tint='#7a6236', rust=.6, dents=2.)); P.append(loft('alca', [((-.205, -.06, .79), .007, .012), ((-.200, -.05, .845), .007, .012)], n=4, bone='chocalho', paint='corda')); P.append(plate('boca_ch', [(math.sin(a) * .06, math.cos(a) * .045) for a in np.linspace(0, 2 * math.pi, 8)[:-1]], 0, at=(-.205, -.06, .667), R=eul(90, 0, 0), bone='chocalho', paint='black'))
    # ---- braços e mãos
    for s, k, g, p_ in (('R', -1, gR, pR), ('L', 1, gL, pL)):
        mao, w = grip(s, g, p_, 'hand.' + s, 'pele', 1.32); P += mao; SH, EL = V(k * .235, .01, 1.285), V(k * .435, .07, 1.035)
        P.append(loft('manga.' + s, [(SH + V(-k * .04, 0, .02), .078, .085), (SH * .55 + EL * .45, .082, .088), (EL + V(0, 0, .012), .080, .082), (EL * .80 + w * .20 + V(0, 0, -.004), .092, .094)], n=9, bone=['arm.' + s, 'arm.' + s, {'arm.' + s: .5, 'fore.' + s: .5}, 'fore.' + s], paint='trapo', col='#7c4c2c', col2='#1c0f0a', lv=.9, seed=30 + k, folds=4, two=True, rem=[(.55, .55, .09, .08, 12, '#40483e')] if k < 0 else [(.45, .3, .09, .1, -8, '#8a6a44')]))
        P.append(loft('braco.' + s, [(EL + V(0, .004, 0), .044, .046), (EL * .62 + w * .38, .048, .050), (EL * .2 + w * .8, .036, .038), (w + V(0, -.004, 0), .040, .040)], n=8, bone='fore.' + s, paint='pele', seed=5 + k)); d = nrm(w - EL)
        P.append(loft('faixa.' + s, [(w - d * .115, .043, .045), (w - d * .09, .054, .056), (w - d * .03, .052, .053), (w - d * .012, .042, .042)], n=8, bone='fore.' + s, paint='cloth', col='#cdbb94', col2='#5a4632', lv=1.3, folds=2, amp=.01))
    # ---- matraca: tábua com martelo solto dos dois lados e pregos tortos
    n_ = nrm(V(0, -.86, -.50)); Rm = np.stack([np.cross(-n_, pR), -n_, pR], 1); o = gR
    P.append(loft('cabo_m', [(o - pR * .17, 0, 0), (o - pR * .165, .026, .026), (o - pR * .12, .019, .019), (o + pR * .22, .021, .021), (o + pR * .62, .018, .018)], n=6, bone='hand.R', paint='wood', col='#5c3f26', res=1.1))
    P.append(plate('tabua', [(-.062, 0), (-.094, .05), (-.112, .24), (-.118, .43), (-.066, .475), (.05, .452), (.108, .47), (.120, .37), (.104, .2), (.090, .05), (.058, .0)], .046, at=tuple(o + pR * .20), R=Rm, bone='hand.R', paint='tabua', res=1.25)); P.append(loft('amarra', [(o + pR * .19, .036, .036), (o + pR * .225, .050, .046), (o + pR * .26, .036, .036)], n=7, bone='hand.R', paint='corda'))
    for j, f in enumerate((1, -1)):
        q = o + n_ * f * .036 + pR * .235; P.append(loft(f'martelo{j}', [(q, .012, .012), (q + pR * .20 + n_ * f * .02, .012, .012)], n=4, bone=f'bate{j}', paint='metal', tint='#4a4440', rust=.7)); a = q + pR * .225 + n_ * f * .024; P.append(loft(f'cabeca_m{j}', [(a - n_ * .040, .028, .028), (a - n_ * .034, .040, .040), (a + n_ * .034, .040, .040), (a + n_ * .040, .028, .028)], n=6, bone=f'bate{j}', paint='wood', col='#4a3018', front=tuple(pR)))
    for j, (h_, sx, a) in enumerate(((.30, 1, 18), (.42, 1, -14), (.56, 1, 8), (.37, -1, -10), (.53, -1, 22))): q = o + pR * (h_ + .02) + Rm[:, 0] * sx * .095; dv = nrm(Rm[:, 0] * sx + pR * math.tan(rad(a)) + n_ * .15 * math.sin(j * 2.2)); P.append(loft(f'prego{j}', [(q, .011, .011), (q + dv * .055, .008, .008), (q + dv * .098, 0, 0)], n=4, bone='hand.R', paint='metal', tint='#6a5a50', rust=.8))
    # ---- tocha
    o = gL; T = o + pL * .30; P.append(loft('cabo_t', [(o - pL * .22, 0, 0), (o - pL * .215, .016, .016), (o + pL * .05, .021, .021), (T, .024, .024)], n=6, bone='hand.L', paint='wood', col='#4c3420')); P.append(loft('estopa', [(T - pL * .02, .030, .030), (T + pL * .02, .056, .056), (T + pL * .075, .050, .050), (T + pL * .11, .060, .060), (T + pL * .145, .052, .052)], n=8, bone='hand.L', paint='trapo', col='#3a2c20', col2='#0c0806', seed=44, folds=3)); P.append(loft('carvao', [(T + pL * .135, .055, .055), (T + pL * .175, .050, .050), (T + pL * .205, .030, .030), (T + pL * .215, 0, 0)], n=8, bone='hand.L', paint='brasa', glow=.85, angle=80, res=1.2))
    lado = nrm(np.cross(pL, V(0, 1, 0))); fr = np.cross(lado, pL)
    for j in range(2): P.append(plate(f'chama{j}', [(0, -.02), (.040, .02), (.050, .062), (.034, .115), (.024, .165), (.004, .235), (-.012, .175), (-.040, .125), (-.047, .062), (-.036, .015)], 0, at=tuple(T + pL * .16), R=np.stack([lado if j == 0 else fr, fr if j == 0 else -lado, pL], 1), bone='chama', paint='fogo', glow=1., two=True))
    # ---- pernas finas, joelhos ossudos, pés descalços e grandes
    for s, k in (('R', -1), ('L', 1)):
        x = k * .115; b, cnl, pe = 'thigh.' + s, 'shin.' + s, 'foot.' + s
        P.append(loft('calca.' + s, [((x * 1.06, -.004, .395), .080, .084), ((x * 1.05, -.01, .47), .072, .076), ((x * 1.03, 0, .62), .082, .088), ((x, .01, .80), .095, .105)], n=9, bone=[cnl, {b: .5, cnl: .5}, b, b], paint='trapo', lv=.75, col='#4a3a30' if k < 0 else '#54432e', seed=50 + k, folds=4, deform=zigue(.395, .05, 5, k), two=True, rem=[(.5, .35, .10, .09, 6 * k, '#7c6240')]))
        P.append(loft('canela.' + s, [((x * 1.06, .022, .075), .040, .044), ((x * 1.06, .02, .17), .037, .042), ((x * 1.06, .022, .30), .052, .060), ((x * 1.05, -.004, .42), .050, .052), ((x * 1.05, -.012, .47), .058, .060), ((x * 1.04, 0, .53), .046, .048)], n=8, bone=[{pe: .5, cnl: .5}, cnl, cnl, cnl, {b: .5, cnl: .5}, b], paint='pele', seed=8 + k))
        if k > 0: P.append(loft('atadura', [((x * 1.06, .02, .125), .046, .050), ((x * 1.06, .02, .15), .053, .057), ((x * 1.06, .022, .235), .060, .068), ((x * 1.06, .022, .255), .052, .060)], n=8, bone=cnl, paint='cloth', col='#a89878', col2='#3a2a20', folds=2, amp=.01))
        X = x * 1.10; P.append(loft('pe.' + s, [((X, .105, .040), 0, 0), ((X, .092, .042), .036, .036, (0, 1, 0)), ((X, .02, .058), .046, .056, (0, 1, 0)), ((X + k * .006, -.07, .046), .054, .044, (0, 1, 0)), ((X + k * .012, -.150, .030), .068, .029, (0, 1, 0)), ((X + k * .012, -.172, .024), .058, .018, (0, 1, 0))], n=8, bone=pe, paint='pele', seed=70 + k, front=(0, 0, 1), res=1.1))
        for j in range(5): xx = X + k * (-.044 + .026 * j); r = (.021, .015, .0145, .0135, .0125)[j]; y0 = -.150 + .008 * j * (j > 1); l = (.075, .070, .060, .050, .040)[j]; P.append(loft(f'artelho{j}.' + s, [((xx, y0, .022), r, r * .9, (0, 1, 0)), ((xx + k * .002 * j, y0 - l * .65, .024), r * 1.06, r, (0, 1, 0)), ((xx + k * .003 * j, y0 - l, .014), 0, 0)], n=5, bone=pe, paint='pele', seed=80 + j, front=(0, 0, 1)))
    return P
WR = {s_: grip(s_, g_, p_, 'x', 'skin', 1.32)[1] for s_, g_, p_ in (('R', gR, pR), ('L', gL, pL))}
def ossos():
    v = lambda a: tuple(float(x) for x in a); hc = lambda p: v(cabeca(V(*p)))
    b = [('root', None, (0, 0, 0), (0, 0, .2)), ('hips', 'root', (0, .035, .82), (0, .04, .94)), ('chest', 'hips', (0, .06, 1.0), (0, .06, 1.2)), ('head', 'chest', (0, -.10, 1.34), (0, -.16, 1.62))]
    for s, k in (('R', -1), ('L', 1)): w = WR[s]; el = V(k * .435, .07, 1.035); b += [('arm.' + s, 'chest', (k * .25, .01, 1.27), v(el)), ('fore.' + s, 'arm.' + s, v(el), v(w)), ('hand.' + s, 'fore.' + s, v(w), v(w + nrm(w - el) * .09))]
    for s, k in (('R', -1), ('L', 1)): x = k * .115; b += [('thigh.' + s, 'hips', (x, .012, .78), (x * 1.04, -.012, .46)), ('shin.' + s, 'thigh.' + s, (x * 1.04, -.012, .46), (x * 1.06, .022, .10)), ('foot.' + s, 'shin.' + s, (x * 1.06, .022, .10), (x * 1.1, -.205, .02))]
    T = gL + pL * .46; q = gR + pR * .235; n_ = nrm(V(0, -.86, -.50))
    return b + [('ponta.R', 'head', hc((-.105, -.165, 1.755)), hc((-.23, -.13, 1.87))), ('ponta.L', 'head', hc((.12, -.165, 1.765)), hc((.245, -.14, 1.70))), ('trompa', 'head', hc((0, -.38, 1.44)), hc((.2, -.6, 1.4))), ('capa', 'chest', (.02, .405, 1.16), (.02, .36, .75)), ('trapoF', 'hips', (-.045, -.178, .83), (-.045, -.21, .45)), ('trapoL', 'hips', (.19, .04, .83), (.19, .04, .45)), ('chocalho', 'hips', (-.20, -.05, .845), (-.205, -.06, .68)),
        ('bate0', 'hand.R', v(q + n_ * .036), v(q + n_ * .05 + pR * .22)), ('bate1', 'hand.R', v(q - n_ * .036), v(q - n_ * .05 + pR * .22)), ('chama', 'hand.L', v(T), v(T + pL * .2))]
bones = ossos(); E = Esq(bones); EIXO = {'R': pR, 'L': pL}

# ------------------------------------------------------------------ animações
AV = {'pancada': [[.14, .40, .30, 180], [.50, .66, .85]], 'reves': [[.30, .44, .35]], 'estocada': [[.10, .34, .25, 180], [.42, .56, 1.0], [.88, 1.0, .7]]}   # iguais ao avanco de cada golpe em web/inimigos/batedor.js
C_ = lambda f, p=0.: S(f, .25 + p)
B = {'hips': (6, 0, -6), 'chest': (8, 0, -8), 'cab': (4, 0, 0), 'mR': (-.44, -.26, .99), 'dR': (.12, -.42, .90), 'cR': (-.8, .5, -.4), 'mL': (.50, -.27, 1.07), 'dL': (.60, -.06, .80), 'cL': (.8, .5, -.4)}; RB = (0, .02, -.075)
PB = {'R': (.0, .11), 'L': (.0, -.11)}; GB = {'R': -14, 'L': 10}                      # guarda: pé esquerdo na frente, direito atrás
def K(b=B, **q): r = {'esp': (0, 0, 0), **b}; r.update(q); return r
W = lambda b=B, **q: K(b, esp=(1, 1, 0), **q)
def pes(R=(), L=(), fim=None):
    """chaves dos pés em volta da guarda; valores somados à posição de guarda"""
    def um(s, l): return [(0, PB[s], GB[s])] + [(k[0], (PB[s][0] + k[1][0], PB[s][1] + k[1][1]), GB[s] + (k[2] if len(k) > 2 else 0), *(k[3:5] if len(k) > 3 else ())) for k in l]
    return {'foot.R': um('R', R), 'foot.L': um('L', L)}
def golpe(ks, R=(), L=(), av=(), atraso=None, polo=(0, -1, 0), solto=None, tremor=None, laco=False):
    f = chaves(ks, laco); at = {'cab': .045, 'dR': .02, 'dL': .02, **(atraso or {})}; f = arrasta(f, {k: v for k, v in at.items() if v}, dur=ks[-1][0] if laco else None)
    if tremor: f = treme(f, *tremor)
    return maos(E, pisa(E, f, pes(R, L), av, polo=polo, solto=solto), EIXO)
def anda_(dur, vel, corpo, **kw): d, l, f, m = anda(E, dur, vel, corpo, **kw); return (d, 1, maos(E, f, EIXO), m)

# ---- parados
CALMO = K(hips=(5, 0, 4), chest=(9, 0, 4), cab=(9, 0, 0), mR=(-.41, -.12, .86), dR=(-.12, -.80, -.58), mL=(.45, -.24, 1.02), dL=(.40, -.26, .88))
def _idle():
    k = chaves([(0, CALMO), (.5, K(CALMO, cab=(8, 2, -4))), (.68, K(CALMO, cab=(2, -6, -30), chest=(7, 0, -2))), (1.35, K(CALMO, cab=(3, -8, -34), chest=(7, 0, -3))), (1.62, K(CALMO, cab=(9, 4, 14), chest=(10, 0, 8))), (2.25, K(CALMO, cab=(12, 5, 20), chest=(11, 0, 9), mL=(.44, -.26, 1.05))),
        (2.36, K(CALMO, cab=(-2, 20, 6), chest=(5, 5, 6), mR=(-.44, -.15, .92), dR=(-.1, -.86, -.42), mL=(.46, -.22, 1.07))), (2.50, K(CALMO, cab=(11, -7, 12), chest=(11, -2, 6))), (2.9, K(CALMO, cab=(10, 1, 6))), (3.6, CALMO)], True); T = 3.6
    def resp(t): b = S(t / 1.8, .05); return {'chest': (2.6 * b, 0, 0), 'cab': (-1.6 * S(t / 1.8, -.05), 0, 1.5 * S(t / T)), 'hips': (0, 1.6 * S(t / T, .1), 2 * S(t / T)), 'mR': (0, 0, .010 * b), 'mL': (0, -.006 * b, .012 * b), 'dR': (.05 * S(t / T, .2), 0, .06 * b)}, (.024 * S(t / T, .1), 0, -.050 + .010 * b)
    f = treme(mais(k, resp), {'cab': .5, 'dL': .012, 'dR': .010}, 1, 9); return maos(E, pisa(E, f, {'foot.R': [(0, (-.01, .03), -16)], 'foot.L': [(0, (.01, -.02), 14)]}), EIXO)
def _sopra():
    a = K(CALMO, cab=(14, 6, 26), chest=(12, 0, 14), hips=(6, 0, 8), mL=(.33, -.36, 1.10), dL=(-.02, -.34, .94))
    ks = [(0, CALMO, (.0, 0, -.05)), (.55, a, (.012, 0, -.065)), (.95, K(a, chest=(0, 0, 12), cab=(4, 8, 26), mL=(.33, -.34, 1.14)), (.012, .02, -.035)), (1.12, K(a, chest=(-3, 0, 12), cab=(1, 8, 26), mL=(.33, -.34, 1.15)), (.012, .025, -.03)), (1.27, K(a, chest=(19, 0, 16), cab=(17, 4, 30), mL=(.34, -.38, 1.13)), (.016, -.03, -.085)), (1.75, K(a, chest=(23, 0, 17), cab=(19, 4, 31), mL=(.34, -.39, 1.11)), (.016, -.04, -.10)),
        (2.05, K(a, chest=(8, 0, 10), cab=(6, 10, 22)), (.01, .0, -.05)), (2.3, K(a, chest=(9, 0, 9), cab=(15, 10, 20)), (.01, 0, -.055)), (2.5, K(a, chest=(8, 0, 8), cab=(5, 8, 16)), (.01, 0, -.05)), (3.2, CALMO, (0, 0, -.05))]
    f = treme(arrasta(chaves(ks), {'cab': .05}), {'cab': .9, 'chest': .7, 'dL': .02}, 1, 13, lambda t: sm(1.2, 1.35, t) * sm(1.85, 1.65, t) + .25); return maos(E, pisa(E, f, {'foot.R': [(0, (-.01, .03), -16)], 'foot.L': [(0, (.01, -.02), 14)]}), EIXO)
def _pronto():
    T = 1.8
    def f(t): b = S(t / T * 2); w = S(t / T); return K(hips=(6 + 1.5 * b, 2 * w, -6 + 3 * w), chest=(9 + 3 * S(t / T * 2, .1), 0, -8 - 4 * w), cab=(4 - 2 * S(t / T * 2, -.05), 5 * S(t / T, -.1), 4 * S(t / T, .3)), mR=(-.44, -.26 - .02 * w, .99 + .022 * S(t / T * 2, -.12)), dR=(.12 + .10 * S(t / T, -.2), -.42, .90), mL=(.50, -.27 + .02 * w, 1.07 + .018 * S(t / T * 2, -.2)), dL=(.60 + .07 * S(t / T, -.25), -.06, .80)), (.022 * w, .02, -.080 + .012 * b)
    return maos(E, pisa(E, treme(f, {'cab': .6, 'dR': .014, 'dL': .014}, 1, 10), pes()), EIXO)

# ---- andar: manca da perna esquerda, cabeça pesada que chega atrasada
def _walk(f): m = max(0, -S(f)); return K(hips=(7, 4 * S(f, .04) + 5 * m, 9 * C_(f)), chest=(11 + 3 * C_(2 * f, -.1), -4 * S(f), -15 * C_(f, -.03)), cab=(5 + 2.5 * C_(2 * f, -.2), 5 * S(f, -.12), 3 * C_(f, -.1)), mR=(-.45, -.25 - .05 * C_(f, -.06), 1.00 + .02 * C_(2 * f, -.2)), dR=(.10, -.40 - .10 * C_(f, -.12), .90), mL=(.50, -.26 + .05 * C_(f, -.06), 1.08 + .015 * C_(2 * f, -.2))), (-.022 * S(f), 0, -.035 - .020 * C_(2 * f, -.06) - .022 * m)
def _corre(f): return K(hips=(15, 5 * S(f), 14 * C_(f)), chest=(16 + 4 * C_(2 * f, -.1), -5 * S(f), -22 * C_(f, -.03)), cab=(4 + 5 * C_(2 * f, -.22), 8 * S(f, -.12), 0), mR=(-.36, -.10 - .05 * C_(f), 1.50 + .05 * C_(2 * f, -.18)), dR=(-.08 + .16 * C_(f, -.15), .22, .92), cR=(-.9, -.1, -.3), mL=(.47, -.32 + .12 * C_(f, -.05), 1.10 + .04 * C_(2 * f, -.2)), dL=(.22, .25, .92)), (-.02 * S(f), -.02, -.05 - .035 * C_(2 * f, -.08))
def _patr(f):       # sacode a matraca duas vezes por passada, a cabeça acompanha
    k = max(0, S(2 * f, .02)) ** 1.5; r = S(6 * f) * (.35 + .65 * k); m = max(0, -S(f)); return K(hips=(5, 4 * S(f, .04) + 5 * m, 7 * C_(f)), chest=(8 + 2 * C_(2 * f, -.1), 3 * k, -9 * C_(f, -.03) + 3), cab=(6 - 5 * k, 5 * S(f, -.12) + 5 * k, -8 * k + 20 * S(f * 1, .1)), mR=(-.40, -.36, 1.17 + .05 * k), dR=(.10 + .42 * r, -.30, .90), cR=(-.9, .3, -.4), mL=(.50, -.26, 1.13 + .012 * C_(2 * f, -.2)), dL=(.45, -.18, .88)), (-.022 * S(f), 0, -.03 - .016 * C_(2 * f, -.06) - .02 * m)
def _lado(s):
    def c(f): return K(hips=(9, 3 * S(2 * f), -5 + 4 * C_(f)), chest=(11, 4 * S(2 * f, -.1), -8 - 5 * C_(f)), cab=(4, 5 * S(2 * f, -.2), 0), mR=(-.44, -.28, 1.01 + .02 * C_(2 * f, -.2)), mL=(.51, -.28, 1.09 + .02 * C_(2 * f, -.25))), (.015 * s * S(2 * f), .02, -.07 - .018 * C_(2 * f, -.05))
    return anda_(.58, 1.15, c, desvio=90 * s, abre=.075, altura=.07, ponta=12, contato=.60, centro={'foot.R': (0, .07), 'foot.L': (0, -.07)})
def _re(f): return K(hips=(5, 3 * S(f), 8 * C_(f)), chest=(4 + 2 * C_(2 * f), 0, -10 * C_(f) - 6), cab=(5, 4 * S(f, -.1), 0), mR=(-.40, -.36, 1.10 + .02 * C_(2 * f, -.2)), dR=(.25, -.35, .90), mL=(.46, -.36, 1.16 + .02 * C_(2 * f, -.2)), dL=(.36, -.45, .82)), (-.02 * S(f), .03, -.05 - .018 * C_(2 * f, -.06))

# ---- golpes
BAIXO = W(hips=(19, 0, 20), chest=(26, 6, 24), cab=(8, 4, 0), mR=(.04, -.86, .68), dR=(.22, -.86, -.42), cR=(-.9, .1, .3), mL=(.56, -.10, .98), dL=(.35, .20, .90))
def _pancada():
    alto = W(hips=(-2, 0, -20), chest=(-14, -6, -26), cab=(-3, 5, 0), mR=(-.46, .22, 1.58), dR=(-.30, .02, .95), cR=(-.9, .1, .1), mL=(.46, -.34, 1.06), dL=(.72, -.16, .70)); topo = W(alto, hips=(-5, 0, -25), chest=(-19, -8, -33), cab=(-5, 7, 0), mR=(-.44, .30, 1.60), dR=(-.42, .42, .80))
    return golpe([(0, K(), RB), (.15, K(hips=(12, 0, 0), chest=(16, 0, 2), cab=(8, 0, 0), mR=(-.42, -.26, .90), dR=(.1, -.62, .78), mL=(.42, -.30, 1.02)), (.012, .0, -.115)), (.42, alto, (-.035, .09, -.045)), (.53, topo, (-.040, .125, -.030)), (.605, W(hips=(8, 0, -4), chest=(8, -2, -4), cab=(2, 3, 0), mR=(-.24, -.62, 1.42), dR=(.02, -.45, .88), cR=(-.9, -.2, -.1), mL=(.46, -.40, 1.12), dL=(.25, -.3, .9)), (-.005, -.03, -.085), 'seco'),
        (.665, W(BAIXO, hips=(14, 0, 14), chest=(20, 4, 16), mR=(-.06, -.88, 1.13), dR=(.05, -.96, .26)), (.020, -.07, -.15)), (.75, BAIXO, (.026, -.10, -.205), 'freia'), (.92, W(BAIXO, chest=(24, 6, 22), mR=(.02, -.85, .72), dR=(.2, -.90, -.34)), (.024, -.09, -.19)), (1.2, K(), RB)],
        L=[(.44, (0, 0)), (.64, (0, -.70)), (.94, (0, -.70)), (1.14, (0, -.55))], R=[(.13, (0, 0)), (.33, (0, .30)), (.72, (0, .30)), (.98, (0, -.55))], av=AV['pancada'], tremor=({'mR': .004, 'cab': .5}, 1, 14, lambda t: sm(.3, .5, t) * sm(.56, .53, t)))
def _reves():
    car = W(hips=(14, 0, 28), chest=(20, 2, 42), cab=(4, 0, 0), mR=(.36, -.60, 1.02), dR=(.90, -.25, .34), cR=(-.7, -.5, .1), mL=(.46, .22, 1.00), dL=(.3, .1, .95))
    return golpe([(0, BAIXO, (.026, -.09, -.19)), (.17, car, (.035, -.02, -.16)), (.31, W(car, hips=(12, 0, 34), chest=(17, 0, 50), mR=(.44, -.46, 1.14), dR=(.78, .06, .60)), (.04, -.02, -.155)), (.41, W(hips=(9, 0, 2), chest=(12, 0, 2), cab=(4, 0, 0), mR=(-.10, -.80, 1.22), dR=(.15, -.97, .18), cR=(-.9, -.1, -.3), mL=(.50, -.16, .98), dL=(.3, -.2, .93)), (.0, -.05, -.14)), (.49, W(hips=(6, 0, -22), chest=(6, 4, -34), cab=(4, 0, 0), mR=(-.66, -.30, 1.18), dR=(-.90, -.42, .22), mL=(.12, -.62, 1.08), dL=(0, -.5, .85)), (-.03, -.07, -.13)),
        (.60, W(hips=(5, 0, -28), chest=(3, 7, -46), cab=(5, 4, -6), mR=(-.62, .06, 1.12), dR=(-.80, .55, .25), mL=(.06, -.62, 1.08), dL=(-.1, -.5, .85)), (-.04, -.06, -.12), 'freia'), (.95, K(), RB)],
        L=[(0, (0, -.12)), (.26, (0, -.12)), (.42, (0, -.45)), (.72, (0, -.45)), (.90, (0, -.35))], R=[(.55, (0, 0)), (.80, (0, -.35))], av=AV['reves'])
def _estocada():
    r1 = W(hips=(13, 0, 14), chest=(12, 0, 26), cab=(3, -4, 0), mL=(.40, .02, .90), dL=(-.06, -.95, .28), cL=(.7, .7, .0), mR=(-.12, -.62, .98), dR=(.35, -.30, .88)); r1b = W(r1, chest=(13, 0, 33), hips=(14, 0, 18), mL=(.38, .10, .89)); t1 = W(hips=(8, 0, -18), chest=(12, 0, -30), cab=(2, 3, 0), mL=(.08, -.84, 1.20), dL=(-.03, -.97, .22), cL=(.8, 0, -.5), mR=(-.44, .02, .92), dR=(-.1, -.70, .70))
    r2 = W(hips=(12, 0, -20), chest=(14, 0, -38), cab=(3, 6, 0), mR=(-.42, .08, .92), dR=(.06, -.97, .22), cR=(-.7, .7, .1), mL=(.06, -.62, 1.02), dL=(-.3, -.35, .88)); t2 = W(hips=(12, 0, 20), chest=(16, 0, 34), cab=(2, -3, 0), mR=(-.06, -.99, 1.16), dR=(.0, -.98, .16), cR=(-.8, 0, -.5), mL=(.50, .04, .92), dL=(.3, -.1, .94))
    return golpe([(0, K(), RB), (.24, r1, (0, .09, -.155)), (.43, r1b, (0, .125, -.175)), (.545, t1, (0, -.07, -.15), 'acel'), (.62, W(t1, chest=(14, 0, -34), mL=(.06, -.87, 1.10)), (0, -.08, -.155), 'freia'), (.80, r2, (0, .0, -.17)), (.88, W(r2, chest=(13, 0, -42), mR=(-.40, .12, .93)), (0, .02, -.175)), (.985, t2, (0, -.10, -.17), 'acel'), (1.07, W(t2, chest=(20, 0, 40), mR=(-.03, -1.03, .99), dR=(.04, -.99, -.10)), (0, -.12, -.19), 'freia'), (1.26, W(t2, hips=(14, 0, 16), chest=(23, 0, 30), cab=(12, 0, 0), mR=(-.10, -.86, .72), dR=(.1, -.88, -.42)), (0, -.10, -.185)), (1.7, K(), RB)],
        L=[(.38, (0, 0)), (.55, (0, -.90)), (1.16, (0, -.95)), (1.42, (0, -1.45))], R=[(.09, (0, 0)), (.28, (0, .25)), (.46, (0, .25)), (.66, (0, -.60)), (.86, (0, -.60)), (1.0, (0, -1.68)), (1.36, (0, -1.68)), (1.62, (0, -1.45))], av=AV['estocada'])
def _trompa():
    enc = K(hips=(12, 0, 0), chest=(20, 0, 0), cab=(20, 0, 0), mR=(-.40, -.30, .92), dR=(.2, -.6, .75), mL=(.38, -.34, .96), dL=(-.1, -.55, .8)); ar = K(hips=(-4, 0, 0), chest=(-13, 0, -3), cab=(-10, 0, -4), mR=(-.52, .06, 1.00), dR=(-.25, -.2, .93), mL=(.52, .06, 1.04), dL=(.25, -.2, .93)); so = K(hips=(-6, 0, 3), chest=(-22, 0, 4), cab=(-40, 4, -12), mR=(-.70, .02, 1.34), dR=(-.55, .1, .82), cR=(-.5, .2, -.9), mL=(.70, .02, 1.36), dL=(.50, .1, .85), cL=(.5, .2, -.9))
    return golpe([(0, K(), RB), (.30, enc, (0, .02, -.13)), (.82, ar, (0, .07, -.030)), (.92, K(ar, chest=(-15, 0, -3), cab=(-13, 0, -4)), (0, .075, -.026)), (1.04, so, (0, .03, -.035)), (1.60, K(so, chest=(-17, 0, -4), cab=(-36, -5, 10), mR=(-.68, -.02, 1.28), mL=(.69, -.02, 1.30)), (0, .02, -.045)), (2.0, K(so, chest=(-9, 0, 2), cab=(-30, 2, 0), mR=(-.64, -.06, 1.18), mL=(.64, -.06, 1.20)), (0, .0, -.06)), (2.2, K(hips=(14, 0, 0), chest=(24, 0, 0), cab=(24, 5, 6), mR=(-.42, -.22, .86), dR=(0, -.8, .3), mL=(.42, -.26, .90), dL=(0, -.7, .65)), (0, -.02, -.13)), (2.6, K(), RB)],
        tremor=({'cab': 1.5, 'chest': 1.1, 'mR': .008, 'mL': .008}, 1, 12, lambda t: sm(1.0, 1.15, t) * sm(2.1, 1.9, t)))

# ---- gestos e reações
def _alerta():
    ar = K(hips=(-3, 0, 4), chest=(-10, 0, 10), cab=(-12, 0, 0), mR=(-.48, -.14, 1.18), dR=(-.2, .1, .95), mL=(.40, -.30, 1.34), dL=(.1, -.1, .97)); ol = K(hips=(8, 0, -14), chest=(12, 0, -24), cab=(3, 14, 0), mL=(.28, -.52, 1.40), dL=(-.05, -.25, .95), mR=(-.46, .0, 1.02), dR=(.0, -.2, .95))
    return golpe([(0, K(CALMO, hips=(5, 0, 0)), (0, 0, -.05)), (.11, ar, (0, .06, -.03)), (.22, K(ar, chest=(-7, 0, 9), cab=(-6, 6, 0)), (0, .065, -.06)), (.55, ol, (0, -.05, -.11)), (.80, K(ol, cab=(2, -10, 0), chest=(13, 0, -26)), (0, -.06, -.115)), (1.3, K(), RB)], L=[(.30, (0, 0)), (.52, (0, -.08)), (1.0, (0, -.08)), (1.25, (0, 0))])
def _ameaca():      # espanta: ergue a matraca, sacode e bate o pé
    al = K(hips=(-2, 0, -12), chest=(-6, -4, -14), cab=(-4, 6, 0), mR=(-.56, -.16, 1.44), dR=(-.42, .06, .90), cR=(-.9, -.2, -.2), mL=(.58, -.06, 1.04), dL=(.75, .05, .66)); f0 = chaves([(0, K(), RB), (.28, al, (-.03, .04, -.05)), (.85, K(al, chest=(-4, -4, -10)), (-.03, .03, -.055)), (1.0, K(hips=(12, 0, 4), chest=(18, 0, 8), cab=(0, 0, 0), mR=(-.38, -.42, 1.16), dR=(.05, -.75, .60), mL=(.50, -.20, 1.10)), (.01, -.06, -.13)), (1.35, K(), RB)])
    def f(t): p, r = f0(t); e = sm(.22, .34, t) * sm(.92, .82, t); p = dict(p); q = S(t * 6.5); p['dR'] = tuple(V(*p['dR']) + V(.55 * q * e, 0, 0)); p['mR'] = tuple(V(*p['mR']) + V(.03 * S(t * 6.5, -.1) * e, 0, 0)); p['cab'] = tuple(V(*p['cab']) + V(0, 6 * S(t * 6.5, -.2) * e, 0)); return p, r
    return maos(E, pisa(E, arrasta(f, {'cab': .04}), pes(L=[(.62, (0, 0)), (.80, (0, -.04), 0, .16), (.90, (0, -.08), 0, 0), (1.1, (0, -.08)), (1.3, (0, 0))])), EIXO)
def _dor(s): return golpe([(0, K(), RB), (.055, K(hips=(-6, 0, 8 * s), chest=(-20, 6 * s, 24 * s), cab=(-20, 12 * s, 20 * s), mR=(-.50, -.36, 1.12), dR=(-.2, -.5, .8), mL=(.48, -.40, 1.18), dL=(.3, -.5, .8)), (.01 * s, .075, -.07)), (.16, K(hips=(4, 0, 6 * s), chest=(4, 4 * s, 14 * s), cab=(12, -6 * s, 8 * s), mR=(-.48, -.20, .96), mL=(.45, -.26, 1.04)), (.01 * s, .09, -.12)), (.42, B, RB)], R=[(.02, (0, 0)), (.14, (0, .10)), (.26, (0, .10)), (.40, (0, 0))])
def _aberto():
    jo = W(hips=(12, 5, -6), chest=(26, 0, 6), cab=(34, 8, 10), mR=(-.40, -.50, .50), dR=(-.12, -.90, -.40), cR=(-.9, .2, .1), mL=(.36, -.36, .60), dL=(.45, -.55, .45), cL=(.9, .3, -.1)); z = -.355; P_ = [(.34, (.0, 0)), (.55, (-.02, .30), 0, .155, 78)]
    return golpe([(0, K(), RB), (.07, K(hips=(-8, 0, 10), chest=(-26, 0, 20), cab=(-30, 8, 10), mR=(-.56, -.24, 1.24), dR=(-.4, .1, .9), mL=(.56, -.24, 1.24), dL=(.4, .1, .9)), (0, .08, -.05)), (.30, K(hips=(4, 6, 4), chest=(2, 8, 2), cab=(10, 16, -10), mR=(-.52, -.10, .92), dR=(-.2, -.5, .5), mL=(.52, -.12, .96), dL=(.3, -.4, .8)), (.02, .14, -.15)), (.56, jo, (0, .06, z)), (.66, W(jo, chest=(33, 0, 7), cab=(42, 4, 8)), (0, .05, z - .012)), (.95, W(jo, chest=(22, 0, 5), cab=(30, -8, -12)), (0, .06, z + .012)), (1.22, W(jo, chest=(30, 0, 6), cab=(24, -4, -4)), (0, .05, z)), (1.42, K(hips=(12, 0, 0), chest=(22, 0, 0), cab=(6, 0, 0)), (0, .04, -.19)), (1.6, K(), RB)],
        R=P_ + [(1.24, (-.02, .30), 0, .155, 78), (1.46, (0, 0), 0, 0, 0)], L=[(.08, (0, 0)), (.24, (.03, .12)), (.40, (.03, .12)), (.54, (.02, -.06)), (1.42, (.02, -.06)), (1.58, (0, 0))], polo=(0, -1, -.35), atraso={'cab': .07})
def _morre():       # cai de joelhos, a trompa ergue um último sopro, tomba para a frente com o rosto de lado
    jo = W(hips=(4, 0, 0), chest=(10, 0, 4), cab=(26, 6, 6), mR=(-.46, .0, .40), dR=(-.25, -.93, -.18), mL=(.46, -.02, .42), dL=(.4, -.85, .1)); z = -.41
    ch = W(hips=(74, 0, 0), chest=(8, 0, 6), cab=(78, -78, 10), mR=(-.52, -1.02, .13), dR=(-.42, -.90, .02), cR=(-.9, .1, .3), mL=(.52, -.62, .11), dL=(.80, -.58, .05), cL=(.9, .3, .3)); J_ = [(.30, (0, 0)), (.60, (0, .28), 0, .155, 78), (1.24, (0, .28), 0, .155, 78), (1.50, (0, .36), 0, -.02, 150)]; J2 = [(.34, (0, 0)), (.60, (0, .50), 0, .155, 78), (1.24, (0, .50), 0, .155, 78), (1.50, (0, .58), 0, -.02, 150)]
    return golpe([(0, K(), RB), (.08, K(hips=(-8, 0, 12), chest=(-26, 0, 24), cab=(-32, 12, 16), mR=(-.54, -.34, 1.20), dR=(-.4, -.4, .8), mL=(.52, -.36, 1.22), dL=(.4, -.4, .8)), (0, .08, -.05)), (.34, K(hips=(6, 0, 6), chest=(8, 0, 10), cab=(6, -4, 4), mR=(-.50, -.10, .92), dR=(-.2, -.8, .0), mL=(.48, -.16, .98), dL=(.3, -.6, .5)), (0, .10, -.19)), (.60, jo, (0, .10, z), 'seco'), (.68, W(jo, chest=(20, 0, 5), cab=(36, 2, 4)), (0, .09, z - .015)), (1.02, W(jo, hips=(-4, 0, 0), chest=(-8, 5, 0), cab=(-24, 8, -4), mR=(-.48, .05, .44), mL=(.48, .04, .46)), (0, .10, z + .02)), (1.20, W(jo, hips=(16, 0, 0), chest=(4, 4, 2), cab=(4, -20, 0)), (0, .02, z)),
        (1.44, ch, (0, -.24, -.615), 'acel'), (1.52, W(ch, hips=(71, 0, 0), chest=(7, 0, 6)), (0, -.25, -.60)), (1.62, ch, (0, -.25, -.618)), (1.9, ch, (0, -.25, -.618))], R=J_, L=J2, polo=(0, -1, -.45), atraso={'cab': .03, 'dR': .05, 'dL': .05})
def _morre2():      # cambaleia para trás, cai em cima da corcunda, balança e fica de lado
    c1 = K(hips=(-62, 0, 0), chest=(-4, 0, 0), cab=(-30, 0, 10), mR=(-.66, -.10, 1.30), dR=(-.7, .1, .6), cR=(-.6, .8, 0), mL=(.66, -.10, 1.32), dL=(.7, .1, .6), cL=(.6, .8, 0), **{'thigh.R': (-50, 0, -8), 'shin.R': (62, 0, 0), 'thigh.L': (-66, 0, 10), 'shin.L': (48, 0, 0), 'foot.R': (20, 0, 0), 'foot.L': (24, 0, 0)}); p0 = {n + s: (0, 0, 0) for n in ('thigh', 'shin', 'foot') for s in ('.R', '.L')}; ch = dict(mR=(-.60, 1.16, .15), dR=(-.80, -.58, .0), cR=(-.7, .3, .4), mL=(.60, 1.30, .09), dL=(.90, .42, .05), cL=(.7, -.3, .4)); fim = W(c1, hips=(-72, 28, 0), chest=(0, 6, -8), cab=(-70, 44, 0), **ch, **{'thigh.R': (-26, 0, -4), 'shin.R': (52, 0, 0), 'thigh.L': (-44, -10, 0), 'shin.L': (74, 0, 0)})
    ks = [(0, K(**p0), RB), (.07, K(hips=(-10, 0, -8), chest=(-26, 0, -16), cab=(-26, -8, -12), mR=(-.58, -.32, 1.20), dR=(-.5, -.2, .8), mL=(.58, -.34, 1.26), dL=(.5, -.2, .8), **p0), (0, .10, -.05)), (.34, K(hips=(-4, 0, 6), chest=(-10, 0, 10), cab=(-4, 6, 8), mR=(-.62, -.12, 1.30), dR=(-.7, .1, .7), mL=(.62, -.20, 1.30), dL=(.6, 0, .8), **p0), (.02, .34, -.10)), (.58, K(hips=(-22, 0, -4), chest=(-14, 0, -6), cab=(-14, 0, 0), mR=(-.62, -.30, 1.46), dR=(-.4, -.1, .9), mL=(.62, -.34, 1.48), dL=(.4, -.1, .9), **p0), (0, .58, -.22)),
        (.84, c1, (0, .74, -.50), 'acel'), (.93, K(c1, hips=(-54, -4, 0), cab=(-16, 0, 6)), (0, .74, -.485)), (1.10, W(c1, hips=(-74, 10, 0), chest=(-2, 4, 0), cab=(-52, 14, 0), **{**ch, 'mR': (-.62, 1.10, .15), 'mL': (.62, 1.22, .10)}), (.01, .75, -.505), 'acel'), (1.18, W(c1, hips=(-73, 13, 0), chest=(-2, 4, 0), cab=(-52, 18, 0), **{**ch, 'mR': (-.60, 1.12, .19), 'mL': (.61, 1.25, .13)}), (.015, .75, -.507)), (1.42, W(fim, hips=(-62, 24, 0)), (.03, .75, -.52)), (1.62, fim, (.05, .75, -.53)), (2.0, fim, (.05, .75, -.53))]
    return golpe(ks, L=[(.08, (0, 0)), (.26, (0, .48)), (.50, (0, .48)), (.70, (0, .44))], R=[(.24, (0, 0)), (.46, (0, .52)), (.70, (0, .50))], solto=lambda t: sm(.68, .84, t), atraso={'cab': .05, 'dR': .05, 'dL': .05})
anims = {'idle': (3.6, 1, _idle()), 'sopra': (3.2, 0, _sopra()), 'pronto': (1.8, 1, _pronto()), 'walk': anda_(.86, 1.75, _walk, contato=.56, abre=.02), 'corre': anda_(.50, 3.8, _corre, contato=.40, altura=.20, ponta=34), 'patrulha': anda_(1.5, .95, _patr, abre=.02), 'lado': _lado(1), 'ladoE': _lado(-1), 're': anda_(.70, 1.2, _re, desvio=180, abre=.03, altura=.08, ponta=14),
    'alerta': (1.3, 0, _alerta()), 'ameaca': (1.35, 0, _ameaca()), 'pancada': (1.2, 0, _pancada()), 'reves': (.95, 0, _reves()), 'estocada': (1.7, 0, _estocada()), 'trompa': (2.6, 0, _trompa()), 'dor': (.42, 0, _dor(1)), 'dorE': (.42, 0, _dor(-1)), 'aberto': (1.6, 0, _aberto()), 'morre': (1.9, 0, _morre()), 'morre2': (2.0, 0, _morre2())}
def alcance(E, nome, t, osso, ponta): p, r = anims[nome][2](t); q = E.ponto(p, r, osso, ponta); print(f'## {nome} t={t}: ponta da arma a {-q[1]:.2f} m à frente, lado {q[0]:+.2f}, altura {q[2]:.2f}', flush=True)
if __name__ == '__main__':
    if os.environ.get('ANIMA'): so_anima('batedor', bones, anims)
    else: build('batedor', parts(), bones, 512, anims=anims); so_anima('batedor', bones, anims)
    if os.environ.get('CONFERE'):
        confere(E, parts(), anims, AV); m, c = gR + pR * .62, gL + pL * .46
        for n, t in (('pancada', .62), ('pancada', .665), ('pancada', .75), ('reves', .41), ('reves', .49), ('estocada', .985)): alcance(E, n, t, 'hand.R', m)
        alcance(E, 'estocada', .545, 'hand.L', c)
