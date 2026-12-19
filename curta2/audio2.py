"""Trilha procedural + efeitos + mix da narração para o curta "Acima das nuvens".
uso: python audio.py <pasta_wav> <timeline.json> <saida.wav>
"""
import json, sys, wave
import numpy as np

SR = 44100
WAVDIR, TLP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TL = json.load(open(TLP))
TOTAL = TL['total']
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
L = {l['id']: l for l in TL['lines']}
def at(i, f=0): return L[i]['start'] + f * (L[i]['end'] - L[i]['start'])

def note(m): return 440.0 * 2 ** ((m - 69) / 12)
def env(n, a=.005, d=.3, s=0., r=.05, hold=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    e = e * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4)))
    if r: e *= np.clip((n / SR - t) / r, 0, 1)
    return e
def put(buf, t0, x, pan=0., g=1.):
    i = int(t0 * SR)
    if i >= N or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.41
    buf[i:i + len(x), 1] += x * g * r * 1.41
def tone(f, dur, wav='sine', **k):
    n = int(dur * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
    if wav == 'sine': x = np.sin(ph)
    elif wav == 'tri': x = 2 / np.pi * np.arcsin(np.sin(ph))
    elif wav == 'saw': x = 2 * ((f * t) % 1) - 1
    elif wav == 'sq': x = np.sign(np.sin(ph)) * .6
    return x * env(n, **k)
def lp(x, a):  # one-pole lowpass, a in (0,1): higher = brighter
    y = np.empty_like(x); s = 0.
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def lp_fast(x, cut):
    # FFT brickwall-ish lowpass with soft knee
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cut) ** 4); return np.fft.irfft(X, len(x))
def hp_fast(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cut) ** 4); return np.fft.irfft(X, len(x))
def mixa(a, b):
    n = max(len(a), len(b)); y = np.zeros(n); y[:len(a)] += a; y[:len(b)] += b; return y
def noise(dur): return rng.standard_normal(int(dur * SR))
def pluck(f, dur=.5, b=.996):
    n = int(dur * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); y = np.empty(n)
    for i in range(n):
        y[i] = buf[i % p]; buf[i % p] = b * .5 * (buf[i % p] + buf[(i + 1) % p])
    return y * env(n, a=.001, d=dur, r=.05)
def kick(g=1.):
    n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * g
def hat(): return hp_fast(noise(.06), 7000) * env(int(.06 * SR), a=.001, d=.02)
def snare(): x = hp_fast(noise(.2), 1500) * env(int(.2 * SR), a=.001, d=.06); return x + tone(190, .2, d=.05) * .4
def boom(dur=2.5, f0=70):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * .45 + f0 * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    x += lp_fast(noise(dur), 300) * np.exp(-t * 3) * .5
    return x
def delay(x, t=.28, fb=.4, n=4):
    d = int(t * SR); y = np.zeros(len(x) + n * d); y[:len(x)] += x
    for k in range(1, n + 1):
        y[k * d:k * d + len(x)] += x * fb ** k
    return y

def crack():
    x = np.zeros(int(.35 * SR))
    for j in range(5):
        i = int(j * .045 * SR + rng.uniform(0, .02) * SR); c = hp_fast(noise(.03), 2500) * env(int(.03 * SR), a=.0005, d=.006)
        x[i:i + len(c)] += c * (1 - j * .12)
    return x
def pop():
    n = int(.15 * SR); t = np.arange(n) / SR; f = 300 + 900 * t / .15
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25)
def chime(ms, gap=.11):
    x = np.zeros(int((len(ms) * gap + 1.2) * SR))
    for j, m in enumerate(ms):
        c = mixa(tone(note(m), 1.1, 'sine', a=.002, d=.35), .35 * tone(note(m + 12), .8, 'sine', a=.002, d=.2))
        i = int(j * gap * SR); x[i:i + len(c)] += c
    return delay(x, .19, .35, 3)
def thud(g=1.):
    n = int(.25 * SR); t = np.arange(n) / SR; f = 90 + 120 * np.exp(-t * 40)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) + lp_fast(noise(.25), 600) * np.exp(-t * 30) * .4) * g
def whoosh(d=.6, rev=False):
    n = int(d * SR); t = np.arange(n) / SR; x = lp_fast(noise(d), 2500) * np.sin(np.pi * t / d) ** 2
    return x[::-1] if rev else x


def bell(f=196., dur=4.):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for r, a, d in [(.5, .5, 3.), (1, 1, 2.2), (1.19, .5, 1.6), (1.5, .4, 1.2), (2, .5, 1.), (2.74, .25, .6), (3.76, .15, .4)]:
        x += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
    return x * np.clip(t / .003, 0, 1)
def celesta(m, dur=1.2, g=1.):
    return mixa(mixa(tone(note(m), dur, 'sine', a=.001, d=.35), .35 * tone(note(m + 12), dur * .7, 'sine', a=.001, d=.15)), .1 * tone(note(m + 19), .4, 'sine', a=.001, d=.06)) * g
def padc(ms, dur, cut=1800, g=1.):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        for dt in (-.07, .07): x += 2 * ((note(m) * (1 + dt / 100) * t) % 1) - 1
    e = np.clip(t / .6, 0, 1) * np.clip((dur - t) / .8, 0, 1)
    return lp_fast(x * e, cut) * g
def tick(): return mixa(hp_fast(noise(.025), 2500) * env(int(.025 * SR), a=.0005, d=.006), tone(1800, .02, d=.004) * .3)
def claps(t0, dur):
    for j in range(int(dur * 22)):
        put(sfx, t0 + rng.uniform(0, dur), hp_fast(noise(.03), 1200) * env(int(.03 * SR), a=.0005, d=.008), rng.uniform(-.8, .8), .22)
def crackle(t0, dur, g=.18):
    for j in range(int(dur * 14)):
        put(sfx, t0 + rng.uniform(0, dur), hp_fast(noise(.015), 3000) * env(int(.015 * SR), a=.0003, d=.003), rng.uniform(-.4, .4), g * rng.uniform(.4, 1))
    d = dur; n = int(d * SR); tt = np.arange(n) / SR
    put(sfx, t0, lp_fast(noise(d), 500) * np.clip(tt / .4, 0, 1) * np.clip((d - tt) / .4, 0, 1), 0, g * .5)
def crickets(t0, dur):
    tb = t0
    while tb < t0 + dur:
        for k in range(3): put(sfx, tb + k * .05, tone(4200, .03, a=.002, d=.01), -.6 + rng.uniform(0, .3), .025)
        tb += rng.uniform(.5, .9)
        for k in range(3): put(sfx, tb + k * .05, tone(3900, .03, a=.002, d=.01), .6, .02)
        tb += rng.uniform(.4, .8)
def riser(t0, d, f0=200, f1=1600, g=.2):
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) ** 1.6 + hp_fast(noise(d), 1500) * (tt / d) ** 2.5 * .5
    put(music, t0, x, 0, g)
def thunder(t0, g=.6):
    d = 3.2; n = int(d * SR); tt = np.arange(n) / SR
    x = lp_fast(noise(d), 260) * np.exp(-tt * 1.1) * (1 + .6 * np.sin(2 * np.pi * 3 * tt)) * 2.5
    x[:int(.08 * SR)] += hp_fast(noise(.08), 1800) * np.exp(-np.arange(int(.08 * SR)) / SR * 40) * 1.5
    put(sfx, t0, x, 0, g)
def clank(g=1.):
    d = 1.2; n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for r in [1, 2.41, 3.7, 5.3]: x += np.sin(2 * np.pi * 310 * r * t) * np.exp(-t * (3 + r))
    return (x * .4 + hp_fast(noise(d), 2000)[:n] * np.exp(-t * 40)) * g
def snap():
    x = hp_fast(noise(.12), 1800) * env(int(.12 * SR), a=.0005, d=.02)
    return mixa(x, tone(900, .05, d=.01) * .5)
def suction(d):
    n = int(d * SR); tt = np.arange(n) / SR; x = hp_fast(lp_fast(noise(d), 3000), 300)
    return x * (.3 + .7 * tt / d) * (1 + .3 * np.sin(2 * np.pi * 6 * tt)) * np.clip((d - tt) / .3, 0, 1)

# ---------------- 1) caixinha de música, valsa misteriosa 0 - 22.1 ----------------
bpm = 92; beat = 60 / bpm; bar = beat * 3
prog = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]   # Dm Bb Gm A
mel = [74, 77, 76, 74, 69, 70, 72, 74, 72, 70, 69, 67, 69, 73, 76, 74]
t0 = .1; k = 0
while t0 < 22.0:
    ch = prog[k % 4]
    put(music, t0, pluck(note(ch[0] - 12), .8, .993), -.1, .32)
    for b in (1, 2):
        put(music, t0 + b * beat, mixa(pluck(note(ch[1]), .4, .99) * .6, pluck(note(ch[2]), .4, .99) * .6), .25, .16)
    for j in range(4):
        m = mel[(k * 4 + j) % 16]
        if j in (0, 2) or k % 2: put(music, t0 + j * beat * .75, delay(celesta(m, 1.0), .26, .3, 3), -.3, .07 if t0 < 7.5 else .055)
    put(music, t0, padc([c + 12 for c in ch], bar + .4, 1400), 0, .022)
    t0 += bar; k += 1
crackle(7.8, 4.9, .2); crackle(19.0, 3.1, .2)
d = 4.8; n = int(d * SR); tt = np.arange(n) / SR
put(sfx, 7.8, lp_fast(hp_fast(noise(d), 300), 1200) * (.6 + .4 * np.sin(2 * np.pi * .7 * tt)) * np.clip(tt / .5, 0, 1) * np.clip((d - tt) / .5, 0, 1), 0, .06)
# abertura: brilhos na menina
for k2, tb in enumerate([.6, 1.6, 2.7, 3.9]): put(sfx, tb, chime([81 + k2 * 2]), .3, .08)
put(sfx, 2.5, whoosh(.8), -.2, .12)
put(sfx, at('L2') + 2.0, thud(.45), .1, .35); put(sfx, at('L2') + 2.02, tone(900, .12, a=.001, d=.05) * .4, .1, .12)
put(sfx, at('L3', .5) + .05, whoosh(.5), 0, .15); put(sfx, at('L3', .5) + .55, lp_fast(noise(1.4), 1500) * env(int(1.4 * SR), a=.1, d=.6), 0, .2)
# clínica: sucção e bipes
put(sfx, at('L4'), suction(2.8), .2, .16)
for j in range(8): put(sfx, at('L4') + .2 + j * .33, tone([1200, 1500][j % 2], .07, a=.002, d=.03), .5, .05)
put(sfx, at('L4') - .15, whoosh(.5), 0, .12)
# sapataria: passos de chumbo
for kk in range(40):
    tb = kk * np.pi / 5.25
    if at('L5') - .02 < tb < at('L6') - .1: put(sfx, tb, mixa(thud(.9), lp_fast(noise(.2), 300) * env(int(.2 * SR), a=.001, d=.05) * .5), .2, .55)
# queima do Rabisco e aplausos
put(sfx, at('L6', .52) + .1, whoosh(.5), 0, .16); put(sfx, at('L6', .52) + .4, lp_fast(noise(1.4), 1500) * env(int(1.4 * SR), a=.1, d=.6), 0, .22)
claps(at('L6', .52) + .2, 1.3)
# "mas eu menti": a música para
put(sfx, at('L7') - .02, celesta(86, 1.5), .3, .12); put(sfx, at('L7') + .05, pop(), .4, .25)
for j, m in enumerate([74, 77, 81]): put(sfx, at('L7') + .1 + j * .07, pluck(note(m), .25), .4, .12)

# ---------------- 2) tema do Rabisco, pizzicato travesso 23 - 27.9 ----------------
bpm = 128; beat = 60 / bpm; tb = 23.0; k = 0
bl = [50, 57, 53, 57, 48, 55, 52, 55]; ml = [74, None, 77, 76, None, 74, 72, None, 69, 70, None, 72, 74, 77, None, 81]
while tb < 27.85:
    put(music, tb, pluck(note(bl[k % 8] - 12), .3, .99), -.2, .3)
    m = ml[k % 16]
    if m: put(music, tb + beat / 2, pluck(note(m), .25, .992), .3, .2)
    if k % 2 == 1: put(music, tb, tick(), .5, .2)
    tb += beat; k += 1
for kk in range(80):
    tb = kk * np.pi / 5.95
    if at('L8') < tb < at('L8', .5): put(sfx, tb, thud(.6), -.2, .4)
for j in range(9): put(sfx, at('L8', .5) + .2 + j * .28, tone(1600 + 300 * (j % 3), .05, a=.001, d=.02), rng.uniform(-.4, .4), .06)
for j in range(3): put(sfx, at('L8', .5) + .4 + j * .9, tone(2600, .25, a=.001, d=.12) * .5, .2, .06)

# ---------------- 3) noite: a Duda sobe 27.9 - 36 ----------------
d = 36.0 - 27.7; put(music, 27.7, padc([50, 57, 62, 65], d, 1100), 0, .03)
for j, m in enumerate([81, 77, 74, 76, 77, 74, 69, 70, 69, 74]):
    put(music, 27.95 + j * .78, delay(celesta(m, 1.4), .32, .4, 4), (-1) ** j * .4, .05)
crickets(27.9, 8.1)
put(sfx, at('L10') + .1, mixa(celesta(63, 1.0), celesta(64, 1.0)), 0, .06)
put(music, at('L11') - .1, padc([50, 54, 57, 62, 66], 3.4, 2200), 0, .04)
for j, m in enumerate([74, 78, 81, 86]): put(sfx, at('L11', .5) + j * .12, celesta(m, 1.0), .3, .05)

# ---------------- 4) aniversário e as botas: tique-taque 36 - 41.3 ----------------
put(music, 36.0, padc([38, 45, 50], 5.4, 600), 0, .06)
for j, m in enumerate([62, 66, 69]): put(music, 36.05 + j * .02, celesta(m - 0.4, 2.4, .8), 0, .05)
tb = 37.2; step = .62
while tb < 41.25:
    put(music, tb, tick(), .4 if int(tb * 10) % 2 else -.4, .35); tb += step; step = max(.38, step * .985)
for tb in np.arange(37.3, 41.2, .9): put(music, tb, kick(.35), 0, .45); put(music, tb + .18, kick(.22), 0, .45)
put(sfx, at('L13') + 1.1, mixa(snap() * .6, tone(2400, .05, d=.01) * .4), .2, .3)
d = 1.8; put(sfx, at('L13', .5) + .4, lp_fast(hp_fast(noise(d), 400), 1800) * np.abs(np.sin(2 * np.pi * 2.5 * np.arange(int(d * SR)) / SR)), -.2, .1)

# ---------------- 5) meia-noite: sino, cama sobe, corda, botas 41.3 - 46.1 ----------------
put(sfx, at('L14') + .35, bell(98, 4.0), 0, .32)
put(sfx, at('L14') + .37, bell(196, 3.0), .1, .12)
riser(at('L14', .42), 2.3, 150, 900, .14)
put(music, at('L14', .42), padc([50, 57, 62, 64], 2.4, 2500), 0, .03)
d = 2.0; n = int(d * SR); tt = np.arange(n) / SR
creak = np.sin(2 * np.pi * np.cumsum(140 + 60 * np.sin(2 * np.pi * 1.3 * tt)) / SR) * (np.sin(2 * np.pi * 9 * tt) > 0) * np.clip((d - tt) / .3, 0, 1)
put(sfx, at('L14', .42) + .1, lp_fast(creak, 1200), 0, .07)
put(sfx, at('L15') + .35, snap(), .1, .55)
put(sfx, at('L15', .58) + .42, mixa(thud(1.0), lp_fast(noise(.3), 250) * env(int(.3 * SR), a=.001, d=.08)), -.1, .8)
put(sfx, at('L15', .58) + .5, thud(.9), .2, .7)
put(sfx, at('L16') - .05, whoosh(1.2, True), 0, .22)

# ---------------- 6) tempestade 47.3 - 48.5 ----------------
d = 1.4; n = int(d * SR); put(sfx, 47.2, hp_fast(noise(d), 2500) * np.clip(np.arange(n) / SR / .2, 0, 1), 0, .1)
thunder(47.35, .5); thunder(47.86, .7)
riser(47.0, 1.5, 300, 2400, .2)
put(music, 47.1, padc([38, 45, 49], 1.4, 500), 0, .08)

# ---------------- 7) acima das nuvens: maravilha 48.5 - 58.4 ----------------
put(sfx, 48.5, mixa(boom(2.0, 80) * .4, lp_fast(noise(1.0), 3000) * env(int(SR), a=.01, d=.4)), 0, .3)
prog = [[62, 66, 69, 74], [55, 59, 62, 67], [59, 62, 66, 71], [57, 61, 64, 69]]  # D G Bm A
tb = 48.55; k = 0; beat = 60 / 84
while tb < 58.3:
    ch = prog[k % 4]; dur = beat * 4
    put(music, tb, padc(ch, dur + .5, 2600), 0, .045)
    put(music, tb, pluck(note(ch[0] - 24), 1.6, .996), 0, .3)
    for j in range(8):
        m = ch[j % 4] + 12 * (j // 4)
        put(music, tb + j * beat / 2, delay(celesta(m, .9), .21, .3, 2), (-1) ** j * .45, .05)
    tb += dur; k += 1
for j in range(6): put(sfx, 49.5 + j * 1.3, chime([86 + (j % 3) * 2]), rng.uniform(-.7, .7), .05)

# ---------------- 8) mistério: lá embaixo 58.4 - 69.4 ----------------
put(music, 58.4, padc([59, 62, 66], 2.6, 1600), 0, .04)
put(music, 61.0, padc([47, 55, 59, 62], 4.6, 900), 0, .06)
put(music, 63.2, lp_fast(padc([35, 42, 47], 2.6, 600), 500), 0, .18)
for j, tb in enumerate([63.4, 63.9, 64.3, 64.7]): put(sfx, tb, clank(.8 - j * .12), (-1) ** j * .4, .22)
put(sfx, 62.9, boom(2.6, 45), 0, .35)
d = 3.6; n = int(d * SR); tt = np.arange(n) / SR
trem = sum(2 * ((note(m) * tt) % 1) - 1 for m in [59, 66, 71]) * (.5 + .5 * np.sin(2 * np.pi * 11 * tt)) * np.clip(tt / .4, 0, 1) * np.clip((d - tt) / .4, 0, 1)
put(music, 65.8, lp_fast(trem, 2200), 0, .05)
put(music, 65.8, padc([43, 47, 50], 3.6, 700), 0, .06)

# ---------------- 9) o balão da Clínica 69.4 - 75.3 ----------------
d = 6.0; n = int(d * SR); tt = np.arange(n) / SR
prop = (2 * ((38 * tt) % 1) - 1) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 14 * tt))) * np.clip(tt / 1.2, 0, 1) * (.6 + .4 * tt / d)
put(sfx, 69.45, lp_fast(prop, 700), 0, .3)
for tb in np.arange(69.6, 75.2, .75): put(music, tb, kick(.45), 0, .55); put(music, tb + .2, kick(.3), 0, .55)
for j, m in enumerate([38, 38, 39, 38, 41, 38, 39, 37]): put(music, 69.6 + j * .7, lp_fast(tone(note(m), .65, 'saw', a=.02, d=.5, s=.4, r=.1), 900), 0, .12)
d = 1.6; n = int(d * SR); tt = np.arange(n) / SR
rub = hp_fast(noise(d), 1500) * (np.abs(np.sin(2 * np.pi * 5 * tt)) ** 3) * np.clip((d - tt) / .3, 0, 1)
put(sfx, at('L23') + .05, rub, .2, .14)
for j, m in enumerate([93, 89, 86, 81, 77, 74]): put(sfx, at('L23') + .1 + j * .2, celesta(m, .8), .3, .04)

# ---------------- 10) título 75.3 - 79 ----------------
put(sfx, 75.3, boom(3.2, 55), 0, .8)
put(music, 75.3, padc([38, 45, 50, 53], 3.6, 1200), 0, .09)
for j, m in enumerate([74, 77, 76, 74, 69]): put(music, 75.9 + j * .5, delay(celesta(m, 1.6), .35, .45, 4), (-1) ** j * .3, .07)
# ---------------- narração + ducking ----------------
voice = np.zeros(N)
for l in TL['lines']:
    w = wave.open(f"{WAVDIR}/{l['id']}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16) / 32768.
    i = int(l['start'] * SR); voice[i:i + len(x)] += x[:N - i]
envv = np.abs(voice); k = int(.12 * SR)
envv = np.convolve(envv, np.ones(k) / k, 'same'); speak = np.clip(envv * 18, 0, 1)
k2 = int(.25 * SR); speak = np.convolve(speak, np.ones(k2) / k2, 'same')
duck = 1 - .55 * speak
mix = music * duck[:, None] * 1.0 + sfx * (1 - .25 * speak)[:, None] + voice[:, None] * 1.0
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[:int(TOTAL * SR)]
fade = int(.3 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= max(1e-6, np.abs(mix).max()) / .93
wo = wave.open(OUT, 'w'); wo.setnchannels(2); wo.setsampwidth(2); wo.setframerate(SR)
wo.writeframes((mix * 32767).astype(np.int16).tobytes()); wo.close()
print('ok', mix.shape[0] / SR)
