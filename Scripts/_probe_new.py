def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    A = 'editor_toolset.toolsets.actor.ActorTools'
    out = {}
    for folder in ['Growth/Room_11/02_Patina', 'Growth/Room_11/03_Clutch',
                   'Growth/Room_12/02_Patina', 'Growth/Room_12/03_Clutch']:
        r = execute_tool(S + '.get_actors_in_folder', json.dumps({'folder_path': folder}))
        pts = []
        for a in r['returnValue']:
            try:
                lb = execute_tool(A + '.get_label', json.dumps({'actor': {'refPath': a['refPath']}}))
                label = str(lb['returnValue'])
                if 'авто' not in label:
                    continue
                b = execute_tool(A + '.get_actor_bounds', json.dumps({'actor': {'refPath': a['refPath']}}))
                bv = b['returnValue']
                if isinstance(bv, str):
                    bv = json.loads(bv)
                mn = bv['min']; mx = bv['max']
                pts.append('%d,%d' % (round((mn['x']+mx['x'])/2), round((mn['y']+mx['y'])/2)))
            except Exception:
                pass
        out[folder] = ';'.join(pts)
    return out
