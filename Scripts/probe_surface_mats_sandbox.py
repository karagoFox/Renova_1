# -*- coding: utf-8 -*-
"""Дамп: все Пол/Потолок акторы, их Z, материалы и текстурные параметры."""
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
OUT = 'E:/Games-with-AI/Renova 5.8/Saved/surface_mats_dump.json'


def call(prefix, tool, args):
    res = execute_tool(prefix + tool, json.dumps(args))
    rv = res['returnValue'] if 'returnValue' in res else res
    return json.loads(json.dumps(rv))


def run():
    rows = []
    refs = []
    for pat in ('Пол', 'Потолок'):
        for ref in call(SCN, 'find_actors', {'name': pat, 'tag': '', 'collision_channels': []}) or []:
            refs.append(ref)
    for ref in refs:
        try:
            lab = call(ACT, 'get_label', {'actor': ref}) or ''
        except Exception:
            continue
        if not (('Пол' in lab) or ('Потолок' in lab)):
            continue
        xf = call(ACT, 'get_actor_transform', {'actor': ref})
        z = xf['location']['z'] if xf else 0
        mats = []
        for comp in call(ACT, 'get_components', {'actor': ref}) or []:
            cp = comp.get('refPath', '')
            if 'StaticMeshComponent' not in cp:
                continue
            props = call(OBJ, 'get_properties', {
                'instance': comp,
                'properties': ['StaticMesh', 'OverrideMaterials']})
            if isinstance(props, str):
                props = json.loads(props)
            props = props or {}
            sm = props.get('StaticMesh')
            mesh = sm.get('refPath') if isinstance(sm, dict) else None
            for m in props.get('OverrideMaterials') or []:
                if isinstance(m, dict) and m.get('refPath'):
                    mats.append(m['refPath'])
        rows.append({'label': lab, 'z': z, 'mesh': mesh, 'mats': mats})
    rows.sort(key=lambda r: (r['z'], r['label']))
    # текстурные параметры уникальных материалов
    matinfo = {}
    for path in sorted({m for r in rows for m in r['mats']}):
        try:
            props = call(OBJ, 'get_properties', {
                'instance': {'refPath': path},
                'properties': ['Parent', 'TextureParameterValues']})
        except Exception as e:
            matinfo[path] = {'parent': None, 'textures': [],
                             'note': 'base material or unreadable'}
            continue
        if isinstance(props, str):
            props = json.loads(props)
        props = props or {}
        par = props.get('Parent')
        texs = []
        for t in props.get('TextureParameterValues') or []:
            info = t.get('ParameterInfo') or t.get('parameter_info') or {}
            val = t.get('ParameterValue') or t.get('parameter_value') or {}
            texs.append({'name': info.get('Name') or info.get('name'),
                         'tex': val.get('refPath') if isinstance(val, dict) else None})
        matinfo[path] = {'parent': par.get('refPath') if isinstance(par, dict) else None,
                         'textures': texs}
    call('editor_toolset.toolsets.asset.AssetTools.', 'write_file', {
        'file_path': OUT,
        'content': json.dumps({'rows': rows, 'matinfo': matinfo}, ensure_ascii=False, indent=2)})
    return {'ok': True, 'actors': len(rows), 'unique_mats': len(matinfo), 'dump': OUT}
