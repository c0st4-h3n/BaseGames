"""mob_treant — O Suplicante (elite): vulto curvado feito de braços e mãos em prece; vão negro no lugar do rosto, coroa de espinhos de ouro."""
from nkit import *
m = Model('mob_treant', 13); m.ao_dist = .55; m.ao_strength = .8; m.grad = (0., 3.6, .62, 1.12); m.edge = .28; m.gain = 1.1; m.rim = ('#ffe2b4', .38); R = m.rng; B = m.bone
SD = (('l', 1), ('r', -1)); sx = lambda p, x: V((p[0] * x, p[1], p[2]))
B('root', (0, 0, 0), (0, 0, .4)); B('hips', (0, .15, 1.15), (0, .18, 1.65), 'root'); B('spine', (0, .18, 1.65), (0, .20, 2.25), 'hips'); B('chest', (0, .20, 2.25), (0, -.02, 2.85), 'spine'); B('head', (0, -.08, 2.90), (0, -.30, 3.45), 'chest'); B('crown', (0, -.24, 3.42), (0, -.24, 3.7), 'head')
SH, EL, WR = (.44, .02, 2.72), (.88, .08, 1.86), (.98, -.28, 1.05)
for s, x in SD: B('arm_' + s, sx(SH, x), sx(EL, x), 'chest'); B('fore_' + s, sx(EL, x), sx(WR, x), 'arm_' + s); h = sx(WR, x) + V((0, -.06, -.28)); B('hand_' + s, sx(WR, x), h, 'fore_' + s); B('fing_' + s, h, h + V((0, -.09, -.42)), 'hand_' + s)
m.glows = [((0, -.62, 2.75), '#ff2a1c', .5, .35), ((0, -.24, 3.55), '#ffb040', .42, .35)]
def fl(d0=.0, d1=.0):  # pele: raiz escura -> mão pálida
    f = flesh(0)
    return lambda p, u, n: mix(f(p, .2, n), '#241a1c', lerp(d0, d1, u))
def arm(pts, rs, w, sides=4, d=(.75, .05), **kw): m.loft([(V(p), r, r) for p, r in zip(pts, rs)], w, fl(*d), sides=sides, cap0=False, cap1=False, **kw)
# --- tronco: obsidiana costelada, cortada por braços que a abraçam
m.loft([((0, .15, 1.10), .34, .30), ((0, .18, 1.55), .27, .24), ((0, .24, 1.95), .25, .22), ((0, .22, 2.35), .34, .27), ((0, .10, 2.70), .40, .25), ((0, -.04, 2.92), .20, .18), ((0, -.14, 3.05), .13, .13)], ['hips', 'spine', 'chest', 'head'], cloth, sides=8, up=(0, -1, 0), cap0=False, noise_amp=.08)
# saia/manto ajoelhado
m.loft([((0, .16, 1.62), .29, .26), ((0, .17, 1.15), .46, .42), ((0, .16, .60), .62, .60), ((0, .14, .18), .80, .80), ((0, .14, .02), .92, .90)], lambda p: {'hips': clamp((p.z - .15) / .9), 'root': 1 - clamp((p.z - .15) / .9)}, cloth, sides=8, up=(0, -1, 0), cap0=False, cap1=False, noise_amp=.10, jit=.12, prof=[1.08, .88, 1.08, .88, 1.08, .88, 1.08, .88])
drape(m, [(-.15, -.14, 1.95), (0, -.17, 1.92), (.15, -.14, 1.95)], [(-.24, -.86, .10), (-.02, -.96, .03), (.20, -.86, .12)], lambda p: {'hips': clamp((p.z - .15) / .9), 'root': 1 - clamp((p.z - .15) / .9)}, red, th=.03, trim=C(AU1))
ring(m, (0, .21, 1.76), (0, 0, 1), .27, .030, 'spine', gold, n=8, sides=3, up=(0, -1, 0), ty=.035)
# braços que abraçam o tronco
for x, z0, z1, yy in ((1, 2.60, 2.22, 0), (-1, 2.36, 1.92, .02)):
    p = [(x * .22, .46, z0), (x * .46, .20, (z0 + z1) / 2 + .02), (x * .30, -.12, z1 + .02), (x * .10, -.13 + yy, z1)]; w = 'chest' if z1 > 2.1 else 'spine'; arm(p, (.085, .075, .056, .048), w, sides=3, d=(.7, .1)); hand(m, V(p[3]), (-x, .10, .05), (0, 1, 0), .30, w, th=x, curl=(.12, .25), spread=.18, lod=0, col=fl(.05, .0), thumb=(.8, .1))
# --- cabeça: capuz ogival, vão negro, dedos que o abrem
H = V((0, -.26, 3.22)); hd = lambda p, u, n: mix('#212024', '#5a5658', .4 + .5 * n.z + .4 * n3(p, 3))
pr = lambda k: [1.0, 1.0, .92, .8, .72, .8, .92, 1.0]
m.loft([(H + V((0, .30, -.22)), .16, .20), (H + V((0, .22, .02)), .25, .32), (H + V((0, .04, .03)), .27, .36), (H + V((0, -.12, .0)), .225, .33), (H + V((0, -.17, -.01)), .165, .265)], 'head', hd, sides=8, up=(0, 0, 1), cap0=True, cap1=False, prof=[1.22, .92, 1, .92, .95, .92, 1, .92])
m.loft([(H + V((0, -.17, -.01)), .165, .265), (H + V((0, .06, -.01)), .14, .22), (H + V((0, .16, 0)), 0, 0)], 'head', lambda p, u, n: mix('#2a0608', '#020101', clamp(u * 3)), sides=8, up=(0, 0, 1), cap0=False, mat='mat_vc~', prof=[1.22, .92, 1, .92, .95, .92, 1, .92])
for x in (1, -1):  # mãos agarradas à borda do capuz
    a = H + V((x * .30, .06, .02)); arm([(x * .20, .22, 2.86), (x * .37, .16, 3.04), a], (.06, .055, .042), ['chest', 'head'], d=(.7, .05)); hand(m, a, (-x * .42, -.85, .25), (-x, .35, 0), .27, 'head', th=x if 0 else -x, curl=(.25, .75), spread=.20, lod=0, col=fl(.05, .0), thumb=None)
# --- coroa de espinhos: ouro trançado e aro aceso
c = V((0, -.17, 3.46)); ax = V((0, -.22, 1)); ring(m, c, ax, .25, .020, 'crown', gold, n=12, sides=3, up=(0, -1, 0), wob=.07, ty=.022); ring(m, c + V((0, 0, .055)), ax, .262, .016, 'crown', gold, n=12, sides=3, up=(0, -1, 0), wob=-.08); ring(m, c + V((0, 0, .025)), ax, .285, .010, 'crown', gglow, n=12, sides=3, mat='mat_glow', up=(0, -1, 0))
f = frame(c, ax, (0, -1, 0))
for i in range(10): a = 2 * math.pi * i / 10; d = f.x * math.sin(a) + f.y * math.cos(a); m.spike(c + d * .25 + V((0, 0, .03)), d * (.75 if i % 2 else .30) + V((0, 0, .5 if i % 2 else 1)), (.30, .15)[i % 2] * (1.25 if i == 0 else 1), .045, .030, 'crown', gold, mat='mat_metal', side=d.cross(V((0, 0, 1))))
# --- leque de braços às costas: mandorla de mãos
FAN = []
for i, (a, L, tw) in enumerate(((13, 1.00, 0), (-13, 1.00, 0), (47, 1.12, .3), (-47, 1.08, .3), (80, 1.0, .5), (-80, 1.06, .5))):
    x = 1 if a > 0 else -1; r = math.radians(a); o = V((x * .20, .32, 2.62)); d = V((math.sin(r), .10, math.cos(r))); side = V((math.cos(r), 0, -math.sin(r))) * x; e = o + d * L * .52 + side * .16 + V((0, .10, 0)); w = o + d * L * (1.02 if i > 1 else .98) - side * (.02 if i > 1 else .16); fd = (d - side * (.35 if i > 1 else .0) + V((0, -.25, 0))).normalized() if i > 1 else V((-x * .04, -.05, 1)); b = B(f'fan{i}', o, e, 'chest'); b2 = B(f'fanh{i}', e, w, b); FAN.append((b, b2, a, x))
    arm([o, o.lerp(e, .55), e, e.lerp(w, .5), w], (.09, .075, .07, .055, .045), [b, b2], sides=3, d=(.85, .12)); hand(m, w, fd, (-x, 0, 0) if i < 2 else (-side.x * .3, -1, -side.z * .3), .40, b2, th=-x if i > 1 else -x, curl=(.05, .10) if i < 2 else (.18, .32), spread=.05 if i < 2 else .22, lod=0, col=fl(.05, .0), thumb=None if i < 2 else (.8, .3))
# --- braços-pernas: brotam do manto e rastejam
LEG = []
for i, (a, r, k) in enumerate(((24, 1.12, .92), (88, 1.10, 1.0), (146, 1.12, .92))):
    for s, x in SD:
        t = math.radians(a); d = V((math.sin(t) * x, -math.cos(t), 0)); o = V((0, .14, .78)) + d * .42; w = V((0, .14, .13)) + d * r; e = o.lerp(w, .42) + V((0, 0, .46 * k)); n = f'{i}{s}'; B('leg' + n, o, e, 'hips'); B('lgf' + n, e, w, 'leg' + n); B('lgh' + n, w, w + d * .3, 'lgf' + n); LEG.append((n, i, x, d, o, e, w))
        arm([o - d * .08, o.lerp(e, .5), e, e.lerp(w, .45), w], (.095, .078, .074, .056, .046), ['leg' + n, 'lgf' + n], d=(.8, .15)); hand(m, w, d + V((0, 0, -.20)), (0, 0, -1), .46, 'lgh' + n, th=-x, curl=(-.02, .22), spread=.26, lod=0, col=fl(.12, .0), thumb=(.9, .15))
# --- os dois grandes braços
for s, x in SD:
    S_, E, W_ = sx(SH, x), sx(EL, x), sx(WR, x)
    arm([S_ + V((-x * .16, .04, .04)), S_ + V((x * .02, 0, -.04)), S_.lerp(E, .5), E + V((0, .02, .04)), E.lerp(W_, .18), E.lerp(W_, .65), W_], (.13, .140, .095, .088, .098, .066, .056), ['chest', 'arm_' + s, 'fore_' + s], sides=5, d=(.55, .0))
    m.spike(E + V((0, .06, 0)), (x * .2, 1, .3), .20, .08, .05, 'fore_' + s, gold, mat='mat_metal', side=(1, 0, 0)); ring(m, W_ + V((0, 0, .03)), E - W_, .070, .022, 'fore_' + s, gold, n=7, sides=3, up=(0, -1, 0), ty=.03); ring(m, S_.lerp(E, .42), E - S_, .115, .020, 'arm_' + s, gold, n=7, sides=3, up=(0, -1, 0), ty=.03)
    fd = V((0, -.21, -1)); hand(m, W_, fd, (-x, 0, 0), .86, 'hand_' + s, th=x if 0 else -x * 1, curl=(.06, .10), spread=.10, sides=4, lod=1, col=fl(.0, .0), wf='fing_' + s, nail=gold, thumb=(.55, .15))
    f = frame(W_, (-x, 0, 0), -fd * -1); q = f(0, .19, .052 + .012); g0 = frame(q, (-x, 0, 0), fd); m.hull([g0(0, .075, .012), g0(.035, 0, .012), g0(0, -.075, .012), g0(-.035, 0, .012), g0(0, 0, .035)], 'hand_' + s, bglow, 'mat_glow', dissolve=0)

# ================= animação
def legs(P, fn=lambda n, i, x: (0, 0, 0, 0), lift=0.):
    for n, i, x, d, o, e, w in LEG:
        dx, dy, dz, pt = fn(n, i, x); k = max(0, math.sin(math.radians(pt))) * .30; T = w + V((dx, dy, dz + k)); P.ik('leg' + n, 'lgf' + n, T, d * .5 + V((0, 0, 1)), d * .5 + V((0, 0, 1))); ax = V((0, 0, 1)).cross(d); P.q['lgh' + n] = (P.G('lgf' + n).to_3x3().normalized().transposed() @ Matrix.Rotation(math.radians(pt), 3, ax)).to_quaternion()
def pray(P, k=1., spread=0., up=0., t=0.):
    """leva as duas grandes mãos à posição de prece diante do vão, com peso k."""
    if k <= 0: return
    for s, x in SD:
        bs = ['arm_' + s, 'fore_' + s, 'hand_' + s, 'fing_' + s]; q0 = [(P.q[b] if b in P.q else euler((0, 0, 0)).to_quaternion()).copy() for b in bs]; c = P.G('chest') @ V((x * (.062 + spread), -.98, 2.20 + up)); c.x = c.x * 1.
        P.ik(bs[0], bs[1], c, (x * 1.0, .25, -.55), (x * .1, 1, 0)); P.q[bs[2]] = (P.G(bs[1]).to_3x3().normalized().transposed() @ P.G('chest').to_3x3().normalized() @ euler((-146, 0, 0))).to_quaternion(); P.q[bs[3]] = euler((0, -x * 1.5, 0)).to_quaternion()
        for b, q in zip(bs, q0): P.q[b] = q.slerp(P.q[b], k)
def fan(P, op=0., curl=0., t=0., T=1., amp=0., drop=0.):
    for i, (b, b2, a, x) in enumerate(FAN): P.rot(b, y=op * (a / 80) * 22 + amp * 2.5 * S(t, T, i * .17), x=drop * 40 + amp * 2 * S(t, T, i * .13 + .2)); P.rot(b2, x=curl + amp * 4 * S(t, T, i * .17 - .15), y=-op * x * 10 + amp * 3 * S(t, T, i * .21))
POSE = {'hips@': (0, 0, -.02), 'spine': (4, 0, 0), 'chest': (6, 0, 0), 'head': (6, 0, 0), 'arm_l': (-12, 0, 0), 'arm_r': (-10, 0, 0), 'fore_l': (-14, 0, 0), 'fore_r': (-16, 0, 0), 'fing_l': (0, 0, 0), 'fing_r': (0, 0, 0)}
def idle(P, t):
    T = 3.6; b = S(t, T); P.apply(POSE); P.apply({'hips@': (0, 0, .02 * b), 'hips': (0, 1.5 * S(t, T, .1), 0), 'spine': (1.8 * b, -1.8 * S(t, T, .05), 0), 'chest': (2.2 * S(t, T, -.08), 0, 2 * S(t, T, .15)), 'chest*': (1 + .014 * b, 1, 1 + .015 * b), 'head': (4 * S(t, T, -.15), 7 * S(t, T, .02), 5 * S(t, T, .2)), 'crown': (0, 0, 0), 'crown@': (0, 0, .015 * S(t, T, .3))})
    e = math.exp(-((t - 2.3) / .10) ** 2); P.rot('head', y=-9 * e)
    pray(P, 1., .008 + .008 * b, .03 * S(t, T, -.1)); fan(P, .25 * S(t, T, -.1), 0, t, T, 1.); legs(P, lambda n, i, x: (0, 0, 0, 0))
def gait(ph, stride, lift, st):
    ph %= 1
    if ph < st: k = ph / st; return (0, lerp(-stride / 2, stride / 2, k), 0, 0 if k < .7 else 26 * ((k - .7) / .3) ** 2)
    k = (ph - st) / (1 - st); return (0, lerp(stride / 2, -stride / 2, sm(k)), lift * math.sin(math.pi * k ** .8), lerp(26, -8, sm(k * 1.2)) if k < .8 else lerp(-8, 0, (k - .8) / .2))
def walk(P, t):
    T = 1.4; p = t / T; P.apply(POSE); P.apply({'hips@': (.05 * S(t, T, .02), 0, .01 + .04 * S(t, T, .10, 2)), 'hips': (4, 4 * S(t, T, .02), 5 * S(t, T, .22)), 'spine': (4 + 2 * S(t, T, 0, 2), -5 * S(t, T, .0), -4 * S(t, T, .2)), 'chest': (2 * S(t, T, -.05, 2), -3 * S(t, T, -.03), -5 * S(t, T, .18)), 'head': (2 + 3 * S(t, T, -.12, 2), 6 * S(t, T, -.05), 5 * S(t, T, .18))})
    pray(P, 1., .01, .04 * S(t, T, -.1, 2)); fan(P, .3 * S(t, T, 0, 2), 4, t, T, 1.4); legs(P, lambda n, i, x: gait(p + (0 if (i % 2) ^ (x > 0) else .5) + .05 * i, .56, .20, .56))
def attack(P, t):  # quebra a prece: a mão esquerda sobe com o estigma aceso e desaba
    k = keys(t, [(0, dict(POSE, **{'#p': (1, 0), '#f': (0, 0)})), (.10, {'#p': (.9, 0)}, 'io'),
        (.33, {'hips@': (-.06, .12, .06), 'hips': (-5, -4, 16), 'spine': (-10, -5, 12), 'chest': (-13, -7, 18), 'head': (0, 8, -26), 'arm_l': (-140, -14, 0), 'fore_l': (-26, 0, 0), 'hand_l': (14, 0, -50), 'fing_l': (-16, 0, 0), 'arm_r': (4, 22, 0), 'fore_r': (-46, 0, 0), 'hand_r': (0, 0, 0), '#p': (0, 0), '#f': (.8, 0)}, 'out'), (.42, {'spine': (-12, -6, 14), 'chest': (-16, -8, 21), 'arm_l': (-148, -14, 0)}, 'lin'),
        (.55, {'hips@': (.04, -.22, -.18), 'hips': (12, 4, -12), 'spine': (24, 4, -10), 'chest': (32, 6, -20), 'head': (-30, 0, 18), 'arm_l': (-99, 4, 0), 'fore_l': (-8, 0, 0), 'hand_l': (4, 0, -80), 'fing_l': (0, 0, 0), 'arm_r': (34, 30, 0), 'fore_r': (-30, 0, 0), '#f': (-.5, 0), 'crown@': (0, 0, .06)}, 'hard'),
        (.64, {'hips@': (.04, -.22, -.19), 'spine': (27, 4, -11), 'arm_l': (-100, 4, 0), 'crown@': (0, 0, 0)}, 'out'), (.78, {'arm_l': (-99, 2, 0), '#p': (0, 0), '#f': (-.4, 0)}), (1.2, dict(POSE, **{'hips': (0, 0, 0), 'hand_l': (0, 0, 0), 'hand_r': (0, 0, 0), '#p': (1, 0), '#f': (0, 0)}))]); P.apply(k); legs(P)
    if k['#p'][0] < .5: P.clear('arm_l', ['hand_l', 'fing_l'], .02)
    pray(P, sm(k['#p'][0]), .012); fan(P, k['#f'][0], -18 * k['#f'][0], t, 1.2, .5)
def special(P, t):  # todos os braços se abrem ao céu; as duas mãos descem no fim
    k = keys(t, [(0, dict(POSE, **{'#p': (1, 0), '#f': (0, 0)})), (.30, {'hips@': (0, .02, -.14), 'spine': (18, 0, 0), 'chest': (16, 0, 0), 'head': (18, 0, 0), '#p': (1, 0), '#f': (-.9, 0)}),
        (.85, {'hips@': (0, .14, .10), 'hips': (-8, 0, 0), 'spine': (-14, 0, 0), 'chest': (-20, 0, 0), 'head': (-22, 0, 0), 'arm_l': (-134, -20, 0), 'arm_r': (-137, 20, 0), 'fore_l': (-24, 0, 0), 'fore_r': (-24, 0, 0), 'hand_l': (10, 0, -60), 'hand_r': (10, 0, 60), 'fing_l': (-12, 0, 0), 'fing_r': (-12, 0, 0), '#p': (0, 0), '#f': (1.2, 0), 'crown@': (0, 0, .12)}, 'io'), (1.28, {'hips@': (0, .17, .13), 'spine': (-17, 0, 0), 'chest': (-24, 0, 0), 'head': (-26, 0, 0), 'arm_l': (-143, -18, 0), 'arm_r': (-145, 18, 0), '#f': (1.4, 0), 'crown@': (0, 0, .16)}, 'lin'),
        (1.46, {'hips@': (0, -.28, -.24), 'hips': (16, 0, 0), 'spine': (30, 0, 0), 'chest': (32, 0, 0), 'head': (-40, 0, 0), 'arm_l': (-118, 8, 0), 'arm_r': (-120, -8, 0), 'fore_l': (-8, 0, 0), 'fore_r': (-8, 0, 0), 'hand_l': (4, 0, -80), 'hand_r': (4, 0, 80), 'fing_l': (0, 0, 0), 'fing_r': (0, 0, 0), '#f': (-.6, 0), 'crown@': (0, 0, .03)}, 'hard'), (1.5, {'hips@': (0, -.29, -.27), 'chest': (34, 0, 0)}, 'out')]); P.apply(k)
    q = sm((t - .5) / .4) * (t < 1.3); P.apply({'spine': (0, 0, 1.6 * math.sin(t * 74) * q), 'arm_l': (2.4 * math.sin(t * 67) * q, 0, 0), 'arm_r': (2.4 * math.sin(t * 71 + 1) * q, 0, 0)}); legs(P)
    if t > 1.3: P.clear('arm_l', ['hand_l', 'fing_l'], .02); P.clear('arm_r', ['hand_r', 'fing_r'], .02)
    pray(P, sm(k['#p'][0]), .010); fan(P, k['#f'][0], -22 * max(0, k['#f'][0]), t, .25, 1.6 * q)
def hit(P, t):
    k = keys(t, [(0, dict(POSE, **{'#s': (0, 0)})), (.08, {'hips@': (0, .09, -.03), 'spine': (-8, 0, 6), 'chest': (-10, 5, 12), 'head': (-24, -12, 14), 'crown': (-14, 8, 0), 'crown@': (0, .03, .08), '#s': (1, 0)}, 'out'), (.4, dict(POSE, **{'crown': (0, 0, 0), 'crown@': (0, 0, 0), '#s': (0, 0)}))]); P.apply(k); q = k['#s'][0]; legs(P); pray(P, 1., .012 + .13 * q, .05 * q); fan(P, .9 * q, -30 * q)
def death(P, t):  # a prece se rompe, os braços caem um a um, o manto desaba para a frente e a coroa rola
    k = keys(t, [(0, dict(POSE, **{'#p': (1, 0), '#f': (0, 0), '#d': (0, 0)})), (.22, {'hips@': (0, .08, .10), 'hips': (-4, 0, 0), 'spine': (-14, 0, 6), 'chest': (-20, 6, 8), 'head': (-34, 10, 0), 'arm_l': (-86, -52, 0), 'arm_r': (-78, 56, 0), 'fore_l': (-46, 0, 0), 'fore_r': (-56, 0, 0), 'hand_l': (-20, 0, -40), 'hand_r': (-20, 0, 40), 'fing_l': (-14, 0, 0), 'fing_r': (-14, 0, 0), '#p': (0, 0), '#f': (1.5, 0), '#d': (0, 0)}, 'out'),
        (.55, {'hips@': (0, .0, -.42), 'hips': (10, 0, 0), 'spine': (12, 0, 4), 'chest': (14, 0, 4), 'head': (-6, 0, 8), 'arm_l': (-26, -24, 0), 'arm_r': (-26, 28, 0), 'fore_l': (-30, 0, 0), 'fore_r': (-30, 0, 0), '#f': (.6, 0), '#d': (.5, 0)}, 'in'),
        (.98, {'hips@': (0, -.10, -.66), 'hips': (42, 4, 0), 'spine': (30, 0, 0), 'chest': (20, 4, 0), 'head': (6, 14, 0), 'arm_l': (-128, -34, 0), 'arm_r': (-110, 46, 0), 'fore_l': (-8, 0, 0), 'fore_r': (-26, 0, 0), 'hand_l': (0, 0, -70), 'hand_r': (0, 0, 70), 'fing_l': (0, 0, 0), 'fing_r': (0, 0, 0), '#f': (.3, 0), '#d': (1, 0)}, 'in'), (1.07, {'hips': (38, 4, 0), '#d': (.92, 0)}, 'out'), (1.2, {'hips': (42, 4, 0), 'head': (10, 16, 0), '#d': (1, 0)}, 'in')]); P.apply(k); d = k['#d'][0]
    legs(P, lambda n, i, x: (x * .12 * d, 0, .0, 0)); pray(P, sm(k['#p'][0]), .02)
    for i, (b, b2, a, x) in enumerate(FAN): j = clamp(d * 1.5 - .1 * i); P.rot(b, y=k['#f'][0] * a / 80 * 22 + x * 34 * j, x=(18 + 16 * (i % 3)) * j); P.rot(b2, x=30 * j, y=x * 22 * j)
    if t > .6: P.ground('hips', bones=['chest', 'head', 'spine'], pct=3) if P.low(['chest', 'head', 'spine'], 3) < 0 else None
    for s, x in SD: P.clear('arm_' + s, ['fore_' + s, 'hand_' + s, 'fing_' + s], .0)
    if t > .30:
        G = P.pt('crown', m.bones['crown'][0]); 
        p, sp = fall(t, .30, V((.0, -.35, 3.45)), (.55, -1.1, 1.4), .10, .30); u = sm((t - .30) / .8); P.place('crown', p + V((0, 0, .0)), (24 * u, 300 * (1 - sm((t - .30) / .85)) - 0 + 8 * u, 60 * u), sm((t - .30) / .08))
m.action('idle', 3.6, idle, True); m.action('walk', 1.4, walk, True); m.action('attack', 1.2, attack); m.action('special', 1.5, special); m.action('hit', .4, hit); m.action('death', 1.2, death)
m.build()
