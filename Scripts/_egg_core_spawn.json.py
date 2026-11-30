import json

def run():
    out = {}
    S = 'editor_toolset.toolsets.scene.SceneTools'
    r = execute_tool(S + '.add_to_scene_from_asset', json.dumps({
        'asset_path': '/Game/Growth/Meshes/Egg_Core',
        'name': 'К12_Икринка_демо_ядро',
        'xform': {'location': {'x': 450, 'y': 3050, 'z': 6},
                  'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0},
                  'scale': {'x': 0.42, 'y': 0.42, 'z': 0.42}},
        'snap_to_ground': False}))
    out['spawn'] = r
    try:
        r2 = execute_tool(S + '.find_actors', json.dumps({'name': 'К12_Икринка', 'tag': '', 'collision_channels': []}))
        names = [a.get('name') or a.get('actorName') or '' for a in (r2.get('actors') or r2.get('returnValue') or [])] if isinstance(r2, dict) else r2
        out['eggs_r12'] = names
        # move core to folder
        for a in (r2.get('actors') or r2.get('returnValue') or []):
            nm = a.get('name') or ''
            if 'демо' in nm:
                execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': 'Growth/Room_12/03_Clutch'}))
        out['folders'] = 'ok'
    except Exception as e:
        out['err'] = str(e)
    return out
