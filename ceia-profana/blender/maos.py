"""Braços do jogador em primeira pessoa: garfo de carne gigante (direita) e lanterna espectral (esquerda)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
@painter
def glass(c): d = np.abs(c.u * 5 % 1 - .5) * 2; c.col(rgb('#0a8a72'), rgb('#c4fff0'), sm(.75, .1, np.abs(c.v - .42) * 1.7) * (.5 + .5 * c.noise(16, 3, 2)) * 1.1); c.dark(sm(.72, .95, d), .85); x = np.minimum(np.abs((c.u * 5 % 1) - c.v), np.abs((c.u * 5 % 1) - 1 + c.v)); c.dark(sm(.075, .04, x), .8)
def garfo():
    P = []; pole = V(0, 0, 0); pd = V(-.10, -.42, .90); pd /= np.linalg.norm(pd); h, w = grip('R', pole, pd, 'r', 'leather', 1.05, col='#5a3a26', res=1.3); P += h; e = w + V(.10, .40, -.16); d = (w - e) / np.linalg.norm(w - e)
    P.append(loft('antebraco', [(e, .075, .075), (e * .45 + w * .55, .066, .068), (w - d * .05, .05, .05), (w - d * .0, .042, .04)], n=9, paint='cloth', col='#4a3a5a', folds=3, amp=.02, bone='r')); P.append(loft('bracal', [(w - d * .24, .088, .088), (w - d * .13, .074, .076), (w - d * .035, .066, .064)], n=9, paint='leather', col='#5a3a26', lam=[0, .5, 1.], riv=([.3, .5, .7], [.2, .7], .008), bone='r', res=1.3, two=True))
    P.append(loft('cabo', [(-pd * .30, 0, 0), (-pd * .29, .021, .021), (-pd * .2, .024, .024), (pd * .16, .02, .02), (pd * .18, .028, .028), (pd * .2, .02, .02)], n=7, paint='wood', col='#6a4026', bone='r')); P.append(loft('haste', [(pd * .19, .017, .017), (pd * .62, .013, .013), (pd * .70, .024, .018), (pd * .73, .02, .014)], n=6, paint='metal', tint='#8a9690', rust=.5, bone='r'))
    sd = np.cross(pd, V(0, -1, .1)); sd /= np.linalg.norm(sd); f = np.cross(sd, pd)
    for s in (-1, 1): a = pd * .705; P.append(loft('dente' + 'RL'[s > 0], [(a - sd * s * .01, .016, .014), (a + sd * s * .055 + pd * .03, .017, .014), (a + sd * s * .072 + pd * .10, .015, .013), (a + sd * s * .066 + pd * .26 + f * .02, .0125, .011), (a + sd * s * .058 + pd * .40 + f * .045, 0, 0)], n=6, paint='metal', tint='#9aa6a0', rust=.42, seed=5, front=tuple(f), bone='r', res=1.2, angle=70))
    return P
def lanterna():
    P = []; h, w = grip('L', (0, 0, 0), (0, 1, .0), 'r', 'leather', 1.05, palm=(-.25, 0, -1), col='#5a3a26', res=1.3); P += h; e = w + V(-.08, .42, -.20); d = (w - e) / np.linalg.norm(w - e)
    P.append(loft('antebraco', [(e, .075, .075), (e * .45 + w * .55, .066, .068), (w - d * .05, .05, .05), (w, .042, .04)], n=9, paint='cloth', col='#4a3a5a', folds=3, amp=.02, bone='r')); P.append(loft('bracal', [(w - d * .22, .086, .086), (w - d * .12, .073, .075), (w - d * .03, .065, .063)], n=9, paint='leather', col='#5a3a26', lam=[0, .5, 1.], bone='r', res=1.3, two=True))
    P.append(loft('alca', [(V(math.sin(rad(a)) * .085, 0, -.095 + math.cos(rad(a)) * .10), .007, .007) for a in (-136, -90, -45, 0, 45, 90, 136)], n=4, paint='metal', tint='#6a716c', rust=.6, bone='r', front=(0, 1, 0)))
    P.append(lathe('teto', [(.125, -.235), (.118, -.225), (.07, -.165), (.035, -.13), (.028, -.105), (0, -.10)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', res=1.3, angle=40)); P.append(lathe('vidro', [(.072, -.425), (.092, -.235)], n=5, paint='glass', glow=1., bone='r', res=1.5, angle=30)); P.append(lathe('base', [(0, -.47), (.10, -.47), (.105, -.445), (.078, -.42), (0, -.415)], n=6, paint='metal', tint='#6f7a74', rust=.6, bone='r', angle=40))
    for i in range(5): a = 2 * math.pi * (i / 5 - .5); P.append(loft(f'haste{i}', [(V(math.sin(a) * .076, -math.cos(a) * .076, -.43), .007, .007), (V(math.sin(a) * .097, -math.cos(a) * .097, -.23), .007, .007)], n=4, paint='metal', tint='#5a625e', rust=.6, bone='r'))
    return P
if __name__ == '__main__': build('garfo', garfo(), None, 256, ground=False, ao_dist=.2); build('lanterna', lanterna(), None, 256, ground=False, ao_dist=.2)
