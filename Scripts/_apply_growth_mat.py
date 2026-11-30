def run():
    import json
    MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools'
    SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools'
    A = 'editor_toolset.toolsets.asset.AssetTools'
    log = []

    # 1. создать инстанс (или пропустить, если есть)
    ex = execute_tool(A + '.exists', json.dumps({'path': '/Game/Growth/Materials/MI_Growth_ZombieSkin_Pulse'}))
    if not ex['returnValue']:
        r = execute_tool(MI + '.create', json.dumps({
            'parent': {'refPath': '/Game/Growth/Materials/M_Growth_ZombieSkin_Pulse.M_Growth_ZombieSkin_Pulse'},
            'folder_path': '/Game/Growth/Materials',
            'asset_name': 'MI_Growth_ZombieSkin_Pulse'}))
        log.append('create: ' + str(r['returnValue'])[:200])
    else:
        log.append('instance exists')

    mi_ref = {'refPath': '/Game/Growth/Materials/MI_Growth_ZombieSkin_Pulse.MI_Growth_ZombieSkin_Pulse'}
    execute_tool(MI + '.set_parameter_override', json.dumps({'instance': mi_ref, 'name': 'PulseAmp', 'override': True}))
    execute_tool(MI + '.set_scalar_parameter', json.dumps({'instance': mi_ref, 'name': 'PulseAmp', 'value': 4}))
    log.append('pulseamp=4')

    execute_tool(A + '.save_assets', json.dumps({'asset_paths': [
        '/Game/Growth/Materials/M_Growth_ZombieSkin_Pulse',
        '/Game/Growth/Materials/MI_Growth_ZombieSkin_Pulse']}))
    log.append('saved mats')

    # 2. назначить на меши наростов
    meshes = ['Growth_blob_S', 'Growth_blob_M', 'Growth_blob_L',
              'Growth_wall_M', 'Growth_column', 'Growth_cluster']
    for name in meshes:
        ref = '/Game/Growth/Meshes/UV/%s.%s' % (name, name)
        try:
            slots = execute_tool(SM + '.get_material_slots', json.dumps({'mesh': {'refPath': ref}}))
            for s in slots['returnValue']:
                sn = s if isinstance(s, str) else str(s)
                execute_tool(SM + '.set_material', json.dumps({
                    'mesh': {'refPath': ref}, 'slot_name': sn,
                    'material': mi_ref}))
            execute_tool(A + '.save_assets', json.dumps({'asset_paths': ['/Game/Growth/Meshes/UV/' + name]}))
            log.append(name + ' ok')
        except Exception as e:
            log.append(name + ' ERR ' + str(e)[:80])
    return {'log': log}
