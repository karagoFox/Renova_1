# -*- coding: utf-8 -*-
"""Материалы акторов пола и потолка -4: Cube*, Floor*, Потолок_-4, АМ_Потолок_*."""
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
OUT = 'E:/Games-with-AI/Renova 5.8/Saved/m4_surface_dump.json'


def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        if isinstance(rv, str):
            try:
                rv = json.loads(rv)
            except Exception:
                pass
        return json.loads(json.dumps(rv))

    refs, seen = [], set()
    for pat in ('Cube', 'Floor', 'Потолок_-4', 'АМ_Потолок'):
        for ref in call(SCN, 'find_actors', {'name': pat, 'tag': '', 'collision_channels': []}) or []:
            key = ref.get('refPath')
            if key not in seen:
                seen.add(key)
                refs.append(ref)
    rows = []
    for ref in refs:
        try:
            lab = call(ACT, 'get_label', {'actor': ref}) or ''
            xf = call(ACT, 'get_actor_transform', {'actor': ref})
            z = xf['location']['z']
            sc = xf['scale']
            mats = []
            mesh = None
            for comp in call(ACT, 'get_components', {'actor': ref}) or []:
                if 'StaticMeshComponent' not in comp.get('refPath', ''):
                    continue
                props = call(OBJ, 'get_properties', {
                    'instance': comp,
                    'properties': ['StaticMesh', 'OverrideMaterials']})
                sm = props.get('StaticMesh')
                mesh = sm.get('refPath') if isinstance(sm, dict) else mesh
                for m in props.get('OverrideMaterials') or []:
                    if isinstance(m, dict) and m.get('refPath'):
                        mats.append(m['refPath'])
            rows.append({'label': lab, 'z': z, 'scale': sc, 'mesh': mesh, 'mats': mats,
                         'ref': ref.get('refPath')})
        except Exception as e:
            rows.append({'label': 'ERR', 'err': str(e)[:120]})
    rows.sort(key=lambda r: (r.get('z', 0), r.get('label', '')))
    call('editor_toolset.toolsets.asset.AssetTools.', 'write_file', {
        'file_path': OUT,
        'content': json.dumps(rows, ensure_ascii=False, indent=2)})
    return {'ok': True, 'actors': len(rows)}
