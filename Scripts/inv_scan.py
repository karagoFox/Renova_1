import unreal, json, sys
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path('/Game', recursive=True)
out = []
for a in assets:
    if a.asset_class_path.asset_name == 'StaticMesh':
        p = str(a.package_name)
        out.append(p)
out = sorted(set(out))
with open(r'E:\Games-with-AI\Renova 5.8\Scripts\inv_all_meshes.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=0)
print('STATIC_MESH_COUNT', len(out))
