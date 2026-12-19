"""Load a locally exported mesh in centimeters next to the fitting study."""
from pathlib import Path
import sys
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plugins import root
source=root/'.local'/'imports'
files=sorted(source.rglob('*.uemodel'))
if not files:
    raise SystemExit('No .uemodel files under .local/imports')
b.ops.wm.open_mainfile(filepath=str(root/'build/D-fit.blend'))
settings=b.context.scene.uf_settings
settings.scale_factor=1.0
settings.import_sockets=False
settings.reorient_bones=False
for file in files:
    before=set(b.data.objects)
    result=b.ops.uf.import_uemodel(directory=str(file.parent),files=[{'name':file.name}])
    extra=set(b.data.objects)-before
    if 'FINISHED' not in result or not any(o.type=='MESH' for o in extra):
        raise RuntimeError(file.name)
    col=b.data.collections.new(file.stem)
    b.context.scene.collection.children.link(col)
    for o in extra:
        for c in list(o.users_collection):c.objects.unlink(o)
        col.objects.link(o)
    print(file.name,'meshes',sum(o.type=='MESH' for o in extra))
b.ops.wm.save_as_mainfile(filepath=str(root/'build/D-comparison.blend'))

