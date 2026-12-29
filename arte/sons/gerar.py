"""Gera jogo/som/: efeitos em WAV, musica e efeito comprido em Ogg. Uso: python gerar.py [nomes ou comeco de nome] [--saida PASTA] [--falta]"""
import argparse, os, struct, subprocess, sys, tempfile, time
import numpy as np
import efeitos, efeitos_obra, efeitos_vila, estacoes_e_festas, musicas, vozes
from sintese import SR, filtra, pa, pb, pontas, quadros, segura, volume, volume_medio
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'som'))
CURTOS = {**efeitos.EFEITOS, **efeitos_vila.EFEITOS, **efeitos_obra.EFEITOS, **vozes.VOZES}
LACOS = {**efeitos.LACOS, **efeitos_vila.LACOS, **efeitos_obra.LACOS}
LONGOS = {**musicas.MUSICAS, **estacoes_e_festas.MUSICAS}
ALVO = {**efeitos.ALVO, **efeitos_vila.ALVO, **efeitos_obra.ALVO, **vozes.ALVO, **musicas.ALVO, **estacoes_e_festas.ALVO}
EM_OGG = efeitos_vila.LONGOS + efeitos_obra.LONGOS + tuple(efeitos_vila.LACOS) + tuple(efeitos_obra.LACOS) + tuple(n for n in vozes.VOZES if not n[-1].isdigit())      # raro e comprido, laco novo, risada e susto: mono, dez vezes menor
QUALIDADE = {**{n: 3 for n in [*musicas.MUSICAS, *EM_OGG]}, **{n: 1 for n in estacoes_e_festas.MUSICAS}, 'ambiente_dia': 1, 'ambiente_noite': 1}                       # Vorbis -q
EM_32 = 32000                                                     # os Ogg novos: 11% menores que em 44,1 kHz e com menos erro, medido em musica_dia
MEIA = [n for n in [*efeitos_vila.EFEITOS, *efeitos_obra.EFEITOS, *vozes.VOZES] if n not in EM_OGG]                                      # estes podem ir em 22 kHz, se nao perderem nada (ver taxa_de)
# Como a Godot deve importar os lacos; o resto dos campos ela completa. Nos demais WAV vale o padrao dela (QOA).
IMPORTA = {'.ogg': '[remap]\n\nimporter="oggvorbisstr"\ntype="AudioStreamOggVorbis"\n\n[params]\n\nloop=true\n',
           'ogg_sem_laco': '[remap]\n\nimporter="oggvorbisstr"\ntype="AudioStreamOggVorbis"\n\n[params]\n\nloop=false\n',
           '.wav': '[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\ncompress/mode=0\n'}       # sem compressao: em QOA a volta do laco estala de leve


def acerta(x, alvo, medir, aperto=5.0):
    """Leva ao volume pedido. Pico nunca passa de -3 dBFS, e o limite macio nunca aperta mais que `aperto` dB."""
    x = x / np.abs(x).max(); y = x; g = 1.0; maximo = .708 * 10 ** (aperto / 20)
    for _ in range(12):
        y = segura(x * g); d = alvo - medir(y)
        if abs(d) < .03 or (g >= maximo and d > 0): break
        g = min(g * 10 ** (d / 20), maximo)
    return y


def arquivo(n): return n + ('.ogg' if n in LONGOS or n in EM_OGG else '.wav')


def reamostra(x, taxa):
    """Pela frequencia: exato para o que da a volta, e para o que comeca e termina em zero."""
    if taxa == SR: return x
    m = round(len(x) * taxa / SR); return np.fft.irfft(np.fft.rfft(x, axis=0)[:m // 2 + 1], m, axis=0) * m / len(x)


def apara(x):
    """Corta o rabo que ninguem ouve: tudo depois da ultima amostra a 46 dB do pico, mais 40 ms para apagar."""
    k = np.flatnonzero(np.abs(x) > np.abs(x).max() / 200)[-1]; return x[:min(len(x), k + quadros(.04))]


def taxa_de(n, x):
    """Metade das amostras quando acima de 10 kHz sobra menos de um decimo de milesimo da energia."""
    p = np.abs(np.fft.rfft(x)) ** 2; return 22050 if n in MEIA and p[int(10000 * len(x) / SR):].sum() < 1e-4 * p.sum() else SR


def wav(caminho, x, laco=False, taxa=SR):
    x = reamostra(x, taxa); x = x[:, None] if x.ndim == 1 else x; n = len(x)
    if laco: x = np.vstack([x, x[:1]])                            # a Godot para uma amostra antes do fim marcado: vai uma a mais, igual a primeira
    d = np.round(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes(); c = x.shape[1]
    s = struct.pack('<4sI15I', b'smpl', 60, 0, 0, round(1e9 / taxa), 60, 0, 0, 0, 1, 0, 0, 0, 0, n, 0, 0) if laco else b''      # o laco vai escrito no arquivo
    with open(caminho, 'wb') as f:
        f.write(struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36 + len(d) + len(s), b'WAVE', b'fmt ', 16, 1, c, taxa, taxa * c * 2, c * 2, 16, b'data', len(d)) + d + s)


def ogg(caminho, x, q, taxa=SR):
    with tempfile.TemporaryDirectory() as t:
        w = os.path.join(t, 'x.wav'); wav(w, x, taxa=taxa)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-map_metadata', '-1', '-c:a', 'libvorbis', '-q:a', str(q), '-flags:a', '+bitexact', '-fflags', '+bitexact', '-serial_offset', '7', caminho], check=True)


def importa(caminho, jeito=None):
    if not os.path.exists(caminho + '.import'): open(caminho + '.import', 'w').write(IMPORTA[jeito or caminho[-4:]])


def main():
    a = argparse.ArgumentParser(); a.add_argument('nomes', nargs='*'); a.add_argument('--saida', default=SAIDA); a.add_argument('--falta', action='store_true', help='so o que ainda nao existe'); a = a.parse_args(); os.makedirs(a.saida, exist_ok=True)
    def quer(n): return (not a.nomes or any(n.startswith(p) for p in a.nomes)) and not (a.falta and os.path.exists(os.path.join(a.saida, arquivo(n))))
    for n, f in {**CURTOS, **LACOS}.items():
        if not quer(n): continue
        laco = n in LACOS; c = os.path.join(a.saida, arquivo(n)); x = filtra(f(), pa(45), pb(9000), volta=laco); x = np.roll(x, quadros(.12)) if laco else x
        x = x if laco or n in efeitos.EFEITOS else apara(x); x = acerta(x, ALVO.get(n, efeitos.PADRAO), volume); x = x if laco else pontas(x, .0008, .012 if n in vozes.VOZES else .03)
        if n in EM_OGG and not laco: x = np.pad(x, (quadros(.006), quadros(.01)))      # o Vorbis espalha um tiquinho para tras da batida
        if n in EM_OGG: ogg(c, x, QUALIDADE[n], EM_32); importa(c, None if laco else 'ogg_sem_laco')
        else: wav(c, x, laco, taxa_de(n, x))
        if laco: importa(c)
    for n, f in LONGOS.items():
        if not quer(n): continue
        t = time.time(); x = np.roll(f(), quadros(.05), 0)                      # a emenda cai no silencio antes da primeira nota
        c = os.path.join(a.saida, arquivo(n)); ogg(c, acerta(x, ALVO[n], volume_medio), QUALIDADE[n], SR if n in musicas.MUSICAS else EM_32); importa(c); print(f'{n}: {len(x) / SR:.1f} s de som, {os.path.getsize(c) // 1024} KB, em {time.time() - t:.0f} s', flush=True)


if __name__ == '__main__': main()
