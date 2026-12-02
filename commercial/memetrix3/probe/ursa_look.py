import bpy, sys, math, os
sys.path.insert(0,'/home/user/dep/commercial/memetrix3')
import bears, sets3, choreo
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/root/mx_work/chars.blend')
sc=bpy.context.scene
for ob in list(sc.objects): bpy.data.objects.remove(ob)
ROOF_H=0.12+3.1
info=sets3.build_maglev_run(origin=(0,0,-ROOF_H),f0=1,f1=60)
street_z=-ROOF_H-9.0
arm,mesh=bears.import_bear((11.5,70.0,street_z),-math.pi/2,height=40.0,name='ursa')
c=choreo.clip(arm,'jab'); hr,hp,loc=c.at(c.strike)
hb=arm.data.bones[choreo.PRE+'Hips']
for bn,q in loc.items():
    if bn in arm.pose.bones: arm.pose.bones[bn].rotation_quaternion=q
arm.pose.bones[choreo.PRE+'Hips'].rotation_quaternion=(hb.matrix_local.to_3x3().inverted()@hr).to_quaternion()
bpy.context.view_layer.update()
from mathutils import Matrix
def aim(bn, target):
    pb=arm.pose.bones[choreo.PRE+bn]; bpy.context.view_layer.update()
    inv=arm.matrix_world.inverted(); t=inv@Vector(target)
    m=pb.matrix.copy(); y=(m.to_3x3()@Vector((0,1,0))).normalized(); d=(t-m.translation).normalized()
    r=y.rotation_difference(d).to_matrix().to_4x4()
    pb.matrix=Matrix.Translation(m.translation)@r@Matrix.Translation(-m.translation)@m
    bpy.context.view_layer.update()
TGT=(-1.0,62.0,3.0)            # the paw slams down across the guideway, just over the roof line
for bn in ('LeftArm','LeftForeArm','LeftHand'): aim(bn,TGT)
hand=arm.matrix_world@arm.pose.bones[choreo.PRE+'LeftHand'].head
print('HAND',tuple(round(x,1) for x in hand),'HEAD',tuple(round(x,1) for x in arm.matrix_world@arm.pose.bones[choreo.PRE+'Head'].head))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.render.resolution_x=960; sc.render.resolution_y=540
sc.view_settings.view_transform='AgX'; sc.frame_set(1)
for nm,loc_,tgt in (('roof',(0.6,2.0,1.6),(8,70,10)),('wide',(-25,20,6),(10,70,8))):
    cam.location=loc_; cam.rotation_euler=(Vector(tgt)-Vector(loc_)).to_track_quat('-Z','Y').to_euler(); cam.data.lens=24
    sc.render.filepath='/root/mx3_look/ursa_%s.png'%nm; bpy.ops.render.render(write_still=True)
