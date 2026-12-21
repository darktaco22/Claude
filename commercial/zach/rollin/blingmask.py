"""Jewelry mask pass for the post filter's star glints (grade.py --mask).

    import blingmask
    blingmask.setup(scene)                    # once, after the jewelry exists
    blingmask.target(scene, out_dir, name)    # before each render: writes <out_dir>/<name>_mask####.png

Every bling object gets pass index 7 (chain, medallion, watch, grill, studs, swanga spokes and caps, the joystick
knob); Cycles' Object Index pass plus an ID Mask node turns that into a white-on-black mask, written by a File Output
node next to the beauty frame. The glints then sparkle only on jewelry, never on a chrome rod or a white tee."""
import bpy

BLING = ('rv_chain', 'rv_med_', 'rv_watch_', 'rv_grill_', 'rv_stud', 'rv_bezel', '_spokes', '_cap', '_spin', 'rv_knob')
INDEX = 7


def setup(sc):
    n = 0
    for o in bpy.data.objects:
        if any(k in o.name for k in BLING):
            o.pass_index = INDEX
            n += 1
    sc.view_layers[0].use_pass_object_index = True
    sc.use_nodes = True
    nt = sc.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    rl = nt.nodes.new('CompositorNodeRLayers')
    comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], comp.inputs['Image'])
    idm = nt.nodes.new('CompositorNodeIDMask')
    idm.index = INDEX
    idm.use_antialiasing = True
    nt.links.new(rl.outputs['IndexOB'], idm.inputs['ID value'])
    fo = nt.nodes.new('CompositorNodeOutputFile')
    fo.name = 'bling_mask'
    fo.format.file_format = 'PNG'
    fo.format.color_mode = 'BW'
    nt.links.new(idm.outputs['Alpha'], fo.inputs[0])
    return n


def add(sc, out_dir='//', prefix='m_'):
    """Like setup() but keeps the existing compositor (bloom etc.): adds the ID mask and a File Output node that
    writes <out_dir>/<prefix>####.png for every rendered frame."""
    for o in bpy.data.objects:
        if any(k in o.name for k in BLING):
            o.pass_index = INDEX
    sc.view_layers[0].use_pass_object_index = True
    sc.use_nodes = True
    nt = sc.node_tree
    rl = next(n for n in nt.nodes if n.type == 'R_LAYERS')
    idm = nt.nodes.new('CompositorNodeIDMask')
    idm.index = INDEX
    idm.use_antialiasing = True
    nt.links.new(rl.outputs['IndexOB'], idm.inputs['ID value'])
    fo = nt.nodes.new('CompositorNodeOutputFile')
    fo.name = 'bling_mask'
    fo.format.file_format = 'PNG'
    fo.format.color_mode = 'BW'
    fo.base_path = out_dir
    fo.file_slots[0].path = prefix
    nt.links.new(idm.outputs['Alpha'], fo.inputs[0])


def target(sc, out_dir, name):
    fo = sc.node_tree.nodes['bling_mask']
    fo.base_path = out_dir
    fo.file_slots[0].path = f'{name}_mask'
