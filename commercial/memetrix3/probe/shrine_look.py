import bpy, sys, os, math
sys.path.insert(0,'/home/user/dep/commercial/memetrix3')
import atmos
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath='/root/mx_work/ext3/pm/tomb-chaser-2/Cyber_Surroundings_01.glb')
new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']
bpy.context.view_layer.update()
pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
lo=Vector([min(p[k] for p in pts) for k in range(3)]); hi=Vector([max(p[k] for p in pts) for k in range(3)])
print('BBOX',tuple(round(v,1) for v in lo),tuple(round(v,1) for v in hi),'meshes',len(ms))
mats={m for o in ms for m in o.data.materials if m}
em=[m.name for m in mats if m.use_nodes and any(n.type=='BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value>0 for n in m.node_tree.nodes)]
print('MATS',len(mats),'EMISSIVE',em[:20])
for m in mats:
    if not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED' and n.inputs['Emission Strength'].default_value>0: n.inputs['Emission Strength'].default_value*=6
w=bpy.data.worlds.new('w'); sc.world=w; atmos.night_sky(w,strength=0.5)
bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-2.1)); g=bpy.context.object
gm=bpy.data.materials.new('wet'); gm.use_nodes=True; b=gm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.02,0.02,0.025,1); b.inputs['Roughness'].default_value=0.12; g.data.materials.append(gm)
bpy.ops.object.light_add(type='SUN'); s=bpy.context.object; s.data.energy=0.15; s.data.color=(0.6,0.7,1.0); s.rotation_euler=(0.9,0.2,0.6)
c=(lo+hi)/2
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.resolution_x=960; sc.render.resolution_y=540; sc.view_settings.view_transform='AgX'
for nm,loc,tgt in (('front',(c.x, lo.y-12, lo.z+2.0),(c.x,c.y,lo.z+14)),('high',(c.x+45, lo.y-35, lo.z+30),(c.x,c.y,lo.z+12)),('court',(c.x+6, lo.y+22, lo.z+3.0),(c.x-4,c.y+5,lo.z+8))):
    cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=24
    sc.render.filepath='/root/mx3_look/shrine_%s.png'%nm; bpy.ops.render.render(write_still=True)
