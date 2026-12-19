"""Inside the game (film 3): an original, bright cartoon battle-royale island (no real game's art or names).
g2  the kid's screen, third person behind his guy: a hover-chair drops out of the sky and flattens him like a pancake
    (post3 lays the kill feed over it: ELIMINATED by DeadManRolln).
d5  Zach's screen: his hover-chair (Zach in the black agent outfit and shades, thrusters blazing) still zooming
    victory laps around the pancake, spinning, fireworks going off (post3: #1 LAST ONE ROLLING).
Zach's in-game character is Zach on his chair with thrusters: a power fantasy, never a joke about the chair."""
import math
import random

import bpy
from mathutils import Vector

import common as C
import f3kit as K


def build():
    C.world_color((0.18, 0.45, 1.0), 1.0)
    C.sun(4.0, (48, 0, -40), (1, 0.96, 0.88), 2.0)
    sh = {s['id']: s for s in C.shots_for('arena')}
    g2, d5 = sh['g2'], sh['d5']
    # the island: a big bright lawn with soft hills, toy trees, rocks and a purple storm wall far out
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=120, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = 'arena_ground'
    ground.data.materials.append(C.mat('arena_grass', (0.05, 0.36, 0.03), 0.85))
    tx = bpy.data.textures.new('arena_hills', 'CLOUDS')
    tx.noise_scale = 9.0
    dm = ground.modifiers.new('hills', 'DISPLACE')
    dm.texture = tx
    dm.strength = 2.2
    dm.texture_coords = 'GLOBAL'
    # keep the play area flat: a flat pad over the hills
    C.cyl('arena_pad', 11.0, 0.6, (0, 0, 0.0), C.mat('arena_grass2', (0.07, 0.42, 0.04), 0.85), verts=64)
    rnd = random.Random(4)
    trunk = C.mat('arena_trunk', (0.35, 0.2, 0.08), 0.8)
    leaf = C.mat('arena_leaf', (0.08, 0.42, 0.1), 0.7)
    rock = C.mat('arena_rock', (0.45, 0.45, 0.5), 0.8)
    for i in range(26):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(6.5, 22)
        x, y = r * math.cos(a), r * math.sin(a)
        h = rnd.uniform(2.0, 3.4)
        C.cyl(f'arena_trunk{i}', 0.16, h * 0.4, (x, y, h * 0.2 + 0.3), trunk, verts=8)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=h * 0.38, depth=h * 0.8, location=(x, y, h * 0.75 + 0.3))
        c = bpy.context.active_object
        c.name = f'arena_tree{i}'
        c.data.materials.append(leaf)
    for i in range(12):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(5, 14)
        s = C.sphere(f'arena_rock{i}', rnd.uniform(0.3, 0.8), (r * math.cos(a), r * math.sin(a), 0.3), rock, seg=8)
        s.scale = (1.3, 1.0, 0.6)
    storm = C.cyl('arena_storm', 45.0, 40.0, (0, 0, 10), K.emis('arena_storm_m', (0.55, 0.15, 0.9), 0.0), verts=96)
    sm = bpy.data.materials.new('arena_storm_glass')
    sm.use_nodes = True
    nt = sm.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.6, 0.2, 1.0, 1)
    em.inputs['Strength'].default_value = 1.2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs['Fac'].default_value = 0.35
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    storm.data.materials.clear()
    storm.data.materials.append(sm)
    storm.visible_shadow = False
    # the kid's guy: an orange-hoodie player, standing, gets flattened (scale z) when the chair lands
    guy = C.person('Male_Adult_10', 'guy', eye=1.62)
    C.stand(guy, 'point', head=(10, 0, 0))
    guy.place((0, 0), 200, z=0.3)
    land = g2['f0'] + 9
    K.keys(guy.root, 'scale', [(1, (1, 1, 1)), (land - 1, (1, 1, 1)), (land + 1, (1.5, 1.5, 0.07)), (land + 3, (1.35, 1.35, 0.1)),
                               (land + 5, (1.4, 1.4, 0.08))])
    # Zach in-game: agent look on his chair, thrusters under it
    z = C.zach_actor('agent')
    C.zach_pose(z, 1, head=(0, 0, 0), smile=1.0)
    thr = K.emis('arena_thrust', (1.0, 0.55, 0.1), 25.0)
    for sx in (1, -1):
        for sy in (0.12, -0.42):
            t = C.cyl(f'thruster{sx}{sy}', 0.07, 0.03, (0.16 * sx, sy, 0.02), thr, verts=16)
            t.parent = z.root
            t['cine_ignore'] = True
    flame = C.point('thrust_light', (0, -0.15, -0.1), 80.0, (1.0, 0.5, 0.1), 0.2)
    flame.parent = z.root
    # g2: drops out of the sky onto the guy
    for f, p in ((1, (0.2, 0.3, 14.0)), (g2['f0'], (0.2, 0.3, 9.0)), (land, (0.0, 0.15, 0.32)), (land + 2, (0.0, 0.15, 0.48)),
                 (land + 5, (0.0, 0.15, 0.36)), (g2['f1'], (0.0, 0.15, 0.38))):
        z.key_place(f, p[:2], 160, z=p[2])
    K.puffs('arena_dust', (0, 0, 0.35), land, land + 4, n=10, color=(0.55, 0.42, 0.26), spread=1.2, rise=0.25, size=(0.05, 0.13),
            seed=8, dirn=(0, 0, 1))
    # d5: victory laps around the pancake, hovering, with a spin at the end
    R = 3.2
    n = 6
    for i in range(n + 1):
        f = d5['f0'] + (d5['f1'] - d5['f0']) * i / n
        a = 2.2 * math.pi * i / n
        x, y = R * math.cos(a), R * math.sin(a)
        heading = math.degrees(math.atan2(-math.sin(a), math.cos(a)))   # tangent (counter-clockwise)
        spin = 0 if i < n - 1 else 360
        z.key_place(int(f), (x, y), heading + spin, z=0.55 + 0.15 * math.sin(i * 1.7))
    # fireworks over the victory laps
    for k, (c, p, f) in enumerate((((1.0, 0.8, 0.1), (-5, -8, 9), d5['f0'] + 2), ((0.2, 0.9, 1.0), (6, -9, 10), d5['f0'] + 8),
                                   ((1.0, 0.25, 0.6), (0, -12, 12), d5['f0'] + 14))):
        C.sparks(Vector(p), f, f + 2, n=60, seed=20 + k, speed=6.0, color=c, life=(10, 16), name=f'fw{k}', size=0.05)
    PROPS = C.PROPS
    PROPS['pancake'] = ((0, 0, 0.3), 180)
    actors = {'zach': z, 'guy': guy}
    specs = {
        # third person behind the kid's guy; the chair falls into frame and lands on him (impact shake)
        'g2': dict(subject='guy', cam_at=(0.45, 1.7, 1.75), cam_at1=(0.5, 1.6, 1.72), look_at=(0, -0.2, 1.3), lens=24,
                   frame=(0, 0), fstop=11, nolights=True, shake_amt=1.0),
        # Zach's chase cam: behind and above his chair, swinging round with it
        'd5': dict(subject='zach', size='WS', angle=14, bearing=150, move='track', lens=26, frame='center', fstop=11,
                   nolights=True, ease='linear'),
    }
    C.build_cameras('arena', actors, specs, shake=0.5)
