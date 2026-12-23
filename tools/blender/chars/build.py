"""Gera game/assets/models/hero.glb.  uso: python3 tools/blender/chars/build.py"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from lib import *
import rig, body, hair, chests, helms, weapons, anims, pack
OUT = os.path.abspath(os.path.join(HERE, '../../../game/assets/models/hero.glb')); RAW = os.path.join(bpy.app.tempdir or '/tmp', 'hero_raw.glb')
C3 = Matrix.Rotation(math.pi, 3, 'Z'); C4 = C3.to_4x4(); FPS = 30

def materials():
    out = {}
    for n, metal, rough in (('mat_vc', 0, .85), ('mat_skin', 0, .7), ('mat_hair', 0, .8), ('mat_primary', 0, .9), ('mat_secondary', 0, .9), ('mat_metal', .6, .45), ('mat_glow', 0, 1)):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree
        b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'
        nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
        out[n] = m
    return out

def armature():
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
    ca = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); k = 0
    for poly, f, cs in zip(me.polygons, part.f, colors):
        assert len(poly.vertices) == len(f[0]); poly.material_index = used.index(f[1]); poly.use_smooth = f[3]
        for li, c in zip(poly.loop_indices, cs): ca.data[li].color_srgb = (*c, 1)
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    vg = {}
    for i, (_, w, _s) in enumerate(part.v):
        tot = sum(w.values())
        for b, x in w.items():
            assert b in rig.J, b
            if b not in vg: vg[b] = ob.vertex_groups.new(name=b)
            vg[b].add([i], x / tot, 'REPLACE')
    ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return ob

def action(arm, name, poses):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act
    rest = {b: arm.data.bones[b].matrix_local.copy() for b in rig.ORDER}; last = {}
    for f, P in enumerate(poses):
        M = {}
        for b in rig.ORDER:
            R = C3 @ P.R[b] @ C3.transposed()
            M[b] = Matrix.Translation(C3 @ P.P[b]) @ R.to_4x4() @ rest[b].to_3x3().to_4x4()
        for b in rig.ORDER:
            par = rig.J[b][0]
            basis = rest[b].inverted() @ M[b] if not par else (rest[par].inverted() @ rest[b]).inverted() @ (M[par].inverted() @ M[b])
            l, q, s = basis.decompose()
            if b in last and last[b].dot(q) < 0: q.negate()
            last[b] = q.copy(); pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.location = l
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if b == 'hips': pb.keyframe_insert('location', frame=f)
    return act

def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    mats = materials(); arm = armature(); parts = {'body': body.build()}
    for mod in (hair, chests, helms, weapons): parts.update(mod.build())
    B = parts['body']; tot = 0; raw = {n: p.tris() for n, p in parts.items()}
    for n, p in parts.items(): cull(p, near=.10 if n.startswith(('body', 'chest')) else None)   # articulado: so o que esta colado
    legs = lambda p: 1 if p.z > 1.0 else lerp(.74, 1, max(0, p.z) / 1.0)
    torso = lambda p: lerp(.74, 1.03, max(0, min(1, (p.z - .75) / .65)))
    for i, (n, p) in enumerate(parts.items()):
        occ = [p] if n == 'body' or i > 0 and p.v and max(v[1].get('hand_r', 0) for v in p.v) > .9 else [p, B]
        cs = bake(p, occ, seed=i + 3, grad=legs if n == 'body' else torso if n.startswith('chest') else None, dist=.16 if n == 'body' else .2, strength=.62)
        mesh(n, p, cs, mats, arm); tot += p.tris(); print(f'{n:18s} {p.tris():5d} tris (de {raw[n]}) {len(set(f[1] for f in p.f))} mats')
    print('total', tot, f'{time.time() - t0:.1f}s')
    for n, poses in anims.build(FPS).items(): action(arm, n, poses)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=RAW, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
        export_apply=False, export_animations=True, export_animation_mode='ACTIONS', export_skins=True, export_morph=False, export_materials='EXPORT',
        export_texcoords=False, export_def_bones=False, export_optimize_animation_size=False, export_anim_single_armature=True, export_force_sampling=True, export_influence_nb=4)
    pack.run(RAW, OUT, rest_drop=True, durs=anims.DUR); print(f'ok {OUT} {os.path.getsize(OUT) / 1024:.0f} KB (bruto {os.path.getsize(RAW) / 1024:.0f} KB) {time.time() - t0:.1f}s')
main()
