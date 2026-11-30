def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    A = 'editor_toolset.toolsets.actor.ActorTools'
    out = {}
    folders = []
    for rn in [1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14]:
        for sub in ['02_Patina', '03_Clutch']:
            folders.append('Growth/Room_%02d/%s' % (rn, sub))
    for folder in folders:
        try:
            r = execute_tool(S + '.get_actors_in_folder', json.dumps({'folder_path': folder}))
            actors = r['returnValue']
        except Exception:
            continue
        pts = []
        for a in actors:
            try:
                lb = execute_tool(A + '.get_label', json.dumps({'actor': {'refPath': a['refPath']}}))
                label = str(lb['returnValue'])
                if 'авто' not in label and 'тропа' not in label:
                    continue
                b = execute_tool(A + '.get_actor_bounds', json.dumps({'actor': {'refPath': a['refPath']}}))
                bv = b['returnValue']
                if isinstance(bv, str):
                    bv = json.loads(bv)
                mn = bv['min']; mx = bv['max']
                pts.append('%d,%d' % (round((mn['x']+mx['x'])/2), round((mn['y']+mx['y'])/2)))
            except Exception:
                pass
        if pts:
            out[folder] = ';'.join(pts)
    return out
