import bpy, json, math, os, sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;OUT=R/'figures';OUT.mkdir(exist_ok=True)
mode=os.environ.get('BRIDGE_RENDER_MODE','assembly')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=48;scene.render.threads_mode='FIXED';scene.render.threads=6;scene.cycles.use_denoising=True
scene.render.resolution_x=1800;scene.render.resolution_y=1600;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
scene.render.film_transparent=True;scene.world.color=(.8,.8,.8);scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.render.image_settings.color_mode='RGBA'
world=scene.world;world.use_nodes=True;next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value=(.95,.96,.97,1);next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=.4
colors={'Al':(.43,.51,.59,1),'Steel':(.11,.15,.18,1),'Spring':(.57,.30,.075,1),'Polymer':(.025,.26,.31,1),'Rubber':(.016,.026,.032,1),'Sensor':(.06,.10,.16,1)}
mats={}
for name,col in colors.items():
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=col;bs.inputs['Metallic'].default_value=.4 if name in ['Al','Steel','Spring'] else .0;bs.inputs['Roughness'].default_value=.30 if name in ['Al','Steel'] else .46;mats[name]=m
objects=[]
for m in json.load(open(R/'cam_cartridge_c/meshes.json')):
 mesh=bpy.data.meshes.new(m['name']);mesh.from_pydata([[x*.001 for x in v] for v in m['vertices']],[],m['triangles']);mesh.update();ob=bpy.data.objects.new(m['name'],mesh);bpy.context.collection.objects.link(ob);ob.data.materials.append(mats[m['material']]);objects.append(ob)
 if m['name']=='03_side_plate_-8.5' or m['name']=='04_shaft_bearing_-8.5':ob.hide_render=True
 if m['name']=='01_working_cam':ob.data.materials[0]=mats['Spring']
 for polygon in mesh.polygons:polygon.use_smooth=True
 if hasattr(mesh,'set_sharp_from_angle'):mesh.set_sharp_from_angle(angle=math.radians(32))
 bevel=ob.modifiers.new('Machined edge highlights','BEVEL');bevel.width=.00008;bevel.segments=2;bevel.limit_method='ANGLE'
 if mode=='exploded':ob.location.z={'fixed':.040,'normal':.014,'x_carriage':-.007,'y_carriage':-.028,'tilt_x':-.050,'tilt_xy':-.074,'probe_carriage':-.074}[m['module']]
 if mode=='application':ob.rotation_euler[1]=-math.pi/2;ob.location=(.012,0,.45)

def material(name,col,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.6;bs.inputs['Metallic'].default_value=metal;return m
concrete=material('Concrete',(.62,.65,.64));carbon=material('Airframe',(.045,.065,.08),.2);prop=material('Propeller',(.12,.15,.17),.1);blue=material('Approach',(.035,.32,.53));orange=material('Reaction',(.66,.28,.06))
def cube(name,loc,scale,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);b=o.modifiers.new('Edge','BEVEL');b.width=.003 if mode=='application' else .0002;b.segments=3;return o

def cylinder(name,a,b,r,mat):
 a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat);return o

def arrow(name,a,b,r,mat):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();c=b-d*r*4;cylinder(name,a,c,r,mat);bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r*2.5,radius2=0,depth=r*5,location=(c+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat)
if mode=='application':
 cube('Representative bridge pier wall',(.04,0,.43),(.065,.85,.68),concrete);cube('Bridge soffit',(-.13,0,.80),(.40,.94,.09),concrete)
 cube('Quadrotor body',(-.45,0,.45),(.14,.11,.055),carbon)
 for sx in [-1,1]:
  for sy in [-1,1]:
   pos=(-.45+sx*.18,sy*.18,.45);cylinder('Arm',(-.45,0,.45),pos,.009,carbon);cylinder('Motor',(pos[0],pos[1],.44),(pos[0],pos[1],.475),.018,carbon)
   bpy.ops.mesh.primitive_torus_add(major_segments=80,minor_segments=8,location=(pos[0],pos[1],.48),major_radius=.087,minor_radius=.001);bpy.context.object.data.materials.append(prop)
   q=cube('Propeller',(pos[0],pos[1],.481),(.17,.012,.002),prop);q.rotation_euler[2]=sx*sy*.4
 cylinder('Payload boom',(-.40,0,.45),(-.089,0,.45),.008,carbon)
 arrow('Approach',(-.32,-.04,.32),(-.10,-.04,.32),.003,blue);arrow('Reaction',(-.03,-.04,.59),(-.19,-.04,.59),.003,orange)
 target=Vector((-.28,0,.44));camloc=(-1.05,-1.20,.94);scale=1.16;scene.render.resolution_x=2400;scene.render.resolution_y=1650
else:
 target=Vector((0,0,.027));camloc=(.085,-.13,.075);scale=.073
# White ground close to the model for soft, truthful depth cues.
z=.001
if mode!='application':
 ground=material('Ground',(.94,.95,.96));cube('Ground',(0,0,z-.006),(.6,.6,.002),ground).is_shadow_catcher=True
bpy.ops.object.camera_add(location=camloc);cam=bpy.context.object;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;scene.camera=cam
for loc,power,size in [((.15,-.25,.40),35,.30),((-.22,-.10,.22),18,.25),((.12,.25,.30),28,.22)]:
 if mode=='application':loc=tuple(x*4 for x in loc);power*=4;size*=3
 else:power*=.03
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.rotation_euler=(target-l.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(OUT/('近恒力探头_C_论文透明.png'));bpy.ops.wm.save_as_mainfile(filepath=str(R/'cam_cartridge_c'/('scene_'+mode+'_paper.blend')));bpy.ops.render.render(write_still=True)
print('Rendered',mode,flush=True)
