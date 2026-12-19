"""Trilha procedural + efeitos + mix da narração para o curta "O ovo preto".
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

# ---------------- 1) abertura alegre 0 - 32 s ----------------
bpm = 112; beat = 60 / bpm
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]   # C Am F G
mel = [72, 74, 76, 79, 76, 74, 72, 69, 72, 74, 76, 74, 72, 67, 69, 72]
t = .25; bar = 0
while t < 32.0:
    ch = prog[(bar // 2) % 4]
    for b in range(4):
        tb = t + b * beat
        if tb > 32.2: break
        put(music, tb, kick(.55) if b % 2 == 0 else snare() * .25)
        put(music, tb + beat / 2, hat() * .25, .3)
        put(music, tb, tone(note(ch[0] - 24), beat * .9, 'tri', d=.25, s=.4, r=.05), 0, .28)
        m = mel[(bar * 4 + b) % 16]
        put(music, tb, pluck(note(m), .45), -.25, .22)
        if b == 2: put(music, tb + beat / 2, pluck(note(m + 7), .3), .3, .12)
    pad = sum(tone(note(m), beat * 4, 'tri', a=.3, d=9, s=1, r=.4) for m in ch)
    put(music, t, lp_fast(pad, 2500), 0, .05)
    t += beat * 4; bar += 1

# ---------------- 2) sombrio 32 - 46 s ----------------
dur = 46.2 - 32.2; n = int(dur * SR); tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * 55 * tt) + .6 * np.sin(2 * np.pi * 82.4 * tt) + .3 * np.sin(2 * np.pi * 110.3 * tt))
drone *= (.6 + .4 * np.sin(2 * np.pi * .15 * tt)) * np.clip(tt / 1.2, 0, 1) * np.clip((dur - tt) / 1.0, 0, 1)
put(music, 32.2, drone, 0, .16)
for k, (tb, m) in enumerate([(32.6, 81), (34.6, 76), (36.2, 77), (38.0, 72), (40.9, 76), (42.9, 71), (44.6, 69)]):
    put(music, tb, delay(tone(note(m), 2.0, 'sine', a=.002, d=.8), .37, .45), (-1) ** k * .4, .1)
for tb in np.arange(33.0, 46.0, 1.2):
    put(music, tb, kick(.35), 0, .6); put(music, tb + .22, kick(.22), 0, .6)
# flashback: caixinha de música 37.4 - 40.8
for k, m in enumerate([76, 79, 84, 83, 79, 76, 74, 76, 79, 76, 72, 71]):
    put(music, 37.45 + k * .28, delay(mixa(tone(note(m), .6, 'sine', a=.001, d=.25), .3 * tone(note(m + 12), .4, d=.1)), .2, .3), .2, .07)

# ---------------- 3) tensão 46 - 50.7 ----------------
tb = 46.2; step = .5
while tb < 50.5:
    put(music, tb, hp_fast(noise(.03), 3000) * env(int(.03 * SR), a=.0005, d=.008), .5, .35)
    tb += step; step = max(.12, step * .93)
d = 50.62 - 47.0; n = int(d * SR); tt = np.arange(n) / SR
ris = hp_fast(noise(d), 800) * (tt / d) ** 2.2
f = 110 * 2 ** (2.2 * tt / d); ris += np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) ** 1.5 * .6
put(music, 47.0, ris, 0, .22)
put(music, 46.2, drone[:int(4.4 * SR)] * np.linspace(.5, 1, int(4.4 * SR)), 0, .12)

# ---------------- 4) silêncio + breu 52 - 61.8 ----------------
d = 61.8 - 51.2; n = int(d * SR); tt = np.arange(n) / SR
hi = (np.sin(2 * np.pi * 1318 * tt) + np.sin(2 * np.pi * 1324 * tt)) * .5 * np.clip(tt / 2, 0, 1) * np.clip((d - tt) / .5, 0, 1)
put(music, 51.2, hi, 0, .018)
low = (np.sin(2 * np.pi * 49 * tt) + .5 * np.sin(2 * np.pi * 73.4 * tt)) * np.clip((tt - 3.2) / 1.5, 0, 1) * np.clip((d - tt) / .5, 0, 1)
put(music, 51.2, low, 0, .14)
for tb in np.arange(54.8, 61.6, .95):
    put(music, tb, kick(.3), 0, .7); put(music, tb + .2, kick(.2), 0, .7)

# ---------------- 5) brilho mágico 61.8 - 63.9 ----------------
for k, m in enumerate([69, 72, 76, 79, 81, 84, 88, 91]):
    put(music, 61.85 + k * .16, delay(tone(note(m), 1.4, 'sine', a=.003, d=.6), .23, .5, 5), (-1) ** k * .5, .07)
d = 2.4; n = int(d * SR); tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * note(m) * tt) for m in [57, 64, 69, 72]) * np.sin(np.pi * tt / d) ** 2
put(music, 61.7, pad, 0, .045)

# ---------------- 6) fuga 63.9 - 70.4 ----------------
bpm = 150; beat = 60 / bpm; tb = 63.95; k = 0
bass = [45, 45, 57, 45, 48, 48, 60, 47]
while tb < 70.35:
    put(music, tb, tone(note(bass[k % 8]), beat * .45, 'saw', a=.002, d=.12, s=.3, r=.02), 0, .12)
    if k % 2 == 0: put(music, tb, kick(.6))
    else: put(music, tb, snare() * .35)
    put(music, tb + beat / 2, hat() * .3, -.3)
    if k % 8 == 0:
        stab = sum(tone(note(m), .5, 'saw', a=.003, d=.2) for m in [57, 60, 64])
        put(music, tb, lp_fast(stab, 3000), 0, .06)
    tb += beat; k += 1
# final
put(music, 70.4, boom(2.4, 60), 0, .7)
for m in [45, 52, 57, 60, 64]:
    put(music, 70.4, lp_fast(tone(note(m), 2.3, 'saw', a=.005, d=1.2, s=.0, r=.3), 2000), 0, .05)

# ---------------- efeitos ----------------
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

cracks = {'S2': at('L1', .78), 'h': at('L4', .38), 'd': at('L5', .42), 'o': at('L6', .4), 'g': at('L7', .25), 'b': at('L17', .2)}
for k, tc in cracks.items():
    put(sfx, tc - .05, crack(), .1, .5); put(sfx, tc, pop(), 0, .35)
put(sfx, cracks['S2'], chime([72, 76, 79, 84]), 0, .25)
put(sfx, cracks['h'], chime([67]), 0, .22)
put(sfx, cracks['d'], chime([67, 74]), 0, .22)
put(sfx, cracks['o'], chime([67, 74, 79]), 0, .22)
put(sfx, cracks['g'], chime([67, 72, 76, 79, 84, 88], .09), 0, .3)
put(sfx, cracks['g'] + .05, boom(1.4, 90), 0, .25)
for s in ['L4', 'L5', 'L6', 'L7']:
    put(sfx, L[s]['start'] + .55, thud(.7), 0, .5); put(sfx, L[s]['start'] - .05, whoosh(.45), -.3, .12)
# torcida
d = 3.0; n = int(d * SR); tt = np.arange(n) / SR
cheer = lp_fast(hp_fast(noise(d), 400), 3500) * (.6 + .4 * np.sin(2 * np.pi * 3.1 * tt) * np.sin(2 * np.pi * 1.3 * tt)) * np.sin(np.pi * tt / d) ** .5
put(sfx, at('L7', .44) - .1, cheer, 0, .22)
for j in range(14): put(sfx, at('L7', .44) + rng.uniform(0, 2.4), hp_fast(noise(.02), 2000) * env(int(.02 * SR), a=.0005, d=.004), rng.uniform(-.8, .8), .25)
# transições
put(sfx, L['L3']['start'] - .2, whoosh(.7), .3, .18)
put(sfx, L['L9']['start'] - .3, whoosh(.9, True), 0, .2)
put(sfx, at('L9', .78), boom(2.2, 55), 0, .6)
put(sfx, L['L11']['start'] - .4, whoosh(1.0, True), 0, .16)
put(sfx, L['L13']['start'] - .25, whoosh(.6), 0, .16)
# máquina treme
d = 50.07 - 48.94; n = int(d * SR); tt = np.arange(n) / SR
rum = lp_fast(noise(d), 180) * 2.5 + hp_fast(noise(d), 1500) * (np.sin(2 * np.pi * 22 * tt) > .3) * .25
put(sfx, 48.94, rum * np.clip(tt / .2, 0, 1) * np.clip((d - tt) / .1, 0, 1), 0, .4)
put(sfx, 50.62, boom(2.8, 65), 0, .95)
put(sfx, 50.62, thud(1.0), 0, .6)
# fumaça + breu
put(sfx, cracks['b'] + .02, lp_fast(noise(1.0), 900) * env(int(SR), a=.02, d=.35), 0, .35)
# passos dos guardas
for j, tb in enumerate(np.arange(at('L20', .45), 68.0, .19)):
    put(sfx, tb + rng.uniform(0, .03), thud(.5 + .5 * min(1, j / 8)), rng.uniform(-.5, .5), .3)
put(sfx, 70.35, whoosh(.5), 0, .3)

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
