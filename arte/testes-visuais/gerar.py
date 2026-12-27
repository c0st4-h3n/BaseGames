"""Gera os 5 testes de estilo.

Uso:  python gerar.py [estilo ...] [--rapido] [--saida PASTA]
Precisa do modulo do Blender (pip install bpy pillow numpy) ou:
      blender -b -P gerar.py -- [estilo ...]
"""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import bpy
import base as B, cena as C, voxel as X
from base import Estilo

NATURAL = dict(
    grama='#7DB84B', grama2='#8FC655', grama_luz='#A5D668', caminho='#D9B07A', areia='#E8CF9E', terra='#7A4E32', terra2='#9A6846',
    agua='#4FB3D9', agua_luz='#A9E4F2', pedra='#A3A5A8', tronco='#7B5236', copa='#4C9A46', copa_luz='#74BD55', copa2='#2F7F4B', copa2_luz='#4FA35C',
    ipe='#F6C22F', ipe_luz='#FFDF6B', manga='#F0793A', madeira='#8A5A36', madeira2='#B98250', metal='#AEB9C4', metal2='#5E6B78', borracha='#363B42', ouro='#E9B43A',
    cal='#F6EEDD', telha='#C9603A', telha2='#B04E2E', tijolo='#A8553F', azul='#2F6DB0', azul2='#4C8FD0', vidro='#A8DDEB',
    pele='#B97A50', cabelo='#3A241B', camisa='#E4573D', jeans='#3E68A8', jeans2='#5681C0', bota='#5C3A27', palha='#EFCB6C', vermelho='#D63B34', olho='#22191A', branco='#FFFFFF',
    bochecha='#D9755A', boca='#8C3B34', vaca='#FBF6EC', vaca2='#3B2E2C', rosa='#F2A7A2', chifre='#E9DCC0', flor='#EE7FA8',
    milho_folha='#5FA83C', verde_claro='#B6DB6A', verde_folha='#3F8F3E', amarelo='#FFD23F', laranja='#F08A24', laranja2='#DD7418', repolho='#7CC28A',
    _linha='#2B1B2E', _sombra='#7A7AA8')

ESTILOS = {
    '1_lowpoly': Estilo('Low poly', 'lowpoly', dict(NATURAL, grama='#86B049', grama_luz='#A8C95A', copa='#5E9A3F', copa2='#3E7D45', caminho='#D8A86C', agua='#3FA7C9'),
                        segs=6, liso=False, irregular=.07,
                        corpo=dict(perna=.62, tronco=.6, raio=.25, cabeca=.25, membro=.085, olho=.13)),
    '2_cartoon': Estilo('Cartoon com contorno', 'toon', dict(NATURAL, grama='#79C74D', grama2='#8AD45A', grama_luz='#B4EB72', copa='#3FAE55', copa_luz='#74D468', copa2='#239063', copa2_luz='#43B676', caminho='#EBC184', agua='#3EB8EA', agua_luz='#D6F6FF', camisa='#F2503B', jeans='#3A72CC', telha='#E2643B', _sombra='#8079B4'),
                        segs=28, contorno=.026,
                        corpo=dict(perna=.56, tronco=.56, raio=.24, cabeca=.32, membro=.08, olho=.17)),
    '3_voxel': Estilo('Voxel', 'voxel', dict(NATURAL, agua_luz='#6CC4E4')),
    '4_massinha': Estilo('Massinha', 'massinha', dict(NATURAL, grama='#8CC465', grama2='#9BD072', grama_luz='#A9DA7E', copa='#5BAA62', copa2='#3E9270', ipe='#FFCB45', caminho='#EBC596', agua='#5CC3E0', cal='#FFF4E2', telha='#E07A55', telha2='#CC6545', azul='#4A8CC9', azul2='#76B2E3', terra='#8F5E42', jeans='#4F80C4', camisa='#F0694F', madeira='#A06C45', madeira2='#CD9763'),
                         segs=28, bevel=.045, bevseg=4,
                         corpo=dict(perna=.36, tronco=.5, raio=.29, cabeca=.42, membro=.115, olho=.125)),
    '5_pixel3d': Estilo('Pixel 3D', 'pixel', dict(NATURAL, grama='#6FA944', grama2='#7DB64A', grama_luz='#9CCB55', copa='#3F8B47', copa_luz='#6DB04E', copa2='#2B7049', copa2_luz='#4A9455', caminho='#D6A66A', _sombra='#8280AE'),
                        segs=16,
                        corpo=dict(perna=.48, tronco=.56, raio=.27, cabeca=.36, membro=.1, olho=.19)),
}
LUZ = {   # sol (forca, cor, angulo, altura) | ceu (cor, forca) | tom
    'lowpoly': ((4.6, (1, .88, .7), 2.5, 38), ('#B5CCF2', .85), 'AgX', 'AgX - Medium High Contrast'),
    'toon': ((3.3, (1, .97, .88), 0, 37), ('#000000', 0), 'Standard', 'None'),
    'voxel': ((4.2, (1, .93, .8), 6, 42), ('#CFE0FF', .75), 'AgX', 'AgX - Medium High Contrast'),
    'massinha': ((3.0, (1, .94, .85), 14, 50), ('#FFF1E0', .75), 'AgX', 'AgX - Medium High Contrast'),
    'pixel': ((3.7, (1, .92, .78), 0, 37), ('#000000', 0), 'Standard', 'None'),
}
CHAPADO = ('toon', 'pixel')


def cena_do(chave, rapido):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = ESTILOS[chave]; e.mats = {}
    B.usar(e)
    (X if e.tipo == 'voxel' else C).montar()
    s, c, vt, look = LUZ[e.tipo]
    C.sol(s[0], s[1], s[2], alt=s[3]); C.ceu(*c)
    sc = bpy.context.scene
    lc = bpy.context.view_layer.layer_collection.children['ASSETS']
    lc.exclude = True                 # os originais ficam guardados; a cena usa instancias
    orto = e.tipo == 'pixel'
    jogo = C.camera('Camera do jogo', (.1, .75, .4), 43, 30, 15.6, orto=orto)
    perto = C.camera('Camera de perto', (-2.2, -1.5, .92), 17, 11, 5.3, giro=4, orto=orto)
    if e.tipo == 'massinha':          # desfoque de miniatura
        for cam, f in ((jogo, .1), (perto, .7)):
            eixo = cam.rotation_euler.to_matrix() @ B.V((0, 0, -1))
            cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = f
            cam.data.dof.focus_distance = (B.V((*C.HEROI, 1)) - cam.location).dot(eixo)
    sc.camera = jogo
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02
    cy.samples = 24 if rapido else (64 if e.tipo in CHAPADO else 96)
    cy.use_denoising = e.tipo not in CHAPADO
    cy.transparent_max_bounces = 48
    if e.tipo in CHAPADO: cy.max_bounces = 0
    else: cy.max_bounces = 5; cy.diffuse_bounces = 3
    sc.view_settings.view_transform = vt
    try: sc.view_settings.look = look
    except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 50 if rapido else 100
    return jogo, perto


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    rapido = '--rapido' in args
    saida = args[args.index('--saida') + 1] if '--saida' in args else os.path.join(AQUI, 'imagens')
    quais = [k for k in ESTILOS if any(a in k for a in args if not a.startswith('--') and a != saida)] or list(ESTILOS)
    os.makedirs(saida, exist_ok=True)
    for k in quais:
        t = time.time()
        cams = cena_do(k, rapido)
        if not rapido:
            os.makedirs(os.path.join(AQUI, 'blend'), exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(AQUI, 'blend', k + '.blend'), compress=True)
        for cam, suf in zip(cams, ('jogo', 'perto')):
            sc = bpy.context.scene; sc.camera = cam
            arq = os.path.join(saida, f'{k}_{suf}.png')
            if ESTILOS[k].tipo == 'pixel':
                import pixel; pixel.renderizar(arq)
            else:
                sc.render.filepath = arq; bpy.ops.render.render(write_still=True)
        print(f'== {k}: {time.time() - t:.0f}s', flush=True)


if __name__ == '__main__': main()
