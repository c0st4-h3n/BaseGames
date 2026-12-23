"""Esqueleto (espaco de autoria) e solucionador de pose: tronco por angulos, bracos/pernas por IK, capa simulada."""
import math
from lib import V, Matrix, Quaternion, lerp

J = {  # junta -> (pai, cabeca, cauda)
 'root': (None, V((0, 0, 0)), V((0, 0, .15))),
 'hips': ('root', V((0, 0, .97)), V((0, 0, 1.08))),
 'spine': ('hips', V((0, 0, 1.08)), V((0, 0, 1.22))),
 'chest': ('spine', V((0, 0, 1.22)), V((0, -.02, 1.46))),
 'neck': ('chest', V((0, -.02, 1.46)), V((0, 0, 1.54))),
 'head': ('neck', V((0, 0, 1.54)), V((0, 0, 1.84))),
 'cape_1': ('chest', V((0, -.165, 1.43)), V((0, -.185, 1.0))),
 'cape_2': ('cape_1', V((0, -.185, 1.0)), V((0, -.20, .56))),
}
_arm = V((.68, -.06, -.73)).normalized(); _fore = V((.60, .24, -.77)).normalized()
SH = V((.205, -.015, 1.41)); EL = SH + _arm * .27; WR = EL + _fore * .25
_R = {
 'shoulder_r': ('chest', V((.05, -.01, 1.42)), SH),
 'upper_arm_r': ('shoulder_r', SH, EL),
 'forearm_r': ('upper_arm_r', EL, WR),
 'hand_r': ('forearm_r', WR, WR + _fore * .15),
 'thigh_r': ('hips', V((.105, 0, .95)), V((.13, .02, .53))),
 'shin_r': ('thigh_r', V((.13, .02, .53)), V((.145, -.025, .115))),
 'foot_r': ('shin_r', V((.145, -.025, .115)), V((.165, .14, .02))),
}
mx = lambda v: V((-v.x, v.y, v.z))
for k, (p, a, b) in list(_R.items()):
    J[k] = (p, a, b)
for k, (p, a, b) in list(_R.items()):
    J[k[:-2] + '_l'] = (p[:-2] + '_l' if p.endswith('_r') else p, mx(a), mx(b))
ORDER = ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'cape_1', 'cape_2'] + [f'{b}_{s}' for s in 'rl' for b in
         ('shoulder', 'upper_arm', 'forearm', 'hand', 'thigh', 'shin', 'foot')]

# Base da mao direita em repouso: d = dedos/gume, t = polegar/lamina, p = palma
HD = _fore.copy(); HT = V((0, 1, 0)); HT = (HT - HD * HT.dot(HD)).normalized(); HP = HT.cross(HD).normalized()
HS = 1.18                                   # escala estilizada das maos
GRIP = WR + HD * .088 * HS + HP * .029 * HS # centro da empunhadura

def basis(a, b):
    """Matriz com colunas (a, b ortogonalizado, a x b)."""
    a = V(a).normalized(); b = V(b); b = (b - a * b.dot(a)).normalized(); c = a.cross(b)
    return Matrix((a, b, c)).transposed()
def rmap(a0, b0, a1, b1): return basis(a1, b1) @ basis(a0, b0).transposed()
def eul(yaw=0, pitch=0, roll=0):
    """yaw + = gira p/ esquerda; pitch + = inclina p/ frente; roll + = inclina p/ direita (graus)."""
    r = math.radians
    return Matrix.Rotation(r(yaw), 3, 'Z') @ Matrix.Rotation(-r(pitch), 3, 'X') @ Matrix.Rotation(r(roll), 3, 'Y')

def ik(a, target, l1, l2, pole):
    d = target - a; L = d.length; mxl = (l1 + l2) * .995
    if L > mxl: d = d * (mxl / L); target = a + d; L = mxl
    if L < abs(l1 - l2) + .02: L = abs(l1 - l2) + .02; d = d.normalized() * L; target = a + d
    n = d / L; x = (L * L + l1 * l1 - l2 * l2) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x))
    q = V(pole) - n * V(pole).dot(n); q.normalize()
    return a + n * x + q * h, target

class Pose:
    """Resultado: R[osso] rotacao global delta (repouso = identidade), P[osso] posicao da junta."""
    def __init__(self): self.R = {}; self.P = {}
    def set(self, b, R): self.R[b] = R; return self
    def at(self, b, pt): return self.R[b] @ (V(pt) - J[b][1]) + self.P[b]

DEF = dict(turn=0, hx=0, hy=0, hz=0, hyaw=0, hpitch=0, hroll=0, syaw=0, spitch=0, sroll=0, cyaw=0, cpitch=0, croll=0,
           nyaw=0, npitch=0, nroll=0, look=0,
           rx=.36, ry=.10, rz=.99, rbx=.18, rby=.92, rbz=-.2, lx=-.34, ly=.08, lz=.99, lbx=0.1, lby=1, lbz=-.1,
           rex=.55, rey=-.7, rez=-.35, lex=-.55, ley=-.7, lez=-.35, rws=0, lws=0, lgrip=0, rsh=0, lsh=0,
           frx=.17, fry=-.02, frz=0, frp=0, fryaw=-14, flx=-.15, fly=.10, flz=0, flp=0, flyaw=8, fhips=0,
           c1=8, c2=4, c1r=0, stretch=0)

def solve(c):
    """c: canais de controle (ver DEF). fr*/fl*: tornozelo no chao; frp = calcanhar erguido (graus, +), ponta erguida (-)."""
    c = {**DEF, **c}; P = Pose()
    T = Matrix.Rotation(math.radians(c['turn']), 3, 'Z')
    P.R['root'] = Matrix.Identity(3); P.P['root'] = V((0, 0, 0))
    P.P['hips'] = T @ V((c['hx'], c['hy'], 0)) + V((0, 0, J['hips'][1].z + c['hz']))
    P.R['hips'] = T @ eul(c['hyaw'], c['hpitch'], c['hroll'])
    def fk(b, R):
        par = J[b][0]; P.P[b] = P.at(par, J[b][1]); P.R[b] = R
    fk('spine', P.R['hips'] @ eul(c['syaw'], c['spitch'], c['sroll']))
    fk('chest', P.R['spine'] @ eul(c['cyaw'], c['cpitch'], c['croll']))
    # cabeca: look=1 mantem o olhar na frente do corpo (turn), senao segue o peito
    ch = P.R['chest']; nr = eul(c['nyaw'], c['npitch'], c['nroll'])
    q0 = ch.to_quaternion(); qf = T.to_quaternion()
    if q0.dot(qf) < 0: qf = -qf
    fk('neck', q0.slerp(qf, c['look'] * .45).to_matrix() @ eul(c['nyaw'] * .4, c['npitch'] * .4, c['nroll'] * .4))
    fk('head', q0.slerp(qf, c['look'] * .92).to_matrix() @ nr)
    for s in 'rl':
        sg = 1 if s == 'r' else -1
        S, U, F, H = (f'{b}_{s}' for b in ('shoulder', 'upper_arm', 'forearm', 'hand'))
        tgt = V((c[s + 'x'], c[s + 'y'], c[s + 'z'])); bd = V((c[s + 'bx'], c[s + 'by'], c[s + 'bz'])).normalized()
        ws = c[s + 'ws']
        tc = P.at('chest', tgt); bc = ch @ bd
        if ws > 0: tc = tc.lerp(T @ tgt, ws); bc = bc.lerp(T @ bd, ws).normalized()
        d0 = J[H][2] - J[H][1]; d0 = d0.normalized(); t0 = HT if s == 'r' else mx(HT); p0 = HP if s == 'r' else mx(HP)
        pole = ch @ V((c[s + 'ex'], c[s + 'ey'], c[s + 'ez']))
        if s == 'l' and c['lgrip'] > 0:   # segunda mao no cabo, logo abaixo da direita
            HR = P.R['hand_r']; gp = P.at('hand_r', GRIP); bl = HR @ HT
            dd = HR @ HD; pp = HR @ HP
            g2 = gp - bl * .115
            wl = g2 - dd * .088 * HS + pp * .029 * HS   # mao esquerda: palma do lado oposto
            tc = tc.lerp(wl, c['lgrip']); bc = bc.lerp(bl, c['lgrip']).normalized()
        # clavicula acompanha a elevacao do braco
        rest = J[S][2] - J[S][1]; base = P.at('chest', J[S][1])
        want = (tc - P.at('chest', J[U][1])); lift = (ch.transposed() @ want).normalized()
        ang = max(0, lift.z + .55) * 24 + c[s + 'sh']; fw = lift.y * 16
        SR = ch @ Matrix.Rotation(math.radians(fw * sg), 3, 'Z') @ Matrix.Rotation(math.radians(-ang * sg), 3, 'Y')
        fk(S, SR)
        a = P.at(S, J[U][1]); l1 = (J[U][2] - J[U][1]).length; l2 = (J[F][2] - J[F][1]).length
        el, wr = ik(a, tc, l1, l2, pole)
        n0 = (J[U][2] - J[U][1]).cross(J[F][2] - J[F][1]).normalized()
        n1 = (el - a).cross(wr - el)
        n1 = n1.normalized() if n1.length > 1e-5 else (el - a).cross(pole).normalized() * -1
        UR = rmap(J[U][2] - J[U][1], n0, el - a, n1)
        FR = rmap(J[F][2] - J[F][1], n0, wr - el, n1)
        fd = (wr - el).normalized()
        dd = fd - bc * fd.dot(bc)
        if s == 'l' and c['lgrip'] > 0: dd = dd.lerp(P.R['hand_r'] @ HD, c['lgrip'])
        # punho limitado: se lamina ~ paralela ao antebraco, deita a mao em ate 55 graus
        dd = dd.normalized() if dd.length > .05 else (FR @ d0 - bc * (FR @ d0).dot(bc)).normalized()
        HRt = rmap(d0, t0, dd, bc)
        cosw = (HRt @ d0).dot(fd)
        # meia torcao do antebraco para nao "embrulhar" o punho
        rel = (FR.transposed() @ HRt).to_quaternion(); ax = d0
        tw = 2 * math.atan2(V((rel.x, rel.y, rel.z)).dot(ax), rel.w)
        tw = (tw + math.pi) % (2 * math.pi) - math.pi
        FR = FR @ Matrix.Rotation(tw * .5, 3, ax)
        fk(U, UR); fk(F, FR); fk(H, HRt)
        # pernas
        Th, Sh, Ft = (f'{b}_{s}' for b in ('thigh', 'shin', 'foot')); k = 'f' + s
        yaw = eul(c[k + 'yaw']) ; Rf = T @ yaw @ eul(0, c[k + 'p'], 0)
        ank = V((c[k + 'x'], c[k + 'y'], c[k + 'z']))
        toe0 = J[Ft][2] - J[Ft][1]; up = V((0, 0, J[Ft][1].z))
        pv = c[k + 'p']; heel = V((0, 0, 0))
        # pivota na ponta (calcanhar erguido) ou no calcanhar (ponta erguida)
        piv = V((0, .13, -J[Ft][1].z)) if pv > 0 else V((0, -.05, -J[Ft][1].z))
        ank = ank + up + (yaw @ (piv - eul(0, pv, 0) @ piv))
        ank = T @ ank
        if c['fhips'] > 0:
            ank = ank.lerp(P.at('hips', V((c[k + 'x'], c[k + 'y'], c[k + 'z'])) + up), c['fhips'])
            q = Rf.to_quaternion(); q2 = (P.R['hips'] @ yaw @ eul(0, pv, 0)).to_quaternion()
            if q.dot(q2) < 0: q2 = -q2
            Rf = q.slerp(q2, c['fhips']).to_matrix()
        hip = P.at('hips', J[Th][1]); l1 = (J[Th][2] - J[Th][1]).length; l2 = (J[Sh][2] - J[Sh][1]).length
        kp = (T @ yaw @ V((sg * .12, 1, 0)) + P.R['hips'] @ V((0, 1, 0)) * .6)
        if c['fhips'] > 0: kp = kp.lerp(Rf @ V((sg * .1, 1, .2)), c['fhips'])
        kn, ank = ik(hip, ank, l1, l2, kp)
        n0 = (J[Th][2] - J[Th][1]).cross(J[Sh][2] - J[Sh][1]).normalized(); n1 = (kn - hip).cross(ank - kn)
        n1 = n1.normalized() if n1.length > 1e-5 else (T @ yaw @ V((-1, 0, 0)))
        fk(Th, rmap(J[Th][2] - J[Th][1], n0, kn - hip, n1)); fk(Sh, rmap(J[Sh][2] - J[Sh][1], n0, ank - kn, n1))
        fk(Ft, Rf)
    P.c = c
    return P

def simulate_cape(poses, dt, loop, wind=0.0, warm=6, lift=62):
    """Capa: duas massas (Verlet) presas ao peito; vento sopra para tras; nunca atravessa as costas/pernas."""
    j1, j2 = J['cape_1'], J['cape_2']; l1 = (j1[2] - j1[1]).length; l2 = (j2[2] - j2[1]).length
    n = len(poses); st = None; sub = 6; h = dt / sub
    seq = list(range(n - 1)) * warm + list(range(n)) if loop else [0] * 90 + list(range(n))
    res = [None] * n; prev = poses[0]
    a = poses[0].at('chest', j1[1]); p1 = a + V((0, -.03, -l1)); p2 = p1 + V((0, -.02, -l2)); v1 = V(); v2 = V()
    cmax = math.cos(math.radians(lift)); dn = V((0, 0, -1))
    def clamp(d):   # limita a elevacao da capa em relacao a vertical
        d = d.normalized(); c = d.dot(dn)
        if c >= cmax: return d
        h_ = d - dn * c
        return (h_.normalized() * math.sin(math.radians(lift)) + dn * cmax) if h_.length > 1e-5 else dn
    for step, i in enumerate(seq):
        cur = poses[i]; settle = not loop and step < 90
        for s in range(1, sub + 1):
            k = s / sub
            a = prev.at('chest', j1[1]).lerp(cur.at('chest', j1[1]), k)
            R = prev.R['chest'].to_quaternion().slerp(cur.R['chest'].to_quaternion(), k).to_matrix()
            hp = prev.at('hips', V((0, 0, .97))).lerp(cur.at('hips', V((0, 0, .97))), k)
            Rh = prev.R['hips'].to_quaternion().slerp(cur.R['hips'].to_quaternion(), k).to_matrix()
            back = R @ V((0, -1, 0)); bh = Rh @ V((0, -1, 0))
            o1, o2 = p1.copy(), p2.copy()
            f = V((0, 0, -13)) + back * wind; k1, k2 = (14, 14) if settle else (3.2, 2.4) if loop else (6.5, 5.0)
            v1 = (v1 + f * h) * (1 - k1 * h); v2 = (v2 + f * h) * (1 - k2 * h)
            q1 = p1 + v1 * h; q2 = p2 + v2 * h
            for _ in range(5):
                q1 = a + clamp(q1 - a) * l1
                m = (q1 - a).dot(back)
                if m < .045: q1 += back * (.045 - m)
                m = (q1 - hp).dot(bh)
                if m < .19: q1 += bh * (.19 - m)
                sd = (q1 - a).dot(R @ V((1, 0, 0))); q1 -= (R @ V((1, 0, 0))) * sd * .35
                dd = q2 - q1; q2 = q1 + clamp(dd) * l2
                m = (q2 - hp).dot(bh)
                if m < .20: q2 += bh * (.20 - m)
                if q2.z < .06: q2.z = .06
                if q1.z < .06: q1.z = .06
            v1 = (q1 - o1) / h; v2 = (q2 - o2) / h
            for v in (v1, v2):
                if v.length > 9: v *= 9 / v.length
            p1, p2 = q1, q2
        prev = cur; res[i] = (a.copy(), p1.copy(), p2.copy())
    if loop: res[0] = res[-1]
    for P, (a, q1, q2) in zip(poses, res):
        x = P.R['chest'] @ V((1, 0, 0)); xh = P.R['hips'] @ V((1, 0, 0)); xm = (x + xh).normalized()
        P.P['cape_1'] = P.at('chest', j1[1]); P.R['cape_1'] = rmap(j1[2] - j1[1], V((1, 0, 0)), q1 - a, x)
        P.P['cape_2'] = P.at('cape_1', j2[1]); P.R['cape_2'] = rmap(j2[2] - j2[1], V((1, 0, 0)), q2 - q1, xm)
