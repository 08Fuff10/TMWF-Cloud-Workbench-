# Execute with Blender: blender -b --python convert_obj_to_fbx_blender.py -- <Models folder>
# Conversion is performed by Blender, not by this package.
import bpy,sys,pathlib
folder=pathlib.Path(sys.argv[sys.argv.index("--")+1]) if "--" in sys.argv else pathlib.Path("Models")
for path in sorted(folder.glob("*.obj")):
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    bpy.ops.wm.obj_import(filepath=str(path.resolve()))
    # Model's forward direction must be checked visually before native import.
    bpy.ops.export_scene.fbx(filepath=str(path.with_suffix(".fbx").resolve()),use_selection=False,axis_forward="Y",axis_up="Z",add_leaf_bones=False,apply_unit_scale=True)
    print("EXPORTED",path.with_suffix(".fbx"))
