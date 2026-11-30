def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    jobs = [('К12_Налёт_авто', 'Growth/Room_12/02_Patina'),
            ('К12_Икринка_авто', 'Growth/Room_12/03_Clutch'),
            ('К11_Налёт_авто', 'Growth/Room_11/02_Patina'),
            ('К11_Икринка_авто', 'Growth/Room_11/03_Clutch')]
    moved = {}
    for prefix, folder in jobs:
        r = execute_tool(S + '.find_actors', json.dumps({'name': prefix, 'tag': '', 'collision_channels': []}))
        cnt = 0
        for a in r['returnValue']:
            execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': folder}))
            cnt += 1
        moved[prefix] = cnt
    # verify
    ver = {}
    for prefix, folder in jobs:
        r = execute_tool(S + '.get_actors_in_folder', json.dumps({'folder_path': folder}))
        ver[folder] = len(r['returnValue'])
    return {'moved': moved, 'in_folders': ver}
