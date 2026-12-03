import bpy, sys, math
sys.path.insert(0,'/home/user/dep/commercial/memetrix3')
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
sc=bpy.context.scene
keep=[bpy.data.objects[n] for n in ('zcat_rig','michi_rig','giga_rig','moodeng_rig','mensa_rig','slerf_rig')]
for ob in list(sc.objects):
    if ob not in keep and ob.parent not in keep: bpy.data.objects.remove(ob)
dg=bpy.context.evaluated_depsgraph_get()
for a in keep:
    a.animation_data_clear()
    ms=[o for o in a.children_recursive if o.type=='MESH']
    pts=[o.evaluated_get(dg).matrix_world@Vector(c) for o in ms for c in o.evaluated_get(dg).bound_box]
    print('H',a.name,tuple(round(v,2) for v in a.matrix_world.translation),round(max(p.z for p in pts)-min(p.z for p in pts),2))
import shrine3
info=shrine3.build_neon_shrine(f0=1,f1=30,rain_on=False)
lo,hi=info['precinct']; top=Vector(info['stair']['top'])
pos={'giga_rig':(0,top.y+12,0),'moodeng_rig':(1.2,top.y+11.0,0),'zcat_rig':(0.4,top.y+5,0),'michi_rig':(-1.0,top.y+4.2,0),'mensa_rig':(1.8,top.y+3.2,0),'slerf_rig':(-2.4,top.y+3.0,0)}
SCALE={'giga_rig':1.6,'moodeng_rig':0.3}
for a in keep:
    a.scale=a.scale*SCALE.get(a.name,1.0)
    a.location=pos[a.name]; a.rotation_mode='XYZ'
    a.rotation_euler.z = 0.0 if a.name in ('giga_rig','moodeng_rig') else math.pi   # giga faces the stair (-y); crew faces him
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.render.resolution_x=960; sc.render.resolution_y=540; sc.view_settings.view_transform='AgX'
for nm,loc,tgt,lens in (('two',(5.5,top.y+2,2.2),(0,top.y+9,1.5),30),('fromstair',(0.5,top.y-6,-0.6),(0,top.y+8,2.5),24)):
    cam.location=loc; cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    sc.render.filepath='/root/mx3_look/shrinecast_%s.png'%nm; bpy.ops.render.render(write_still=True)
