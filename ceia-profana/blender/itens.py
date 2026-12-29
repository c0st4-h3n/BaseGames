"""Itens: saco de sal, frasco de caldo, garrafa de vinho, pão."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; from mats import *
@painter
def label(c, sym='sal'):
    PAINT['cloth'](c, col='#a89468', col2='#4a3a22', folds=5, amp=.02, seed=3); d = np.hypot((c.u - .5) * c.w, (c.v - .42) * c.h); c.over(rgb('#5a1414'), sm(.012, .004, np.abs(d - .085)) * .9 + sm(.012, .004, np.maximum(np.abs((c.u - .5) * c.w) - .008, np.abs((c.v - .42) * c.h) - .05)) * .9)
@painter
def bottle(c, a='#1c7a5a', b='#b8ffe0'): c.col(rgb(a) * .5, rgb(a), c.noise(9)); c.mul(.7 + 1.1 * sm(.06, 0, np.abs(c.u - .36)) + .5 * sm(.05, 0, np.abs(c.u - .7))); c.over(rgb(b), sm(.5, .1, np.abs(c.v - .3)) * .45 * c.noise(12)); m = sm(.13, .12, np.abs(c.u - .5)) * sm(.11, .10, np.abs(c.v - .33)); c.over(rgb('#c8b484') * (.5 + .7 * c.noise(26)[:, None]), m); c.over(rgb('#3a1010'), m * (np.abs((c.v * 40) % 1 - .5) < .2) * .7)
if __name__ == '__main__':
    k = dict(ground=False, ao_dist=.2)
    build('i_sal', [loft('s', [((0, 0, 0), .0, .0), ((0, 0, .01), .13, .11), ((0, 0, .1), .185, .16), ((0, 0, .24), .165, .14), ((0, 0, .33), .07, .06), ((0, 0, .36), .055, .05), ((0, 0, .43), .11, .09), ((0, 0, .41), 0, 0)], n=10, paint='label'), loft('c', [((0, 0, .33), .078, .068), ((0, 0, .365), .072, .062)], n=8, paint='leather', col='#6a4a2a')], None, 128, **k)
    build('i_caldo', [lathe('f', [(0, 0), (.13, .005), (.17, .08), (.15, .17), (.06, .24), (.045, .32), (.06, .33), (.06, .36), (0, .36)], n=9, paint='bottle', glow=.75), lathe('r', [(.04, .35), (.045, .42), (0, .43)], n=6, paint='wood')], None, 128, **k)
    build('i_vinho', [lathe('f', [(0, 0), (.095, .005), (.1, .05), (.1, .26), (.04, .36), (.034, .47), (.045, .48), (.045, .5), (0, .5)], n=9, paint='bottle', a='#6a1030', b='#ff7aa8', glow=.75), lathe('r', [(.03, .49), (.032, .54), (0, .55)], n=6, paint='wood')], None, 128, **k)
