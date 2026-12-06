"""Colour fronts on character materials: grey spreading from a point (the drain), or colour coming back (restore).

drain(m, at, t0): from time t0 a sphere around `at` (object space of the mesh, metres) grows at `speed` m/s; inside
it the base colour goes to a dim grey of itself, with a faint cold glow on the front. restore(...) is the same with
the two colours swapped: grey outside, colour inside (Wojak's colour comes back from his thumb outward).
"""
import atmos


def _front(m, at, t0, speed, back):
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    lk = b.inputs['Base Color'].links[0]
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    d = nt.nodes.new('ShaderNodeVectorMath')
    d.operation = 'DISTANCE'
    d.inputs[1].default_value = tuple(at)
    nt.links.new(geo.outputs['Position'], d.inputs[0])
    tv = atmos._frame_value(nt)
    r = nt.nodes.new('ShaderNodeMath')
    r.operation = 'MULTIPLY_ADD'                       # front radius = (t - t0) * speed
    r.inputs[1].default_value = speed
    r.inputs[2].default_value = -t0 * speed
    nt.links.new(tv.outputs[0], r.inputs[0])
    e = nt.nodes.new('ShaderNodeMath')
    e.operation = 'SUBTRACT'
    nt.links.new(r.outputs[0], e.inputs[0])
    nt.links.new(d.outputs['Value'], e.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.interpolation_type = 'SMOOTHSTEP'
    mr.inputs['From Min'].default_value = 0.0
    mr.inputs['From Max'].default_value = 0.12
    nt.links.new(e.outputs[0], mr.inputs['Value'])
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    nt.links.new(lk.from_socket, bw.inputs['Color'])
    dim = nt.nodes.new('ShaderNodeMath')
    dim.operation = 'MULTIPLY'
    dim.inputs[1].default_value = 0.75
    nt.links.new(bw.outputs['Val'], dim.inputs[0])
    cold = nt.nodes.new('ShaderNodeVectorMath')            # a cold, ashen grey: it has to read as grey under red light
    cold.operation = 'MULTIPLY'
    cold.inputs[1].default_value = (0.62, 0.72, 0.9)
    nt.links.new(dim.outputs[0], cold.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(lk.from_socket, mix.inputs['B' if back else 'A'])
    nt.links.new(cold.outputs[0], mix.inputs['A' if back else 'B'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    edge = nt.nodes.new('ShaderNodeMapRange')
    edge.inputs['From Min'].default_value = -0.04
    edge.inputs['From Max'].default_value = 0.04
    nt.links.new(e.outputs[0], edge.inputs['Value'])
    bell = nt.nodes.new('ShaderNodeMath')
    bell.operation = 'PINGPONG'
    bell.inputs[1].default_value = 0.5
    nt.links.new(edge.outputs['Result'], bell.inputs[0])
    # the front glows: cold for the drain, warm green-gold for the colour coming back
    b.inputs['Emission Color'].default_value = (0.55, 1.0, 0.45, 1) if back else (0.75, 0.85, 1.0, 1)
    k = nt.nodes.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = 0.6 if back else 0.2
    nt.links.new(bell.outputs[0], k.inputs[0])
    nt.links.new(k.outputs[0], b.inputs['Emission Strength'])
    return m


def drain(m, at, t0, speed=1.6):
    return _front(m, at, t0, speed, back=False)


def restore(m, at, t0, speed=1.2):
    return _front(m, at, t0, speed, back=True)


def grey(m):
    """Grey from the start (a front that began long ago)."""
    return _front(m, (0.0, 0.0, 0.0), -100.0, 1.6, back=False)
