# Run Blender 4.x: blender -b --python Tools/prepare_enfusion_fbx.py -- <absolute project directory>
# Produces FBX interchange files, NOT native XOB or prefab. Inspect positions in Workbench.
import bpy,sys,pathlib,math
from mathutils import Vector
root=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
models=root/'Models'; dest=root/'FBX_Ready';dest.mkdir(exist_ok=True)
# Source GLB uses X longitudinal, presumed muzzle +X. Enfusion Blender export expects forward +Y.
# Map original +X to Blender +Y, original +Y to Blender -X; preserve Z.
def orient():
    bpy.ops.object.select_all(action='SELECT')
    for ob in bpy.context.selected_objects:
        if ob.type=='MESH':
            ob.rotation_euler[2]=math.pi/2
            bpy.context.view_layer.objects.active=ob
            bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
def empty(name,position):
    bpy.ops.object.empty_add(type='PLAIN_AXES',location=position)
    bpy.context.object.name=name
    return bpy.context.object
def export(name):
    bpy.ops.export_scene.fbx(filepath=str(dest/name),use_selection=False,object_types={'MESH','EMPTY'},
        axis_forward='Y',axis_up='Z',apply_unit_scale=True,use_custom_props=True,
        add_leaf_bones=False,mesh_smooth_type='FACE',bake_anim=False)
def clean():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
# Convert original visual LODs, retain all geometry and use named sockets on LOD0.
for idx,fn in enumerate(['MEY_Interceptor_LOD0_photo_guided.glb','MEY_Interceptor_LOD1.glb','MEY_Interceptor_LOD2.glb']):
    clean();bpy.ops.import_scene.gltf(filepath=str(models/fn));orient()
    for ob in list(bpy.context.scene.objects):
        if ob.type not in {'MESH'}: bpy.data.objects.remove(ob,do_unlink=True)
    for ob in bpy.context.scene.objects:
        if ob.type=='MESH':ob.name='TMWF_'+ob.name[:48]+'_LOD'+str(idx)
    if idx==0:
        # Socket coordinates are engineering placeholders based on bounding box, NOT surveyed pivots.
        empty('slot_magazine',(0.02,0.07,-0.025))
        empty('barrel_muzzle',(0.0,0.34,0.005))
        empty('barrel_chamber',(0.0,0.08,0.005))
        empty('eye',(0.0,-0.12,0.075))
        empty('snap_hand_right',(0.0,-0.13,-0.09))
        empty('snap_hand_left',(0.0,0.09,-0.075))
        empty('slot_optics',(0.0,-0.025,0.11))
    export('TMWF_Interceptor_body_LOD'+str(idx)+'.fbx')
# Export distinct OBJ meshes already split by previous stage.
for kind in ['magazine','bolts']:
    clean()
    f=models/('TMWF_Interceptor_'+kind+'_LOD0.obj')
    
    if hasattr(bpy.ops.wm, 'obj_import'):
        bpy.ops.wm.obj_import(filepath=str(f))
    else:
        bpy.ops.import_scene.obj(filepath=str(f))
    orient()
    if kind=='magazine':empty('snap_weapon',(0,0,0))
    export('TMWF_Interceptor_'+kind+'.fbx')
print('FBX_EXPORT_COMPLETED',dest)
