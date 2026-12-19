"""Real-looking people for the Zach film: Microsoft Rocketbox avatars (github.com/microsoft/Microsoft-Rocketbox, MIT).

The repo is sparse-cloned to $ROCKETBOX (default /home/user/microsoft/microsoft-rocketbox); add avatars with
`git sparse-checkout add /Assets/Avatars/Adults/<name>/`.

    import people
    rig, mesh = people.load('Male_Adult_20', name='zach')
"""
import os

import bpy

RB = os.path.expanduser(os.environ.get('ROCKETBOX', '/home/user/microsoft/microsoft-rocketbox'))


def avatar_dir(av):
    for group in ('Adults', 'Professions', 'Children'):
        d = os.path.join(RB, 'Assets', 'Avatars', group, av)
        if os.path.isdir(d):
            return d
    d = os.path.join(RB, 'Assets', 'Animals', av)
    if os.path.isdir(d):
        return d
    raise FileNotFoundError(av)


def _image(path, noncolor=False):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        im.colorspace_settings.name = 'Non-Color'
    return im


def setup_materials(mesh, tex_dir, tint=None):
    """Colour, normal, specular->roughness, and opacity (hair cards, lashes) from the avatar's own maps.
    tint: {material-part: callable(node_tree, colour_socket) -> socket} to recolour clothes."""
    files = os.listdir(tex_dir)
    for slot in mesh.material_slots:
        m = slot.material
        part = m.name.split('_', 1)[1] if '_' in m.name else m.name   # 'body', 'head', ...
        part = part.split('.')[0]          # a second import of the same avatar names them 'body.001'
        def find(kind):
            for f in files:
                if f.endswith(f'_{part}_{kind}.tga'):
                    return os.path.join(tex_dir, f)
            for f in sorted(files):                  # variants such as sf003_body_color_acu.tga (military camo)
                if f'_{part}_{kind}_' in f and f.endswith('.tga'):
                    return os.path.join(tex_dir, f)
            return None
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        nt.links.new(b.outputs[0], out.inputs['Surface'])
        col = find('color')
        if col:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = _image(col)
            sock = ti.outputs['Color']
            if tint and part in tint:
                sock = tint[part](nt, sock, ti)
            nt.links.new(sock, b.inputs['Base Color'])
        nrm = find('normal')
        if nrm:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = _image(nrm, True)
            nm = nt.nodes.new('ShaderNodeNormalMap')
            nm.inputs['Strength'].default_value = 0.8
            nt.links.new(ti.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
        spc = find('specular')
        if spc:
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = _image(spc, True)
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['To Min'].default_value = 0.9
            mr.inputs['To Max'].default_value = 0.45
            nt.links.new(ti.outputs['Color'], mr.inputs['Value'])
            nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
        b.inputs['Subsurface Weight'].default_value = 0.08 if part == 'head' else 0.0
        b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.01
        if part == 'opacity' and col:
            # hair cards / lashes: the colour map carries the cut-out in its alpha channel
            nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
            m.blend_method = 'HASHED'
        op = find('opacity')
        if op and part != 'opacity':
            ti = nt.nodes.new('ShaderNodeTexImage')
            ti.image = _image(op, True)
            nt.links.new(ti.outputs['Color'], b.inputs['Alpha'])
            m.blend_method = 'HASHED'


def load(av, name=None, tint=None):
    """Import an avatar; returns (armature, [meshes]). Objects are renamed with `name` as prefix."""
    d = avatar_dir(av)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(d, 'Export', av + '.fbx'))
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        setup_materials(o, os.path.join(d, 'Textures'), tint)
    # NOTE: the FBX rig comes in at 0.01 scale with a -90 degree turn. Do NOT bake it with transform_apply:
    # Cycles then renders the skinned mesh as nothing (tested 2026-12-18). Mesh-space sizes are in cm.
    rig['unit'] = 0.01
    # child avatars name their skeleton Bip02; the pose tools all use Bip01 (bone renames carry the vertex groups)
    for b in rig.data.bones:
        if b.name.startswith('Bip02'):
            b.name = 'Bip01' + b.name[5:]
    # the FBX carries a T-pose action that would overwrite every pose we set at render time
    for o in [rig] + meshes:
        o.animation_data_clear()
        if o.type == 'MESH' and o.data.shape_keys:
            o.data.shape_keys.animation_data_clear()
    if name:
        rig.name = name
        for i, o in enumerate(meshes):
            o.name = f'{name}_mesh{i}'
    rig['rocketbox'] = av
    return rig, meshes
