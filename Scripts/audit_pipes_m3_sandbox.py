# -*- coding: utf-8 -*-
"""ProgrammaticToolset: дамп и раскладка по папкам только трубной сети -3."""
import json
import re

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'
OUT = 'E:/Games-with-AI/Renova 5.8/Saved/pipes_m3_dump.json'
EXPECTED = set(json.loads(r'''__EXPECTED__'''))


def call(prefix, tool, args):
    res = execute_tool(prefix + tool, json.dumps(args))
    rv = res.get('returnValue')
    if isinstance(rv, str):
        try:
            rv = json.loads(rv)
        except Exception:
            pass
    return rv


def label(ref):
    return call(ACT, 'get_label', {'actor': ref}) or ''


def room_for(text):
    m = re.search(r'M3_(?:T_)?R(\d\d)', text)
    if m:
        return 'Room_' + m.group(1)
    m = re.search(r'M3_(?:T_)?C(\d+)', text)
    if m:
        return 'Corr_' + m.group(1)
    return None


def mesh_of(ref):
    comps = call(ACT, 'get_components', {'actor': ref}) or []
    for comp in comps:
        cp = comp['refPath']
        if 'StaticMeshComponent' not in cp:
            continue
        props = call(OBJ, 'get_properties', {
            'instance': comp, 'properties': ['StaticMesh']})
        if isinstance(props, str):
            props = json.loads(props)
        sm = (props or {}).get('StaticMesh')
        if isinstance(sm, dict):
            return sm.get('refPath')
    return None


def run():
    rows = []
    counts = {}
    paths = 0
    obsolete_paths = 0
    for ref in call(SCN, 'find_actors', {
            'name': 'АМ_Путь_M3_', 'tag': '', 'collision_channels': []}) or []:
        lab = label(ref)
        if not lab.startswith('АМ_Путь_M3_'):
            continue
        room = room_for(lab)
        folder = 'Pipes_M3/' + (room or 'Unassigned')
        call(SCN, 'set_actor_folder', {'actor': ref, 'folder_path': folder})
        xf = call(ACT, 'get_actor_transform', {'actor': ref})
        bb = call(ACT, 'get_actor_bounds', {'actor': ref})
        kind = 'fitting' if '_Фитинг_' in lab else 'pipe'
        counts[room] = counts.get(room, {'pipe': 0, 'fitting': 0})
        counts[room][kind] += 1
        rows.append({'label': lab, 'ref': ref.get('refPath'), 'room': room,
                     'kind': kind, 'transform': xf, 'bounds': bb,
                     'mesh': mesh_of(ref)})
    for ref in call(SCN, 'find_actors', {
            'name': 'Трасса_M3_', 'tag': '', 'collision_channels': []}) or []:
        lab = label(ref)
        if lab.startswith('Трасса_M3_') and lab not in EXPECTED:
            call(SCN, 'remove_from_scene', {'actor': ref})
            obsolete_paths += 1
        elif lab.startswith('Трасса_M3_'):
            call(SCN, 'set_actor_folder', {'actor': ref, 'folder_path': 'Pipes_M3/Paths'})
            paths += 1
    rows.sort(key=lambda r: r['label'])
    call(AST, 'write_file', {'file_path': OUT,
                            'content': json.dumps(rows, ensure_ascii=False, indent=2)})
    return {'ok': True, 'actors': len(rows), 'paths': paths,
            'obsolete_paths_removed': obsolete_paths,
            'pipes': sum(v['pipe'] for v in counts.values()),
            'fittings': sum(v['fitting'] for v in counts.values()),
            'rooms': counts, 'dump': OUT}
