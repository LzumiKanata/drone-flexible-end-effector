import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parent
sc=bpy.context.scene
for ob in list(sc.objects):
 if ob.type=='LIGHT' or ob.name.startswith('Ground'):bpy.data.objects.remove(ob,do_unlink=True)
def shade(mat,rgb,metal,rough):
 b=next(n for n in bpy.data.materials[mat].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
for args in [('Al',(.41,.46,.49),.72,.34),('Steel',(.26,.30,.32),.82,.24),('Spring',(.56,.35,.13),.77,.3),('Polymer',(.036,.18,.20),.05,.34),('Rubber',(.034,.036,.04),0,.59),('Sensor',(.13,.16,.19),.25,.26)]:shade(*args)
cam=sc.camera
sc.render.resolution_x=1500;sc.render.resolution_y=1500;sc.render.resolution_percentage=100;sc.cycles.samples=36
sc.render.threads_mode='FIXED';sc.render.threads=7
next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=.60
def position(ob,xyz,look):
 ob.location=xyz;ob.rotation_euler=(Vector(look)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,size,energy):
 bpy.ops.object.light_add(type='AREA');ob=bpy.context.object;ob.name=name
 ob.data.energy=energy;ob.data.shape='DISK';ob.data.size=size
 position(ob,xyz,(0,0,.035))
light('Key',(-.1,-.16,-.10),.14,.82)
light('Rim',(.11,.12,.11),.13,1.4)
light('Top',(-.17,-.07,.19),.16,1.2)
def render(stem,xyz,look,scale,pts):
 position(cam,xyz,look);cam.data.ortho_scale=scale;cam.data.clip_start=.001
 bpy.context.view_layer.update()
 proj=[world_to_camera_view(sc,cam,Vector(p)) for p in pts]
 (R/(stem+'.json')).write_text(json.dumps([[p.x,1-p.y] for p in proj]))
 sc.render.filepath=str(R/(stem+'.png'));bpy.ops.render.render(write_still=True)
render('contact',(.13,-.19,-.128),(0,0,.056),.14,[(.02,0,.012),(0,0,.00948),(0,0,.055)])
for ob in list(sc.objects):
 if ob.type=='MESH' and ob.name[:2] not in ['53','54','55','56','57','58','59','60']:bpy.data.objects.remove(ob,do_unlink=True)
for name,(verts,faces) in json.loads((R/'cuts.json').read_text()).items():
 ob=bpy.data.objects[name];mat=ob.data.materials[0];mesh=bpy.data.meshes.new(name+' section');mesh.from_pydata(verts,[],faces);mesh.update();ob.data=mesh;mesh.materials.append(mat)
render('cutaway',(.045,-.18,.067),(0,0,.021),.034,[(.0025,0,.023),(0,0,.010),(.009,0,.025)])
bpy.ops.wm.save_as_mainfile(filepath=str(R/'探头剖切场景.blend'),compress=True)
