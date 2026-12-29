"""Mede tudo que esta em jogo/som/ e desenha os espectrogramas. Uso: python conferir.py [--som PASTA] [--imagens PASTA] [--godot CAMINHO]
Com --godot, toca cada laco por dentro da Godot, num projeto descartavel, e mede a emenda como ela sai no jogo."""
import argparse, os, re, shutil, struct, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import conversa, efeitos, estacoes_e_festas, gerar, musicas, vozes
from gerar import SAIDA, arquivo
from sintese import SR, _peso, filtra, midi, pa, quadros, volume, volume_medio
LACOS = list(gerar.LACOS); CURTOS = list(gerar.CURTOS) + LACOS; LONGOS = list(gerar.LONGOS); PARTITURAS = {**musicas.PARTITURAS, **estacoes_e_festas.PARTITURAS}
VELHOS = {*efeitos.EFEITOS, *efeitos.LACOS, *musicas.MUSICAS}                     # os da V0
DURA = dict({n: (.055, .145) for n in vozes.VOZES if n[-1].isdigit()}, **{n: (.2, 1.1) for n in vozes.VOZES if not n[-1].isdigit()}, **{n: (60, 90) for n in LONGOS if n.startswith('musica_dia')}, **{n: (36, 60) for n in LONGOS if n.startswith(('musica_f', 'musica_d')) and not n.startswith('musica_dia')},
            **{n: (15, 25) for n in LONGOS if n.startswith('ambiente')}, **{n: (2, 4) for n in LACOS})
DURA.update(presente=(1.1, 1.5), subiu_nivel=(1.4, 1.9), terra_revive=(3, 3.6), estacao=(2.2, 2.8), morador_chegou=(2.4, 3.1), conquista=(2.2, 2.9), grandao_cai=(2, 2.7), pedido_feito=(1, 1.4), poeira_voa=(.8, 1.1), bater_palma_1=(.8, 1.1), bater_palma_2=(.8, 1.1), arvore_cai=(2, 2.6), assobio_joao=(1.5, 2), casa_cresce=(1.6, 2.2), cuco=(.7, 1.05), musica_grandao=(36, 60),
            pesquisa=(1.1, 1.4), dormir=(1.4, 1.7), acordar=(1.4, 1.7), aviso=(1.4, 1.7), defendeu=(1.8, 2.3), estrago=(1.8, 2.3), fim=(4, 6), moinho_laco=(2, 3), forno_laco=(2, 3), musica_dia=(60, 90), musica_noite=(40, 60), musica_ataque=(40, 60), musica_fim=(30, 45), ambiente_dia=(15, 25), ambiente_noite=(15, 25))
erros = []


def le(c):
    if c.endswith('.wav'):
        with wave.open(c) as f: assert f.getframerate() in (SR, 22050) and (f.getnchannels(), f.getsampwidth()) == (1, 2), c; taxa = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), '<i2')[:, None] / 32768
    else:
        canais, taxa = struct.unpack('<BI', open(c, 'rb').read(64)[39:44]); assert taxa in (SR, 32000), (c, taxa)                # o cabecalho Vorbis comeca no byte 28
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-f', 'f32le', '-'], capture_output=True, check=True).stdout; x = np.frombuffer(r, '<f4').reshape(-1, canais).astype(float)
    n = round(len(x) * SR / taxa); return x if taxa == SR else np.fft.irfft(np.fft.rfft(x, axis=0), n, axis=0) * n / len(x)      # tudo para 44,1 kHz, dando a volta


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
    for n, p in PARTITURAS.items():
        cifra = p['cifra'].split(); T = p['tempos']; forte = (0, 2) if T == 4 else (0,); vozes_ = [v for v in p if isinstance(p[v], str) and v != 'cifra']; escala = p.get('escala', {0, 2, 4, 5, 7, 9, 11})
        for v in vozes_:
            L = musicas.linhas(p[v]); ruim(len(L) != len(cifra), n, v, len(L), 'compassos para', len(cifra), 'acordes'); usadas = fracas = 0
            for c, (notas, a) in enumerate(zip(L, cifra)):
                t = 0; ac = {midi(k) % 12 for k in musicas.CORDAS[a].split()}
                for nota, d in notas:
                    if nota != '-':
                        m = midi(nota) % 12; usadas += 1; choca = any((m - k) % 12 in (1, 11) for k in ac); ruim(m not in escala | ac, n, v, 'compasso', c + 1, nota, 'fora da escala')
                        ruim(choca and t in forte, n, v, 'compasso', c + 1, 'tempo', t + 1, nota, 'choca com', a); fracas += choca
                    t += d
                ruim(abs(t - T) > 1e-6, n, v, 'compasso', c + 1, 'tem', t, 'tempos')
            print(f'{n:14} {v:8} {len(L)} compassos, {usadas} notas, {sum(d for l in L for k, d in l if k == "-") / (len(L) * T) * 100:.0f}% de pausa, {fracas} passagens de semitom em tempo fraco')
        def soa(v): return {(c, round(t0 + s, 2)): m for c, l in enumerate(musicas.linhas(p[v])) for (m, d), t0 in zip(l, np.cumsum([0] + [d for _, d in l])) if m != '-' for s in np.arange(0, d, .5)}
        for i, v in enumerate(vozes_):                                                            # duas vozes ao mesmo tempo
            for w in vozes_[:i]:
                a, b = soa(v), soa(w)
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
        shutil.copytree(som, os.path.join(t, 'som')); open(os.path.join(t, 'project.godot'), 'w').write('config_version=5\n'); open(os.path.join(t, 'laco.gd'), 'w').write(ROTEIRO); nomes = [arquivo(n) for n in LACOS + LONGOS]
        for extra in (['--import'], ['-s', 'laco.gd', '--', *nomes]): subprocess.run([godot, '--headless', '--path', t, *extra], capture_output=True, timeout=300)
        for n in nomes:
            g = np.frombuffer(open(os.path.join(t, n + '.raw'), 'rb').read(), '<f4').reshape(-1, 2).astype(float).mean(1); N = len(le(os.path.join(som, n))) - n.endswith('.wav'); m = 8000; ruim(len(g) < 2 * N, n, 'nao deu a volta na Godot')
            volta = min(range(N - 600, N + 601), key=lambda P: ((g[30000:30000 + m] - g[30000 + P:30000 + P + m]) ** 2).sum()); d, q = np.abs(np.diff(g[:2 * N])), np.abs(np.diff(g[:2 * N], 2)); e = slice(N - 40, N + 40); a, b = (d < d[e].max()).mean() * 100, (q < q[e].max()).mean() * 100
            print(f'{n:20} volta com {volta - N:+d} amostras; maior pulo perto da emenda {db(d[e].max()):.0f} dB, percentil {a:.1f}; quina {db(q[e].max()):.0f} dB, percentil {b:.1f}'); ruim(abs(volta - N) > 2 + 1.5e-5 * N * (n.endswith('.ogg') and n[:-4] not in VELHOS) or max(a, b) > 99.9, n, 'emenda na Godot')      # em 32 kHz a Godot anda 0,001% mais devagar: arredonda o passo, nao e buraco


def pontas_mudas(x):
    """Milissegundos de silencio antes e depois do som (40 dB abaixo do pico dele)."""
    e = np.abs(x).max(1); k = np.flatnonzero(e > e.max() / 100); return k[0] / SR * 1000, (len(e) - 1 - k[-1]) / SR * 1000


def retrato(x):
    """Em que uma voz difere da outra: altura do brilho, tamanho da silaba e quanto ela treme."""
    y = x[:, 0]; X = np.abs(np.fft.rfft(y, 2 ** 15)) ** 2; f = np.arange(len(X)) * SR / 2 ** 15; return np.log2((X * f).sum() / X.sum())


def conversas(sons):
    """O tagarelar de cada vizinho, como sai do Som.falar: volume parecido entre eles e acima da musica encolhida."""
    print(f'{"quem fala":12}{"tom Hz":>7}{"brilho":>8}{"silabas/s":>10}{"letras/s":>9}{"90 letras":>10}{"medio":>7}{"celular":>8}{"pico":>6}'); tab = conversa.tabela(); fotos = []; marcas = {}
    ruim(set(tab) != set(vozes.BICHOS), 'FALAS e BICHOS com vizinhos diferentes')
    for q, b in vozes.BICHOS.items():
        sil = [sons[f'voz_{q}_{k}'][:, 0] for k in (1, 2, 3, 4)]; x, quando = conversa.tagarela(q, sil); dur = 90 / tab[q]['letras']; m, c = volume_medio(x), volume_medio(filtra(x, pa(400, 2))); br = np.mean([retrato(v[:, None]) for v in sil]); marcas[q] = np.array([12 * np.log2(b['f0'] / 100) / 3, br * 12 / 3, 6 * np.log2(tab[q]['passo'] / .1), 5 * b.get('rouco', 0), b.get('pulsa', (0, 0))[0] / 5, 6 * ('bico' in b), 20 * b.get('ar', 0), 60 * b.get('treme', (0, 0))[1]])
        print(f'{q:12}{b["f0"]:7}{2 ** br:8.0f}{len(quando) / dur:10.1f}{tab[q]["letras"]:9.0f}{dur:9.1f}s{m:7.1f}{c:8.1f}{db(np.abs(x).max()):6.1f}'); ruim(not -25.5 < m < -21.5, q, 'conversa em', round(m, 1), 'LUFS'); ruim(not 1.5 < dur < 6, q, 'demora', dur, 's para 90 letras')
        fotos += [(q, x[:quadros(2.6), None]), (q + ': ri, susto', np.vstack([sons[f'voz_{q}_ri'], np.zeros((4000, sons[f'voz_{q}_ri'].shape[1])), sons[f'voz_{q}_susto']]).mean(1, keepdims=True))]
    d = sorted((float(np.linalg.norm(marcas[a] - marcas[b])), a, b) for a in marcas for b in marcas if a < b); print('mais parecidos:', ', '.join(f'{a} e {b} ({v:.1f})' for v, a, b in d[:4]), '\n'); ruim(d[0][0] < 2, 'vozes parecidas demais', d[0]); return fotos


def main():
    a = argparse.ArgumentParser(); a.add_argument('--som', default=SAIDA); a.add_argument('--imagens', default='/tmp/sons'); a.add_argument('--godot'); a = a.parse_args(); os.makedirs(a.imagens, exist_ok=True); sons = {}; velho = novo = 0
    print(f'{"som":22}{"s":>7}{"pico":>7}{"alto":>7}{"medio":>7}{"celular":>8}{">5k %":>7}{"ataque":>8}{"KB":>6}   pontas ou emenda'); ref = []
    for n in CURTOS + LONGOS:
        c = os.path.join(a.som, arquivo(n)); x = le(c); sons[n] = x; dur = len(x) / SR; kb = os.path.getsize(c) / 1024; velho += kb * (n in VELHOS); novo += kb * (n not in VELHOS)
        laco = n in LONGOS or n in LACOS; pico = db(np.abs(x).max()); alto = volume(x); medio = ebur(c) if dur >= 1 else float('nan'); cel = volume(filtra(x, pa(400, 2))) - volume(x); ag = agudo(x)
        env = np.abs(x).max(1); at = np.argmax(env > .5 * env.max()) / SR * 1000; m, M = DURA.get(n, (.05, 1.0)); ruim(not m <= dur <= M, n, f'dura {dur:.2f} s'); ruim(pico > -1.5, n, f'pico {pico:.1f}'); ruim(ag > 1.5, n, f'{ag:.1f}% acima de 5 kHz')
        if laco: p, q = emenda(x); fim = f'pulo {p:.0f}%, quina {q:.0f}%'; ruim(max(p, q) > 99, n, 'emenda', fim)
        else: b = max(env[0], env[-1]); e, d = pontas_mudas(x); fim = f'{db(b):.0f} dB, silencio {e:.0f} e {d:.0f} ms'; ruim(b > .002, n, 'comeca ou termina fora do zero'); ruim(e > 35, n, f'demora {e:.0f} ms para comecar'); ruim(d > 150 and n not in VELHOS, n, f'{d:.0f} ms mudos no fim'); ref.append(alto)
        if c.endswith('.ogg') or laco: ruim((f'loop={str(laco).lower()}' if c.endswith('.ogg') else 'compress/mode=0') not in open(c + '.import').read(), n, '.import errado')
        if n in LONGOS: ruim(abs(medio - gerar.ALVO[n]) > .6, n, 'volume', medio)
        elif n not in VELHOS: ruim(abs(alto - gerar.ALVO.get(n, efeitos.PADRAO)) > 1.2, n, 'volume', round(alto, 1), 'e nao', gerar.ALVO.get(n, efeitos.PADRAO))
        print(f'{n:22}{dur:7.2f}{pico:7.1f}{alto:7.1f}{medio:7.1f}{cel:8.1f}{ag:7.2f}{at:8.0f}{kb:6.0f}   {fim}')
    print(f'V0: {velho / 1024:.2f} MB; V1: mais {novo / 1024:.2f} MB; volume dos efeitos: de {min(ref):.1f} a {max(ref):.1f} LUFS\n'); ruim(novo > 6.3 * 1024, 'passou de 6 MB'); fotos = conversas(sons); harmonia()
    def tira(l): return [(n, sons[n]) for n in l]
    desenha(tira([n for n in CURTOS if n in VELHOS]), os.path.join(a.imagens, 'efeitos.png'), 190, 120, 8, 0); desenha(tira([n for n in CURTOS if n not in VELHOS and n not in vozes.VOZES]), os.path.join(a.imagens, 'efeitos_vila.png'), 230, 130, 7, 0)
    desenha(fotos, os.path.join(a.imagens, 'vozes.png'), 420, 150, 4, 0); desenha(tira(LONGOS), os.path.join(a.imagens, 'musicas.png'), 1500, 170, 1, 0)
    if a.godot: print(); na_godot(a.godot, a.som)
    print('\n' + ('\n'.join('RUIM: ' + e for e in erros) or 'tudo certo'))


if __name__ == '__main__': main()
