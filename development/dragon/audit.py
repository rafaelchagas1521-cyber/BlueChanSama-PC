import unreal as u, json
from pathlib import Path
work=Path(__file__).resolve().parents[1]/'build/dragon'
spec=json.loads((work/'exports.json').read_text())
for part in spec['parts']:
    asset=u.EditorAssetLibrary.load_asset(part['path'])
    u.log('D_AUDIT '+part['name']+' '+str(asset.get_editor_property('skeleton')))
    for slot in list(asset.get_editor_property('materials'))[:2]:
        u.log('D_AUDIT '+str(slot.get_editor_property('material_interface')))
    deps=u.AssetRegistryHelpers.get_asset_registry().get_dependencies(part['path'],u.AssetRegistryDependencyOptions(include_hard_package_references=True))
    u.log('D_AUDIT deps '+str(deps)[:250])
