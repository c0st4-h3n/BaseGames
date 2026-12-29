# põe as letras do jogo (Grenze e Grenze Gotisch, licença OFL) dentro da pasta web, para jogar sem internet. uso: letras.py PASTA_WEB
# Usado por pacote.sh. Sem rede nada muda e o jogo continua buscando as letras no Google.
import html, os, re, subprocess, sys

w = sys.argv[1]; p = os.path.join(w, 'index.html'); s = open(p).read()
m = re.search(r'<link rel="stylesheet" href="(https://fonts.googleapis.com/[^"]+)">', s)
if not m: sys.exit('não achei o endereço das letras em index.html')
# o navegador declarado faz o Google responder com woff2
baixa = lambda u: subprocess.run(['curl', '-fsS', '-m', '30', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36', u], capture_output=True, check=True).stdout
css = baixa(html.unescape(m[1])).decode(); pasta = os.path.join(w, 'fontes'); saida = []
blocos = [b for b in re.findall(r'/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})', css, re.S) if b[0] in ('latin', 'latin-ext')]
if not blocos: sys.exit('o Google respondeu sem letras')
arquivos = []
for i, (_, b) in enumerate(blocos):
    u = re.search(r'url\((https:[^)]+)\)', b)[1]; f = f'f{i}.woff2'; arquivos.append((f, baixa(u))); saida.append(b.replace(u, f))
os.makedirs(pasta, exist_ok=True)
for f, dados in arquivos: open(os.path.join(pasta, f), 'wb').write(dados)
open(os.path.join(pasta, 'fontes.css'), 'w').write('\n'.join(saida) + '\n')
s = s.replace(m[0], '<link rel="stylesheet" href="fontes/fontes.css">'); s = re.sub(r'<link rel="preconnect"[^>]*>\n?', '', s); open(p, 'w').write(s)
print(len(arquivos), 'arquivos de letra embutidos')
