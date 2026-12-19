"""Monta e renderiza um quadro-chave de "O ovo preto" no Blender.
uso: blender -b -P frames.py -- <lendario|breu_mao|praca> <preview|final> <saida.png>
"""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import ovo_lib as L

argv = sys.argv[sys.argv.index('--') + 1:]
NAME, MODE, OUT = argv[0], argv[1], argv[2]
PREV = MODE == 'preview'
root = L.reset()
PI = math.pi

GUARD = dict(skin='#c98b5e', hair='#16161d', hs='quepe', top='#2a3a8f', topDark='#1e2a6b', ts='guarda', pants='#1e2a6b', shoe='#16161d', eye='#3b2a1a')
def guards(expr='neutro', pose='parado'):
    for i, (x, z, ry) in enumerate([(-2.7, -.2, .3), (2.7, -.2, -.3)]):
        g = dict(GUARD); g['skin'] = L.SKINS[(i * 2 + 1) % 6]
        L.make_char(root, g, f'guarda{i}', pose, expr, (x, .6, z), ry)

def sparkles(center, n, rad, col='#fff1b0', seed=3, s=.05):
    r = random.Random(seed)
    for i in range(n):
        a = r.uniform(0, 2 * PI); b = r.uniform(-.6, 1.2); d = r.uniform(.35, rad)
        p = Vector(center) + Vector((math.cos(a) * math.cos(b) * d, math.sin(b) * d * .8 + .2, math.sin(a) * math.cos(b) * d))
        k = s * r.uniform(.5, 1.3)
        e = L.empty('spk', root, tuple(p), (0, 0, r.uniform(0, PI)))
        for rz in (0, PI / 2):
            L.P(L.rbox(k * 2.4, k * .35, k * .35, k * .17), L.emission_mat(col, 6), e, rot=(0, 0, rz), ol=0, shadow=False)

def confetti(n, c, ext, seed=9):
    r = random.Random(seed)
    for i in range(n):
        p = (c[0] + r.uniform(-ext[0], ext[0]), max(.62, c[1] + r.uniform(-ext[1], ext[1])), c[2] + r.uniform(-ext[2], ext[2]))
        col = ['#ff3b3b', '#ffd23f', '#2e6bff', '#3ecf6e', '#ffffff', '#ff9fb0'][i % 6]
        L.P(L.rbox(.07, .012, .045, .004), L.mat(col, 'paint'), root, p, (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), ol=0)

if NAME == 'lendario':
    L.world('dia'); L.plaza(root, 'dia')
    L.egg(root, (0, 1.36, .55), 'lendario', cracked=True, top_off=(.5, .85, -.2), top_rot=(-.5, 0, 1.2), scale=1.3)
    L.dragon(root, (0, 1.12, .6), (0, .3, 0), 1.08, glow=.45)
    sparkles((0, 1.5, .55), 16, 1.5, col='#ffd76a', s=.04)
    L.light(root, 'POINT', (0, 1.7, 1.1), None, '#ffc24a', 25, .4)
    confetti(140, (0, 2.6, 1.0), (3.2, 2.2, 2.8))
    kid = dict(skin='#c98b5e', hair='#3b2412', hs='bone', top='#ffd23f', topDark='#d99a1c', ts='listrada', pants='#3a3f5c', shoe='#2e6bff', eye='#3b2412', acc='#2e6bff', freckles=True)
    L.make_char(root, kid, 'kid', 'comemora', 'euforia', (1.3, .6, -.5), -.4)
    may = L.make_char(root, 'prefeito', 'prefeito', 'parado', 'convencido', (-1.3, .6, -.45), .4)
    L.dragon(may['torso'], (.62, .74, -.02), (0, -.3, 0), .42, glow=.6)
    guards('feliz')
    rnd = random.Random(5)
    for i, (x, z) in enumerate([(-4.3, -1.4), (-4.9, .2), (-4.4, 1.8), (4.3, -1.4), (4.9, .2), (4.4, 1.8), (-5.6, -.7), (5.6, -.7)]):
        ry = math.atan2(-x, -(z - .5))
        L.make_char(root, L.random_cfg(rnd), f'ol{i}', rnd.choice(['comemora', 'comemora', 'maos']), rnd.choice(['euforia', 'feliz', 'maravilha']), (x, 0, z), ry, 1, .7)
    L.light(root, 'SUN', (-5, 9, 6), (0, 1, 1), '#fff1dc', 3.6, angle=.06)
    L.light(root, 'AREA', (-1.5, 2.6, 6.5), (0, 1.6, .5), '#cfe6ff', 260, 4)
    L.light(root, 'AREA', (2.5, 4.0, -3.0), (0, 1.6, .5), '#ffe9b0', 420, 2.5)
    L.camera(root, (-.55, 2.45, 6.0), (.05, 2.4, .1), 41, dof=5.5, fstop=4.5)
    glare = .95
elif NAME == 'breu_mao':
    L.world('tensao'); L.plaza(root, 'tensao')
    z = L.make_char(root, 'zeca', 'zeca', 'oferece', 'maravilha', (.5, .6, 1.25), -.08, look=(.35, -.55))
    hand = L.to_three(L.world_pos(z['hands'][1])); head = L.to_three(L.world_pos(z['head']))
    L.breu(root, tuple(hand + Vector((0, .07, .02))), (0, .25, 0), .8)
    L.light(root, 'POINT', tuple(hand + Vector((0, .3, .35))), None, '#b37bff', 18, .15)
    may = L.make_char(root, 'prefeito', 'prefeito', 'recua', 'espanto', (-2.0, .6, .6), .45)
    guards('espanto', 'recua')
    L.egg(root, (0, 1.32, .5), 'preto', cracked=True, top_off=(.35, -.95, .25), top_rot=(.4, 0, 2.6))
    tgt = head.lerp(hand, .5) + Vector((.05, 0, 0))
    tgt = tgt + Vector((0, .1, 0)); cam = tgt + Vector((.6, -.12, 3.15))
    L.light(root, 'SUN', (-7, 3.6, 3), tuple(tgt), '#ffad6b', 3.2, angle=.08)
    L.light(root, 'AREA', tuple(cam + Vector((1.2, .6, .4))), tuple(tgt), '#ffd2b8', 160, 2.5)
    L.light(root, 'AREA', (1.8, 3.6, -1.6), tuple(tgt), '#c9a7ff', 380, 2.0)
    L.camera(root, tuple(cam), tuple(tgt), 38, dof=(cam - (hand + Vector((0, .25, 0)))).length, fstop=2.2)
    glare = .9
else:  # praca
    L.world('tensao'); L.plaza(root, 'tensao')
    L.egg(root, (0, 1.32, .5), 'preto')
    L.make_char(root, 'zeca', 'zeca', 'recua', 'susto', (1.25, .6, .75), -.55)
    L.make_char(root, 'prefeito', 'prefeito', 'recua', 'espanto', (-2.0, .6, .6), .45)
    guards('espanto', 'recua')
    nina = dict(skin='#8d5a3b', hair='#24120c', hs='rabo', top='#ffd23f', topDark='#d99a1c', ts='jaqueta', pants='#2a2a40', shoe='#2e6bff', eye='#3b2412')
    L.make_char(root, nina, 'nina', 'maos', 'susto', (-1.2, 0, 6.3), PI + .12)
    L.crowd(root, 'espanto', 'recua', detail=.55, rings=3)
    L.light(root, 'SUN', (-7, 4.2, 3), (0, 0, 2), '#ffad6b', 3.4, angle=.08)
    L.light(root, 'AREA', (0, 12, 12), (0, 0, 3), '#ffcfb0', 1600, 10)
    L.camera(root, (3.4, 14.0, -6.6), (-.2, .2, 4.2), 44)
    glare = 1.0

res_pct = 40 if PREV else 100
L.render_settings(OUT, pct=res_pct, samples=24 if PREV else (112 if NAME != 'praca' else 96), glare=glare)
t = time.time(); bpy.ops.render.render(write_still=True)
print('RENDER_TIME', NAME, MODE, round(time.time() - t, 1), 'objects', len(bpy.data.objects))
