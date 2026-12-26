"""Extruded sign letters from Blender text."""
import bpy
import math


def letter(name, ch, base, h, depth, mat, link):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x = ch, h / .72, depth / 2, 'CENTER'
    f = bpy.data.fonts.load('/home/user/Claude/commercial/memeroyale_song/video/fonts/Anton-Regular.ttf', check_existing=True)
    cu.font = f
    cu.size = h / .86
    o = bpy.data.objects.new(name, cu)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.materials.clear()
    me.materials.append(mat)
    o2 = link(bpy.data.objects.new(name, me))
    o2.location, o2.rotation_euler = base, (math.pi / 2, 0, 0)
    return o2
