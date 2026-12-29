"""Animação por código: curvas que passam pelas poses, atraso de partes, passada e pés firmes com IK, mãos na arma.
Convenção do kit: personagem olha para -Y, z para cima, .R é o lado direito dele (x negativo).
Pose = {osso: (rx, ry, rz) em graus, relativo ao osso pai} ou matriz 3x3. rx > 0 inclina para a frente (tronco, cabeça); em coxas e braços pendurados, rx < 0 leva para a frente.
Uma animação é uma função t (s) -> (pose, raiz) e vira clipe com:  anims = {'nome': (dur, laco, funcao, {metadados})}"""
from kit import *
S = lambda t, p=0.: math.sin(2 * math.pi * (t + p))

# ------------------------------------------------------------------ curvas
EASE = dict(linear=lambda x: x, suave=lambda x: x * x * (3 - 2 * x), acel=lambda x: x ** 2.4, seco=lambda x: x ** 1.35, freia=lambda x: 1 - (1 - x) ** 2.6,
            passa=lambda x: 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, segura=lambda x: 0. if x < 1 else 1.)
def chaves(ks, laco=False):
    """ks = [(t em s, pose, raiz (dx,dy,dz), ease)]; raiz e ease são opcionais. O ease é de como se CHEGA na chave.
    Sem ease, a curva passa pela pose sem parar nela (Hermite), que é o que dá fluidez. Duas chaves iguais seguidas = pose segurada.
    ease: acel (golpe acelerando até o impacto), freia (chega e amortece), passa (passa do ponto e volta), suave, seco, linear."""
    ks = [(k[0], k[1], k[2] if len(k) > 2 and k[2] is not None else (0, 0, 0), k[3] if len(k) > 3 else None) for k in ks]; T = [k[0] for k in ks]; n = len(ks); nomes = sorted(set().union(*[k[1] for k in ks]))
    val = np.array([[*np.concatenate([np.array(k[1].get(b, (0, 0, 0)), float) for b in nomes] or [np.zeros(0)]), *k[2]] for k in ks]); tan = np.zeros_like(val)
    for i in range(n):
        a, b = (i - 1, i + 1) if 0 < i < n - 1 else ((n - 2, 1) if laco else (None, None))
        if a is None: continue
        d0 = (val[i] - val[a]) / max(1e-6, (T[i] - T[a]) if i else T[n - 1] - T[a]); d1 = (val[b] - val[i]) / max(1e-6, (T[b] - T[i]) if i < n - 1 else T[b]); tan[i] = np.where(d0 * d1 <= 0, 0, 2 * d0 * d1 / np.where(np.abs(d0 + d1) < 1e-9, 1, d0 + d1))
    def f(t):
        t = min(max(t, T[0]), T[-1]); i = min(n - 2, max(0, int(np.searchsorted(T, t, 'right')) - 1)); h = max(T[i + 1] - T[i], 1e-6); x = (t - T[i]) / h; e = ks[i + 1][3]
        if e: v = val[i] + (val[i + 1] - val[i]) * EASE[e](x)
        else: x2, x3 = x * x, x ** 3; v = (2 * x3 - 3 * x2 + 1) * val[i] + (x3 - 2 * x2 + x) * h * tan[i] + (-2 * x3 + 3 * x2) * val[i + 1] + (x3 - x2) * h * tan[i + 1]
        return {b: tuple(v[k * 3:k * 3 + 3]) for k, b in enumerate(nomes)}, tuple(v[-3:])
    return f
def soma(*ps):
    """soma poses em graus"""
    r = {}
    for p in ps:
        for b, e in p.items(): r[b] = tuple(np.array(r.get(b, (0, 0, 0)), float) + np.array(e, float))
    return r
def vezes(p, k): return {b: tuple(np.array(e, float) * k) for b, e in p.items()}
def espelha(p):
    """troca .R por .L e inverte ry, rz"""
    return {(b[:-1] + ('L' if b[-1] == 'R' else 'R') if b[-2:] in ('.R', '.L') else b): (e[0], -e[1], -e[2]) for b, e in p.items()}
def mais(f, g):
    """camada: soma a animação g (respiração, tremor) sobre f"""
    def h(t): a, r = f(t); b, s = g(t); return soma(a, b), tuple(np.array(r) + np.array(s))
    return h
def arrasta(f, atrasos, dur=None):
    """partes que chegam depois (cabeça, antebraço, mão, pano): atrasos = {osso: s}. Com dur, a animação é em laço."""
    def h(t):
        p, r = f(t); p = dict(p)
        for b, d in atrasos.items(): u = t - d; p[b] = f(u % dur if dur else max(0., u))[0].get(b, (0, 0, 0))
        return p, r
    return h

# ------------------------------------------------------------------ esqueleto e IK
def _quadro(y, polo): y = y / (np.linalg.norm(y) + 1e-9); z = polo - y * polo.dot(y); z /= np.linalg.norm(z) + 1e-9; return np.stack([np.cross(y, z), y, z], 1)
class Esq:
    """esqueleto para contas: Esq(bones)"""
    def __init__(s, bones): s.b = {n: (p, V(*h), V(*t)) for n, p, h, t in bones}; s.ordem = [b[0] for b in bones]
    def fk(s, pose, raiz=(0, 0, 0)):
        """posição da cabeça e rotação de cada osso no mundo do personagem"""
        P, Rr = {}, {}
        for n in s.ordem:
            p, h, _ = s.b[n]; q = rot3(pose.get(n, (0, 0, 0)))
            if p is None: P[n] = h + (V(*raiz) if n == s.ordem[0] else 0); Rr[n] = q       # só o primeiro osso anda com a raiz, como no jogo
            else: P[n] = P[p] + Rr[p] @ (h - s.b[p][1]); Rr[n] = Rr[p] @ q
        return P, Rr
    def ponto(s, pose, raiz, osso, rep):
        """onde vai parar o ponto rep (posição de repouso) preso ao osso"""
        P, Q = s.fk(pose, raiz); return P[osso] + Q[osso] @ (V(*rep) - s.b[osso][1])
    def ik(s, pose, raiz, a, b, c, alvo, polo=(0, -1, 0), ori=None, polo0=None):
        """dobra a->b para a cabeça de c chegar em alvo. polo: para onde o joelho/cotovelo aponta. ori: rotação de c no mundo (3x3)."""
        P, Q = s.fk(pose, raiz); par = s.b[a][0]; Rp = Q[par] if par else np.eye(3); H = P[a]; h0, k0, f0 = s.b[a][1], s.b[b][1], s.b[c][1]; L1, L2 = np.linalg.norm(k0 - h0), np.linalg.norm(f0 - k0)
        D = V(*alvo) - H; d = np.linalg.norm(D) + 1e-9; u = D / d; d = min(max(d, abs(L1 - L2) + .004), (L1 + L2) * .998); pl = V(*polo); pl = pl - u * pl.dot(u); pl /= np.linalg.norm(pl) + 1e-9
        co = min(1, max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))); K = u * L1 * co + pl * L1 * math.sqrt(1 - co * co); F = u * d; q0 = V(*(polo0 or polo))
        N = np.cross(u, pl); R1 = _quadro(K, np.cross(N, K)) @ _quadro(k0 - h0, q0).T; R2 = _quadro(F - K, np.cross(N, F - K)) @ _quadro(f0 - k0, q0).T;      # pela normal do plano da perna: com pl o osso virava 180 graus quando a perna dobrava demais
        pose[a] = Rp.T @ R1; pose[b] = R1.T @ R2
        if ori is not None: pose[c] = R2.T @ ori
        return pose
PERNAS = (('thigh.R', 'shin.R', 'foot.R', 0.), ('thigh.L', 'shin.L', 'foot.L', .5))
def anda(esq, dur, vel, corpo=None, pernas=PERNAS, contato=.58, altura=.11, polo=(0, -1, 0), abre=0., ponta=26, desvio=0., centro=None):
    """passada sem escorregar: o pé no chão recua na velocidade vel (m/s) e volta pelo ar; no fim do apoio o calcanhar sobe girando sobre a ponta.
    corpo(fase 0..1) -> (pose, raiz) do tronco. pernas = [(coxa, canela, pé, fase, polo opcional)]. desvio: graus (andar de lado: 90 = esquerda dele, -90 = direita).
    centro = {pé: (dx, dy)} desloca o meio da passada. O quadril baixa sozinho o quanto a perna precisar para alcançar o chão; se a passada pedida for maior
    que a perna (vel * dur * contato), o apoio encurta. Devolve o clipe pronto, com vel nos metadados."""
    L = {l[0]: (np.linalg.norm(esq.b[l[1]][1] - esq.b[l[0]][1]) + np.linalg.norm(esq.b[l[2]][1] - esq.b[l[1]][1])) for l in pernas}; contato = min(contato, 1.0 * min(L.values()) / max(1e-6, vel * dur))
    P = vel * dur * contato; ca, sa = math.cos(rad(desvio)), math.sin(rad(desvio)); fr = V(sa, -ca, 0)
    def pe(l, fz):
        c = l[2]; g = (fz + l[3]) % 1; rp = esq.b[c][1]
        if g < contato: x = g / contato; s = .46 - x; z = 0; tip = -ponta * .5 * (1 - min(1, x * 5)) + ponta * 1.25 * max(0, (x - .55) / .45) ** 1.5
        else: x = (g - contato) / (1 - contato); e = x * x * (3 - 2 * x); s = -.54 + e; z = altura * math.sin(math.pi * x) ** .85; tip = ponta * 1.25 * (1 - x) ** 1.5 - ponta * .5 * x ** 3 + ponta * .5 * math.sin(math.pi * x)
        R0 = eul(tip, 0, 0); d = esq.b[c][2] - rp; d = V(0, d[1], d[2]); rola = (d - R0 @ d) if tip > 0 else V(0, 0, 0); cx, cy = (centro or {}).get(c, (0, 0))
        return rp + fr * (s * P) + rola + V(cx + abre * (1 if rp[0] > 0 else -1), cy, z), R0, g < contato
    def base(fz): pose, raiz = corpo(fz) if corpo else ({}, (0, 0, 0)); return dict(pose), raiz
    N = 48; baixa = np.zeros(N)
    for i in range(N):
        pose, raiz = base(i / N); H, _ = esq.fk(pose, raiz)
        for l in pernas:
            alvo, _, chao = pe(l, i / N); r = H[l[0]] - alvo; m = L[l[0]] * .985; falta = r[2] - math.sqrt(max(.0001, m * m - r[0] ** 2 - r[1] ** 2))
            if chao: baixa[i] = max(baixa[i], falta)
    w = 3; mx = np.max([np.roll(baixa, k) for k in range(-w, w + 1)], 0); baixa = np.mean([np.roll(mx, k) for k in range(-w, w + 1)], 0)
    def f(t):
        fz = (t / dur) % 1; pose, raiz = base(fz); u = fz * N; i = int(u) % N; raiz = (raiz[0], raiz[1], raiz[2] - (baixa[i] + (baixa[(i + 1) % N] - baixa[i]) * (u % 1)))
        for l in pernas: alvo, R0, _ = pe(l, fz); esq.ik(pose, raiz, l[0], l[1], l[2], alvo, l[4] if len(l) > 4 else polo, R0)
        return pose, raiz
    f.contato = contato; return (dur, 1, f, dict(v=round(vel, 3)))
def planta(esq, f, pes=None, pernas=PERNAS, arco=.10, polo=(0, -1, 0)):
    """prende os pés no chão enquanto o corpo se mexe. pes = {'foot.R': [(t, (dx, dy), giro em graus, levanta?)]} com deslocamentos do repouso;
    entre duas chaves diferentes o pé dá um passo em arco. Pé sem chaves fica parado no repouso."""
    def h(t):
        pose, raiz = f(t); pose = dict(pose)
        for L in pernas:
            a, b, c = L[:3]; ks = (pes or {}).get(c, [(0, (0, 0), 0)]); i = max(0, sum(1 for k in ks if k[0] <= t) - 1); k0 = ks[i]; k1 = ks[min(i + 1, len(ks) - 1)]; w = 0 if k1 is k0 else (t - k0[0]) / max(1e-6, k1[0] - k0[0]); w = min(1, max(0, w)); e = w * w * (3 - 2 * w)
            d = V(*k0[1]) * (1 - e) + V(*k1[1]) * e; g = k0[2] * (1 - e) + k1[2] * e; mov = np.linalg.norm(V(*k1[1]) - V(*k0[1])); z = min(arco, mov * .5) * math.sin(math.pi * w); dz = (k0[3] if len(k0) > 3 else 0) * (1 - e) + (k1[3] if len(k1) > 3 else 0) * e
            esq.ik(pose, raiz, a, b, c, esq.b[c][1] + V(d[0], d[1], z + dz), L[4] if len(L) > 4 else polo, eul(18 * math.sin(math.pi * w) * (mov > .02), 0, g))
        return pose, raiz
    return h
def segura(esq, f, osso='hand.R', lado='L', ponto=None, polo=(.6, .5, -.6), solta=None, cabo=None):
    """a outra mão acompanha a arma presa em `osso`. ponto: onde ela pega, na posição de repouso (padrão: a própria mão em repouso).
    cabo=(p0, p1): dois pontos do cabo em repouso; se a pegada ficar longe demais, a mão escorrega pelo cabo até onde alcança (use sempre em lanças e forcados).
    solta(t) -> 0..1 larga a arma e deixa a animação original do braço."""
    a, b, c = f'arm.{lado}', f'fore.{lado}', f'hand.{lado}'; pt = V(*(ponto if ponto is not None else esq.b[c][1]))
    def h(t):
        pose, raiz = f(t); pose = dict(pose); w = solta(t) if solta else 0.
        if w > .99: return pose, raiz
        o = {k: pose.get(k, (0, 0, 0)) for k in (a, b, c)}; P, Q = esq.fk(pose, raiz); no = lambda p: P[osso] + Q[osso] @ (V(*p) - esq.b[osso][1]); alvo = no(pt)
        if cabo:
            L = (np.linalg.norm(esq.b[b][1] - esq.b[a][1]) + np.linalg.norm(esq.b[c][1] - esq.b[b][1])) * .97
            if np.linalg.norm(alvo - P[a]) > L: c0, c1 = no(cabo[0]), no(cabo[1]); op = [c0 + (c1 - c0) * k / 40 for k in range(41)]; bons = [o_ for o_ in op if np.linalg.norm(o_ - P[a]) <= L]; alvo = min(bons, key=lambda o_: np.linalg.norm(o_ - alvo)) if bons else min(op, key=lambda o_: np.linalg.norm(o_ - P[a]))
        esq.ik(pose, raiz, a, b, c, alvo, polo, Q[osso], polo0=(0, 1, 0))
        if w > .01:
            for k in o: q0 = Matrix(rot3(pose[k]).tolist()).to_quaternion(); q1 = Matrix(rot3(o[k]).tolist()).to_quaternion(); pose[k] = np.array(q0.slerp(q1, w).to_matrix())
        return pose, raiz
    return h
