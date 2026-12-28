"""Mede tudo que esta em jogo/som/ e desenha os espectrogramas. Uso: python conferir.py [--som PASTA] [--imagens PASTA] [--godot CAMINHO]
Com --godot, toca cada laco por dentro da Godot, num projeto descartavel, e mede a emenda como ela sai no jogo."""
import argparse, os, re, shutil, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import efeitos, musicas
from gerar import SAIDA
from sintese import SR, _peso, filtra, midi, pa, volume, volume_medio
CURTOS = list(efeitos.EFEITOS) + list(efeitos.LACOS); LONGOS = list(musicas.MUSICAS)
DURA = dict(pesquisa=(1.1, 1.4), dormir=(1.4, 1.7), acordar=(1.4, 1.7), aviso=(1.4, 1.7), defendeu=(1.8, 2.3), estrago=(1.8, 2.3), fim=(4, 6), moinho_laco=(2, 3), forno_laco=(2, 3), musica_dia=(60, 90), musica_noite=(40, 60), musica_ataque=(40, 60), musica_fim=(30, 45), ambiente_dia=(15, 25), ambiente_noite=(15, 25))
erros = []


def le(c):
    if c.endswith('.wav'):
        with wave.open(c) as f: assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (SR, 1, 2), c; return np.frombuffer(f.readframes(f.getnframes()), '<i2')[:, None] / 32768
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-f', 'f32le', '-ac', '2', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, '<f4').reshape(-1, 2).astype(float)


def ebur(c): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', c, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def db(v): return 20 * np.log10(max(v, 1e-9))
def ruim(cond, *t):
    if cond: erros.append(' '.join(map(str, t)))


def emenda(x):
    """Pulo e quina na emenda, comparados com o que o proprio som ja faz: percentil da diferenca dentro dele."""
    y = x.mean(1); d = np.abs(np.diff(y)); q = np.abs(np.diff(y, 2)); j = np.concatenate([y[-3:], y[:3]]); return (d < np.abs(np.diff(j))[2]).mean() * 100, (q < np.abs(np.diff(j, 2))[1:3].max()).mean() * 100


def agudo(x, f=5000):
    p = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1); k = int(f * len(x) / SR); return p[k:].sum() / p.sum() * 100


def desenha(itens, sai, larg, alto, cols, passo):
    f = ImageFont.load_default(); L = -(-len(itens) // cols); im = Image.new('RGB', (cols * (larg + 8), L * (alto + 22)), '#1b1522'); d = ImageDraw.Draw(im)
    cor = np.array([(12, 8, 24), (70, 25, 95), (170, 50, 90), (245, 130, 50), (255, 235, 160)], float); lim = 40 * (10000 / 40) ** (np.linspace(1, 0, alto))
    for i, (n, x) in enumerate(itens):
        y = x.mean(1); N = 2048; h = np.hanning(N); y = np.pad(y, N // 2); c = np.linspace(0, len(y) - N, larg).astype(int); S = np.abs(np.fft.rfft(np.stack([y[k:k + N] for k in c]) * h, axis=1)); S = 20 * np.log10(S + 1e-6); S -= S.max()
        S = S[:, np.clip((lim * N / SR).round().astype(int), 0, N // 2)].T; v = np.clip(1 + S / 70, 0, .999) * 4; k = v.astype(int); g = cor[k] + (cor[k + 1] - cor[k]) * (v - k)[..., None]
        X, Y = (i % cols) * (larg + 8), (i // cols) * (alto + 22); im.paste(Image.fromarray(g.astype('u1')), (X, Y + 16)); d.text((X + 2, Y + 2), f'{n}  {len(x) / SR:.2f} s', font=f, fill='#fff4e2')
        for hzs in (100, 300, 1000, 5000): yy = Y + 16 + int((1 - np.log(hzs / 40) / np.log(250)) * alto); d.line((X, yy, X + 5, yy), fill='#7ccbe6'); d.text((X + 7, yy - 6), str(hzs), font=f, fill='#7ccbe6')
    im.save(sai)


def harmonia():
    """Nota na escala, compasso que fecha e nenhum semitom contra o acorde em tempo forte."""
    escala = {0, 2, 4, 5, 7, 9, 11}
    for n, p in musicas.PARTITURAS.items():
        cifra = p['cifra'].split(); T = p['tempos']; forte = (0, 2) if T == 4 else (0,)
        for v in ('kalimba', 'marimba', 'assobio'):
            if v not in p: continue
            L = musicas.linhas(p[v]); ruim(len(L) != len(cifra), n, v, len(L), 'compassos para', len(cifra), 'acordes'); usadas = fracas = 0
            for c, (notas, a) in enumerate(zip(L, cifra)):
                t = 0; ac = {midi(k) % 12 for k in musicas.CORDAS[a].split()}
                for nota, d in notas:
                    if nota != '-':
                        m = midi(nota) % 12; usadas += 1; choca = any((m - k) % 12 in (1, 11) for k in ac); ruim(m not in escala | ({8} if a == 'E' else set()), n, v, 'compasso', c + 1, nota, 'fora da escala')
                        ruim(choca and t in forte, n, v, 'compasso', c + 1, 'tempo', t + 1, nota, 'choca com', a); fracas += choca
                    t += d
                ruim(abs(t - T) > 1e-6, n, v, 'compasso', c + 1, 'tem', t, 'tempos')
            print(f'{n:14} {v:8} {len(L)} compassos, {usadas} notas, {sum(d for l in L for k, d in l if k == "-") / (len(L) * T) * 100:.0f}% de pausa, {fracas} passagens de semitom em tempo fraco')
        if 'assobio' in p:                                                                         # duas vozes ao mesmo tempo
            def soa(v): return {(c, round(t0 + s, 2)): m for c, l in enumerate(musicas.linhas(p[v])) for (m, d), t0 in zip(l, np.cumsum([0] + [d for _, d in l])) if m != '-' for s in np.arange(0, d, .5)}
            a, b = soa('assobio'), soa('kalimba' if 'kalimba' in p else 'marimba')
            for k in a.keys() & b.keys(): ruim((midi(a[k]) - midi(b[k])) % 12 in (1, 11), n, k, a[k], b[k], 'vozes a um semitom')


ROTEIRO = '''extends SceneTree
func _init():
	for n: String in OS.get_cmdline_user_args():
		var s: AudioStream = load("res://som/" + n); var p := s.instantiate_playback(); p.start(0.0)
		var falta := int(s.get_length() * 2.3 * 44100); var tudo := PackedVector2Array()
		while falta > 0 and p.is_playing():
			var b := p.mix_audio(1.0, mini(falta, 4096))
			if b.is_empty(): break
			tudo.append_array(b); falta -= b.size()
		FileAccess.open("res://" + n + ".raw", FileAccess.WRITE).store_buffer(tudo.to_byte_array())
	quit()
'''


def na_godot(godot, som):
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(som, os.path.join(t, 'som')); open(os.path.join(t, 'project.godot'), 'w').write('config_version=5\n'); open(os.path.join(t, 'laco.gd'), 'w').write(ROTEIRO); nomes = [n + '.wav' for n in efeitos.LACOS] + [n + '.ogg' for n in LONGOS]
        for extra in (['--import'], ['-s', 'laco.gd', '--', *nomes]): subprocess.run([godot, '--headless', '--path', t, *extra], capture_output=True, timeout=300)
        for n in nomes:
            g = np.frombuffer(open(os.path.join(t, n + '.raw'), 'rb').read(), '<f4').reshape(-1, 2).astype(float).mean(1); N = len(le(os.path.join(som, n))) - n.endswith('.wav'); m = 8000; ruim(len(g) < 2 * N, n, 'nao deu a volta na Godot')
            volta = min(range(N - 600, N + 601), key=lambda P: ((g[30000:30000 + m] - g[30000 + P:30000 + P + m]) ** 2).sum()); d, q = np.abs(np.diff(g[:2 * N])), np.abs(np.diff(g[:2 * N], 2)); e = slice(N - 40, N + 40); a, b = (d < d[e].max()).mean() * 100, (q < q[e].max()).mean() * 100
            print(f'{n:20} volta com {volta - N:+d} amostras; maior pulo perto da emenda {db(d[e].max()):.0f} dB, percentil {a:.1f}; quina {db(q[e].max()):.0f} dB, percentil {b:.1f}'); ruim(volta != N or max(a, b) > 99.9, n, 'emenda na Godot')


def main():
    a = argparse.ArgumentParser(); a.add_argument('--som', default=SAIDA); a.add_argument('--imagens', default='/tmp/sons'); a.add_argument('--godot'); a = a.parse_args(); os.makedirs(a.imagens, exist_ok=True); sons = {}; total = 0
    print(f'{"som":15}{"s":>7}{"pico":>7}{"alto":>7}{"medio":>7}{"celular":>8}{">5k %":>7}{"ataque":>8}{"KB":>6}   pontas ou emenda'); ref = []
    for n in CURTOS + LONGOS:
        ext = '.ogg' if n in LONGOS else '.wav'; c = os.path.join(a.som, n + ext); x = le(c); sons[n] = x; dur = len(x) / SR; kb = os.path.getsize(c) / 1024; total += kb
        laco = n in LONGOS or n in efeitos.LACOS; pico = db(np.abs(x).max()); alto = volume(x); medio = ebur(c) if dur >= 1 else float('nan'); cel = volume(filtra(x, pa(400, 2))) - alto; ag = agudo(x)
        env = np.abs(x).max(1); at = np.argmax(env > .5 * env.max()) / SR * 1000; m, M = DURA.get(n, (.05, .96)); ruim(not m <= dur <= M, n, f'dura {dur:.2f} s'); ruim(pico > -1.5, n, f'pico {pico:.1f}'); ruim(ag > 1.5, n, f'{ag:.1f}% acima de 5 kHz')
        if laco: p, q = emenda(x); fim = f'pulo {p:.0f}%, quina {q:.0f}%'; ruim(max(p, q) > 99, n, 'emenda', fim)
        else: b = max(env[0], env[-1]); fim = f'{db(b):.0f} dB'; ruim(b > .002, n, 'comeca ou termina fora do zero'); ref.append(alto)
        if laco: ruim(('loop=true' if n in LONGOS else 'compress/mode=0') not in open(c + '.import').read(), n, '.import errado')
        if n in LONGOS: ruim(abs(medio - musicas.ALVO[n]) > .6, n, 'volume', medio)
        print(f'{n:15}{dur:7.2f}{pico:7.1f}{alto:7.1f}{medio:7.1f}{cel:8.1f}{ag:7.2f}{at:8.0f}{kb:6.0f}   {fim}')
    print(f'total {total / 1024:.2f} MB; volume dos efeitos: de {min(ref):.1f} a {max(ref):.1f} LUFS\n'); ruim(total > 6 * 1024, 'passou de 6 MB'); harmonia()
    itens = list(sons.items()); desenha([(n, x) for n, x in itens if n in CURTOS], os.path.join(a.imagens, 'efeitos.png'), 190, 120, 8, 0); desenha([(n, x) for n, x in itens if n in LONGOS], os.path.join(a.imagens, 'musicas.png'), 1500, 170, 1, 0)
    if a.godot: print(); na_godot(a.godot, a.som)
    print('\n' + ('\n'.join('RUIM: ' + e for e in erros) or 'tudo certo'))


if __name__ == '__main__': main()
