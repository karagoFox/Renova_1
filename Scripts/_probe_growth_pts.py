EXISTING = {'Room_01': ['01_Slime', '02_Patina', '03_Clutch'], 'Room_02': ['01_Slime'], 'Room_03': ['01_Slime'], 'Room_04': ['01_Slime'], 'Room_05': ['01_Slime'], 'Room_06': ['01_Slime', '02_Patina', '03_Clutch'], 'Room_07': ['01_Slime'], 'Room_08': ['01_Slime', '02_Patina', '03_Clutch'], 'Room_09': ['01_Slime'], 'Room_10': ['01_Slime'], 'Room_11': ['01_Slime', '02_Patina', '03_Clutch'], 'Room_12': ['01_Slime', '02_Patina', '03_Clutch'], 'Room_13': ['01_Slime'], 'Room_14': ['01_Slime']}
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    A = 'editor_toolset.toolsets.actor.ActorTools'
    out = {}
    for room, subs in EXISTING.items():
        pts = []
        for sub in subs:
            folder = '%s/%s' % (room, sub)
            r = execute_tool(S + '.get_actors_in_folder', json.dumps({'folder_path': 'Growth/' + folder}))
            for a in r['returnValue']:
                try:
                    b = execute_tool(A + '.get_actor_bounds', json.dumps({'actor': {'refPath': a['refPath']}}))
                    bv = b['returnValue']
                    if isinstance(bv, str):
                        bv = json.loads(bv)
                    mn = bv['min']; mx = bv['max']
                    pts.append('%d,%d,%d' % (round((mn['x']+mx['x'])/2), round((mn['y']+mx['y'])/2), round((mn['z']+mx['z'])/2)))
                except Exception:
                    pass
        out[room] = ';'.join(pts)
    return out
