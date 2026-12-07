"""Patch for the packed coldopen.blend (run by render3.py with PRE=patch_frost.py): the frost on Jeanphil's lenses
was one flat white at emission 7, so the lenses read as white boxes. Now: a soft creeping front, ice crystals (cell
edges bright, cell bodies milky, a fine noise), dimmer emission, a pale blue tint; and the Whale's eye in the lens
gets a cold glowing iris around a narrower pupil."""
import bpy

gm = bpy.data.materials['jeanwhale_glasses']
nt = gm.node_tree
N, L = nt.nodes, nt.links
b = N['Principled BSDF']
prog = N['frost']
iced = next(n for n in N if n.type == 'MATH' and n.operation == 'GREATER_THAN')
dn, front = iced.inputs[0].links[0].from_socket, iced.inputs[1].links[0].from_socket
tc = next(n for n in N if n.type == 'TEX_COORD')


def math(op, a, bb, cc=None, clamp=False):
    n = N.new('ShaderNodeMath')
    n.operation, n.use_clamp = op, clamp
    for i, v in ((0, a), (1, bb), (2, cc)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


soft = math('DIVIDE', math('SUBTRACT', dn, front), 0.12, clamp=True)         # 0 at the front, 1 a little behind it
d = dn.node.inputs[2].links[0].from_socket                                   # lens distance, 1 at the rim
inlens = math('LESS_THAN', d, 1.02)                                           # the bridge and arms stay black
warp = N.new('ShaderNodeTexNoise')                                            # bend the crystal cells into feathers
warp.inputs['Scale'].default_value = 140.0
warp.inputs['Detail'].default_value = 3.0
L.new(tc.outputs['Object'], warp.inputs['Vector'])
wv = N.new('ShaderNodeMixRGB')
wv.blend_type = 'LINEAR_LIGHT'
wv.inputs['Fac'].default_value = 0.012
L.new(tc.outputs['Object'], wv.inputs['Color1'])
L.new(warp.outputs['Color'], wv.inputs['Color2'])
vor = N.new('ShaderNodeTexVoronoi')                                           # ice crystals: fine, thin bright seams
vor.feature = 'DISTANCE_TO_EDGE'
vor.inputs['Scale'].default_value = 520.0
vor.inputs['Randomness'].default_value = 1.0
L.new(wv.outputs[0], vor.inputs['Vector'])
edge = math('SUBTRACT', 1.0, math('DIVIDE', vor.outputs['Distance'], 0.04, clamp=True), clamp=True)
fine = N.new('ShaderNodeTexNoise')                                            # milky, uneven ice
fine.inputs['Scale'].default_value = 260.0
fine.inputs['Detail'].default_value = 6.0
L.new(tc.outputs['Object'], fine.inputs['Vector'])
shade = math('ADD', math('MULTIPLY_ADD', fine.outputs['Fac'], 0.7, 0.1), math('MULTIPLY', edge, 0.35))
amt = math('MULTIPLY', math('MULTIPLY', soft, shade), inlens)                 # how much frost at this point
L.new(math('MULTIPLY', amt, 2.4), b.inputs['Emission Strength'])
tint = N.new('ShaderNodeMixRGB')                                              # milky blue, crystal edges white
tint.inputs['Color1'].default_value = (0.55, 0.72, 1.0, 1)
tint.inputs['Color2'].default_value = (1.0, 1.0, 1.0, 1)
L.new(edge, tint.inputs['Fac'])
base = N.new('ShaderNodeMixRGB')
base.inputs['Color1'].default_value = (0.02, 0.02, 0.025, 1)
L.new(tint.outputs[0], base.inputs['Color2'])
L.new(math('MINIMUM', amt, 1.0), base.inputs['Fac'])
L.new(base.outputs[0], b.inputs['Base Color'])
L.new(tint.outputs[0], b.inputs['Emission Color'])
L.new(math('MULTIPLY_ADD', soft, 0.45, 0.08), b.inputs['Roughness'])          # glossy glass, matte ice
print('PATCH frost material')

# the eye: a narrower dark pupil inside a cold glowing iris (a copy of the almond, wider, just behind it)
eye = bpy.data.objects['whale_eye']
iris = eye.copy()
iris.data = eye.data.copy()
iris.name = 'whale_iris'
iris.animation_data_clear()
for c in eye.users_collection:
    c.objects.link(iris)
im = bpy.data.materials.new('whale_iris')
im.use_nodes = True
it = im.node_tree
ib = it.nodes['Principled BSDF']
ib.inputs['Base Color'].default_value = (0.005, 0.01, 0.02, 1)               # dark and cold, not a cartoon eye
ib.inputs['Emission Color'].default_value = (0.08, 0.3, 0.75, 1)
itc = it.nodes.new('ShaderNodeTexCoord')
vl = it.nodes.new('ShaderNodeVectorMath')
vl.operation = 'LENGTH'
it.links.new(itc.outputs['Object'], vl.inputs[0])
rim = it.nodes.new('ShaderNodeMapRange')                                     # bright near the pupil, dark at the rim
rim.inputs['From Min'].default_value, rim.inputs['From Max'].default_value = 0.35, 1.0
rim.inputs['To Min'].default_value, rim.inputs['To Max'].default_value = 2.2, 0.0
it.links.new(vl.outputs['Value'], rim.inputs['Value'])
it.links.new(rim.outputs['Result'], ib.inputs['Emission Strength'])
iris.data.materials.clear()
iris.data.materials.append(im)
iris.location.y += 0.0004                                                     # behind the pupil, in front of the lens
fc = {(f.data_path, f.array_index): f for f in eye.animation_data.action.fcurves}
for k in fc[('scale', 1)].keyframe_points:
    fr, sy = k.co
    sx = fc[('scale', 0)].evaluate(fr)
    iris.scale = (sx * 1.05, sy * 1.15, 1.0)
    iris.keyframe_insert('scale', frame=int(fr))
    eye.scale = (sx * 0.45, sy * 0.85, 1.0)                                    # the pupil: a narrower almond
    eye.keyframe_insert('scale', frame=int(fr))
print('PATCH whale iris')
