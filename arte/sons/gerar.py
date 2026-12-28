"""Gera jogo/som/: efeitos em WAV e musica em Ogg. Uso: python gerar.py [nomes ou comeco de nome] [--saida PASTA]"""
import argparse, os, struct, subprocess, sys, tempfile, time
import numpy as np
import efeitos, musicas
from sintese import SR, filtra, pa, pb, pontas, quadros, segura, volume, volume_medio
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, '..', '..', 'jogo', 'som'))
QUALIDADE = dict(ambiente_dia=1, ambiente_noite=1)                # Vorbis -q; as musicas usam 3
# Como a Godot deve importar os lacos; o resto dos campos ela completa. Nos demais WAV vale o padrao dela (QOA).
IMPORTA = {'.ogg': '[remap]\n\nimporter="oggvorbisstr"\ntype="AudioStreamOggVorbis"\n\n[params]\n\nloop=true\n',
           '.wav': '[remap]\n\nimporter="wav"\ntype="AudioStreamWAV"\n\n[params]\n\ncompress/mode=0\n'}       # sem compressao: em QOA a volta do laco estala de leve


def acerta(x, alvo, medir, aperto=5.0):
    """Leva ao volume pedido. Pico nunca passa de -3 dBFS, e o limite macio nunca aperta mais que `aperto` dB."""
    x = x / np.abs(x).max(); y = x; g = 1.0; maximo = .708 * 10 ** (aperto / 20)
    for _ in range(12):
        y = segura(x * g); d = alvo - medir(y)
        if abs(d) < .03 or (g >= maximo and d > 0): break
        g = min(g * 10 ** (d / 20), maximo)
    return y


def wav(caminho, x, laco=False):
    x = x[:, None] if x.ndim == 1 else x; n = len(x)
    if laco: x = np.vstack([x, x[:1]])                            # a Godot para uma amostra antes do fim marcado: vai uma a mais, igual a primeira
    d = np.round(np.clip(x, -1, 1) * 32767).astype('<i2').tobytes(); c = x.shape[1]
    s = struct.pack('<4sI15I', b'smpl', 60, 0, 0, round(1e9 / SR), 60, 0, 0, 0, 1, 0, 0, 0, 0, n, 0, 0) if laco else b''      # o laco vai escrito no arquivo
    with open(caminho, 'wb') as f:
        f.write(struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36 + len(d) + len(s), b'WAVE', b'fmt ', 16, 1, c, SR, SR * c * 2, c * 2, 16, b'data', len(d)) + d + s)


def ogg(caminho, x, q):
    with tempfile.TemporaryDirectory() as t:
        w = os.path.join(t, 'x.wav'); wav(w, x)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-map_metadata', '-1', '-c:a', 'libvorbis', '-q:a', str(q), '-flags:a', '+bitexact', '-fflags', '+bitexact', '-serial_offset', '7', caminho], check=True)


def importa(caminho):
    if not os.path.exists(caminho + '.import'): open(caminho + '.import', 'w').write(IMPORTA[caminho[-4:]])


def main():
    a = argparse.ArgumentParser(); a.add_argument('nomes', nargs='*'); a.add_argument('--saida', default=SAIDA); a = a.parse_args(); os.makedirs(a.saida, exist_ok=True)
    quer = lambda n: not a.nomes or any(n.startswith(p) for p in a.nomes)
    for n, f in {**efeitos.EFEITOS, **efeitos.LACOS}.items():
        if not quer(n): continue
        laco = n in efeitos.LACOS; c = os.path.join(a.saida, n + '.wav'); x = filtra(f(), pa(45), pb(9000), volta=laco); x = np.roll(x, quadros(.12)) if laco else x
        x = acerta(x, efeitos.ALVO.get(n, efeitos.PADRAO), volume); wav(c, x if laco else pontas(x, .0008, .03), laco)
        if laco: importa(c)
    for n, f in musicas.MUSICAS.items():
        if not quer(n): continue
        t = time.time(); x = np.roll(f(), quadros(.05), 0)                      # a emenda cai no silencio antes da primeira nota
        c = os.path.join(a.saida, n + '.ogg'); ogg(c, acerta(x, musicas.ALVO[n], volume_medio), QUALIDADE.get(n, 3)); importa(c); print(f'{n}: {time.time() - t:.0f} s')


if __name__ == '__main__': main()
