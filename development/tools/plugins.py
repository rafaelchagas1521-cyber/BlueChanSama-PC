from pathlib import Path
import sys, bpy
root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / '.local' / sub) for sub in ('UEFormat','FBX')]
import io_scene_ueformat, addon
io_scene_ueformat.register()
addon.register()
print(bpy.ops.uf.import_uemodel.get_rna_type().name)
print(bpy.ops.export_scene.stellar_blade_fbx.get_rna_type().name)
