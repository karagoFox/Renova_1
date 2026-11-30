def run():
    import json
    M = 'editor_toolset.toolsets.material.MaterialTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    base = '/Game/Growth/Materials/M_Growth_ZombieSkin_Pulse.M_Growth_ZombieSkin_Pulse'
    mat = {'refPath': base}
    out = {}
    consts = {}
    for i in range(5):
        ref = {'refPath': base + ':MaterialExpressionConstant_%d' % i}
        try:
            r = execute_tool(O + '.get_properties', json.dumps({'object': ref, 'property_names': ['R']}))
            consts['Constant_%d' % i] = str(r['returnValue'])
        except Exception as e:
            consts['Constant_%d' % i] = 'ERR ' + str(e)[:80]
    out['consts'] = consts
    wiring = {}
    for node in ['MaterialExpressionMultiply_3', 'MaterialExpressionSine_0', 'MaterialExpressionTime_0',
                 'MaterialExpressionAdd_0', 'MaterialExpressionMultiply_2',
                 'MaterialExpressionMax_0', 'MaterialExpressionPower_0']:
        ref = {'refPath': base + ':' + node}
        try:
            r = execute_tool(M + '.get_expression_inputs', json.dumps({'material_or_function': mat, 'expression': ref}))
            wiring[node] = str(r['returnValue'])[:500]
        except Exception as e:
            wiring[node] = 'ERR ' + str(e)[:80]
    out['wiring'] = wiring
    return out
