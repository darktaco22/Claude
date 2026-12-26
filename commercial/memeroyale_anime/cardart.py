import sys; sys.path.insert(0,'/home/user/Claude/commercial/memeroyale_anime')
import akit as A, kit as K, bpy
sc=A.scene((1800,2000)); A.sun(140,45)
m=A.Toon('moodeng','moodeng',(0,0,0),150,1.0); A.put(m,A.key(m,'attack2',9)); A.camera((-.3,-5.2,.35),(0,0,1.32),50,-4); bpy.context.view_layer.update(); A.shade_all(); sc.render.filepath='/root/ani/cardart.exr'; bpy.ops.render.render(write_still=True)
