"""Run under UE4Editor-Cmd in the disposable SBTest project."""
import unreal as u
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).name!='SBTest':
    raise RuntimeError("Use the isolated test project")
tools=u.AssetToolsHelpers.get_asset_tools()
report={}
for f in sorted((root/'build').glob('0?_*.fbx')):
    skeletal=f.name.startswith('05')
    task=u.AssetImportTask()
    ui=u.FbxImportUI()
    ui.set_editor_property('automated_import_should_detect_type',False)
    ui.set_editor_property('import_mesh',True)
    ui.set_editor_property('import_as_skeletal',skeletal)
    ui.set_editor_property('import_materials',False)
    ui.set_editor_property('import_textures',False)
    ui.set_editor_property('import_animations',False)
    ui.set_editor_property('create_physics_asset',False)
    kind=u.FBXImportType.FBXIT_SKELETAL_MESH if skeletal else u.FBXImportType.FBXIT_STATIC_MESH
    ui.set_editor_property('mesh_type_to_import',kind)
    if not skeletal:
        data=ui.get_editor_property('static_mesh_import_data')
        data.set_editor_property('combine_meshes',True)
        data.set_editor_property('auto_generate_collision',False)
        data.set_editor_property('generate_lightmap_u_vs',False)
    for key,val in dict(automated=True,replace_existing=True,save=True,filename=str(f),
                        destination_path='/Game/Study',destination_name='D_'+f.stem,options=ui).items():
        task.set_editor_property(key,val)
    tools.import_asset_tasks([task])
    assets=list(task.get_editor_property('imported_object_paths'))
    types=[u.load_asset(a).get_class().get_name() for a in assets]
    expected='SkeletalMesh' if skeletal else 'StaticMesh'
    if expected not in types:
        raise RuntimeError(str((f.name,assets,types)))
    if skeletal:
        mesh=next(u.load_asset(a) for a in assets if isinstance(u.load_asset(a),u.SkeletalMesh))
        skeleton=mesh.get_editor_property('skeleton')
        if not skeleton:
            raise RuntimeError('No skeleton')
        u.EditorAssetLibrary.save_loaded_asset(skeleton,False)
        u.log('D_SKELETON '+skeleton.get_path_name())
    report[f.name]=dict(paths=assets,types=types)
if len(report)!=5:
    raise RuntimeError('Missing FBX')
(root/'build'/'ue-report.json').write_text(json.dumps(report,indent=2))
u.log('D_IMPORT_OK')
