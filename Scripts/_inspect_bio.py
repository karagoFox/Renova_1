def run():
    import json
    M = 'editor_toolset.toolsets.material.MaterialTools'
    base = '/Game/Growth/Materials/M_Growth_Biomass_Pulse.M_Growth_Biomass_Pulse'
    mat = {'refPath': base}
    r = execute_tool(M + '.get_expressions', json.dumps({'material_or_function': mat}))
    exprs = r['returnValue']
    names = []
    for e in exprs:
        rp = e['refPath']
        names.append(rp.split(':')[-1])
    # интересуют ноды фазы
    interesting = [n for n in names if any(k in n for k in ('ObjectPosition', 'Dot', 'Frac', 'Sine', 'Multiply', 'Add', 'Constant', 'Time'))]
    wiring = {}
    for n in interesting:
        ref = {'refPath': base + ':' + n}
        try:
            w = execute_tool(M + '.get_expression_inputs', json.dumps({'material_or_function': mat, 'expression': ref}))
            wiring[n] = str(w['returnValue'])[:600]
        except Exception as e:
            wiring[n] = 'ERR'
    return {'count': len(names), 'names': names, 'wiring': wiring}
