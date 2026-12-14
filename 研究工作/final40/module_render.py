import bpy
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parent
sc=bpy.context.scene;cam=sc.camera
sc.cycles.samples=32;sc.render.threads_mode='FIXED';sc.render.threads=6
sc.render.resolution_x=1500;sc.render.resolution_y=1500
for name,minidx,scale,look,xyz in [
 ('probe_module',53,.036,(0,0,.021),(.04,-.12,.06)),
 ('head_module',50,.065,(0,0,.021),(.08,-.13,-.06))]:
 for ob in sc.objects:
  if ob.type=='MESH':ob.hide_render=not(ob.name[:2].isdigit() and minidx<=int(ob.name[:2])<=60)
 cam.location=xyz;cam.rotation_euler=(Vector(look)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 sc.render.filepath=str(R/'figures'/(name+'.png'));bpy.ops.render.render(write_still=True)
