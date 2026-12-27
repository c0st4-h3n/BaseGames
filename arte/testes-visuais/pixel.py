"""Pixel 3D: renderiza em 480x270 sem suavizar, traca contornos de 1 pixel
usando profundidade/objeto/normal, limita a paleta e amplia 4x."""
import os, tempfile
import bpy
import numpy as np
from PIL import Image

W, H, ESC, CORES = 480, 270, 4, 64


def _render(arq, exr):
    s = bpy.context.scene
    s.render.image_settings.file_format = 'OPEN_EXR' if exr else 'PNG'
    s.render.image_settings.color_depth = '32' if exr else '8'
    s.render.filepath = arq
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(arq, check_existing=False)
    if exr: im.colorspace_settings.name = 'Non-Color'
    a = np.empty(W * H * im.channels, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(H, W, im.channels)[::-1, :, :3].copy()
    bpy.data.images.remove(im)
    return a


def _mat(dados):
    m = bpy.data.materials.new('_passe'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out, em = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0], out.inputs[0])
    if dados == 'normal':
        nt.links.new(nt.nodes.new('ShaderNodeNewGeometry').outputs['Normal'], em.inputs[0])
    else:
        c = nt.nodes.new('ShaderNodeCombineColor')
        nt.links.new(nt.nodes.new('ShaderNodeCameraData').outputs['View Z Depth'], c.inputs[0])
        nt.links.new(nt.nodes.new('ShaderNodeObjectInfo').outputs['Random'], c.inputs[1])
        nt.links.new(c.outputs[0], em.inputs[0])
    return m


def paleta(c):
    """K-means com peso reduzido por area, para cores pequenas (flores, lenco) nao sumirem."""
    px = c.reshape(-1, 3)
    u, inv, n = np.unique((px * 31).round().astype(int), axis=0, return_inverse=True, return_counts=True)
    p, w = u / 31, n ** .45
    k = [int(w.argmax())]
    d = ((p - p[k[0]]) ** 2).sum(1)
    for _ in range(min(CORES, len(p)) - 1):
        k.append(int((d * w).argmax())); d = np.minimum(d, ((p - p[k[-1]]) ** 2).sum(1))
    m = p[k].copy()
    for _ in range(12):
        r = ((p[:, None] - m[None]) ** 2).sum(-1).argmin(1)
        for i in range(len(m)):
            if (r == i).any(): m[i] = np.average(p[r == i], axis=0, weights=w[r == i])
    return m[r][inv.reshape(-1)].reshape(c.shape)


def renderizar(arq):
    s, vl = bpy.context.scene, bpy.context.view_layer
    antes = (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.cycles.samples)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100
    s.cycles.filter_width = .01; s.cycles.samples = 16
    s.render.filter_size = .01
    with tempfile.TemporaryDirectory() as t:
        cor = _render(os.path.join(t, 'c.png'), False)
        s.cycles.samples = 1
        vl.material_override = _mat('id'); pid = _render(os.path.join(t, 'i.exr'), True)
        vl.material_override = _mat('normal'); nor = _render(os.path.join(t, 'n.exr'), True)
    vl.material_override = None
    s.render.image_settings.file_format = 'PNG'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.cycles.samples = antes
    z, oid = pid[..., 0], pid[..., 1]
    escuro, claro = np.zeros((H, W), bool), np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        z2, o2, n2 = (np.roll(a, (dy, dx), (0, 1)) for a in (z, oid, nor))
        dz = z2 - z
        escuro |= (dz > .16) & (np.abs(o2 - oid) > 1e-5)       # silhueta: vizinho esta atras
        escuro |= dz > .55
        if (dy, dx) in ((1, 0), (0, 1)):                       # quina voltada para a luz
            claro |= (np.abs(dz) < .1) & ((nor * n2).sum(-1) < .72) & (np.abs(o2 - oid) < 1e-5)
    c = cor.copy()
    c[claro] = np.clip(c[claro] * 1.13 + .03, 0, 1)
    c[escuro] = c[escuro] * np.array([.42, .36, .5])
    im = Image.fromarray((paleta(np.clip(c, 0, 1)) * 255).round().astype(np.uint8))
    im.resize((W * ESC, H * ESC), Image.Resampling.NEAREST).save(arq)
