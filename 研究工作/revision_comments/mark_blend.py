import bpy,hashlib,array,json
from pathlib import Path
p=Path(bpy.data.filepath)
def geometry():
 h=hashlib.sha256()
 for ob in sorted(bpy.data.objects,key=lambda x:x.name):
  h.update((ob.name+ob.type+str(list(ob.matrix_world))).encode())
 for me in sorted(bpy.data.meshes,key=lambda x:x.name):
  a=array.array('f',[0.0])*(len(me.vertices)*3);me.vertices.foreach_get('co',a);h.update(me.name.encode());h.update(a.tobytes());h.update(str(len(me.polygons)).encode())
 return h.hexdigest()
before=geometry()
for s in bpy.data.scenes:s['ownership']='项目团队';s.render.filepath='//模型预览.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,check_existing=False)
bpy.ops.wm.open_mainfile(filepath=str(p))
assert geometry()==before
assert all(s['ownership']=='项目团队' for s in bpy.data.scenes)
print('OWNERSHIP_AND_GEOMETRY_VERIFIED',p.name,before)
