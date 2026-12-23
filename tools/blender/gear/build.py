"""Gera game/assets/models/gear_mage.glb e gear_assassin.glb.  uso: python3 tools/blender/gear/build.py [mage|assassin]"""
import sys, os, math, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from gl import *
import pack, mage, assassin
C3 = Matrix.Rotation(math.pi, 3, 'Z'); MODELS = os.path.abspath(os.path.join(HERE, '../../../game/assets/models'))

def materials():
    out = {}
    for n, metal, rough in (('mat_vc', 0, .85), ('mat_primary', 0, .9), ('mat_secondary', 0, .9), ('mat_metal', .6, .45), ('mat_glow', 0, 1)):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
        b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'
        nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        out[n] = m
    return out
def armature():   # identico ao de chars/build.py (mesmos nomes, ordem e repouso)
    ad = bpy.data.armatures.new('hero_rig'); ob = bpy.data.objects.new('hero_rig', ad); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    for b in rig.ORDER:
        p, h, t = rig.J[b]; e = ad.edit_bones.new(b); e.head = C3 @ h; e.tail = C3 @ t; e.roll = 0
        if p: e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob
def mesh(name, part, colors, mats, arm):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(C3 @ v[0]) for v in part.v], [], [f[0] for f in part.f])
    used = []
    for f in part.f:
        if f[1] not in used: used.append(f[1])
    for m in used: me.materials.append(mats[m])
    ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    for poly, f, cs in zip(me.polygons, part.f, colors):
        poly.material_index = used.index(f[1]); poly.use_smooth = f[3]
        for li, c in zip(poly.loop_indices, cs): ca.data[li].color_srgb = (*c, 1)
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); vg = {}
    for i, (_, w, _s) in enumerate(part.v):
        w = top4(w)
        for b, x in w.items():
            assert b in rig.J, b
            if b not in vg: vg[b] = ob.vertex_groups.new(name=b)
            vg[b].add([i], x, 'REPLACE')
    ob.parent = arm; ob.modifiers.new('Armature', 'ARMATURE').object = arm

def export(which, parts):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mats = materials(); arm = armature(); tot = 0
    for i, (n, p) in enumerate(parts.items()):
        weapon = n.startswith(('staff_', 'dagger_')); body = n.startswith(('robe_', 'garb_')); raw = p.tris()
        if not n.startswith('robe_'): cull(p, near=.06 if body else None)   # mantos: o avesso das mangas precisa ficar inteiro
        grad = (lambda q: lerp(.80, 1.06, max(0, min(1, (q.z - .1) / 1.3)))) if body else None
        cs = bake(p, [p], seed=i + 3, grad=grad, dist=.10 if weapon else .16, strength=.45 if weapon else .55, jitter=.05)
        mesh(n, p, cs, mats, arm); T = p.tris(); tot += T; lim = 450 if weapon else 900
        print(f'{n:16s} {T:4d} tris (de {raw}) mats={sorted(set(f[1][4:] for f in p.f))}', '' if T <= lim else '  <<< ESTOURO')
    raw = os.path.join('/tmp', f'gear_{which}_raw.glb'); out = os.path.join(MODELS, f'gear_{which}.glb')
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_apply=False,
        export_animations=False, export_skins=True, export_morph=False, export_materials='EXPORT', export_texcoords=False, export_def_bones=False, export_influence_nb=4)
    pack.run(raw, out); os.remove(raw); print(f'ok {out} total {tot} tris {os.path.getsize(out) / 1024:.0f} KB {time.time() - t0:.1f}s\n')

A = sys.argv[1:] or ['mage', 'assassin']
if 'mage' in A: export('mage', mage.build())
if 'assassin' in A: export('assassin', assassin.build())
