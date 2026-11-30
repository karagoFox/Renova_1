def run():
    import json
    M = 'editor_toolset.toolsets.material.MaterialTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    base = '/Game/Growth/Materials/M_Growth_ZombieSkin_Pulse.M_Growth_ZombieSkin_Pulse'
    mat = {'refPath': base}

    def add(cls, x, y):
        r = execute_tool(M + '.add_expression', json.dumps({
            'material_or_function': mat,
            'expression_class': {'refPath': '/Script/Engine.' + cls},
            'x': x, 'y': y}))
        rv = r['returnValue']
        if isinstance(rv, dict):
            return rv.get('refPath') or rv.get('expression', {}).get('refPath')
        return str(rv)

    def setp(ref, values):
        execute_tool(O + '.set_properties', json.dumps({
            'instance': {'refPath': ref}, 'values': json.dumps(values)}))

    def connect(frm, to, to_input, frm_out=''):
        execute_tool(M + '.connect_expressions', json.dumps({
            'from_expression': {'refPath': frm}, 'from_output_name': frm_out,
            'to_expression': {'refPath': to}, 'to_input_name': to_input}))

    log = []
    # 1. скорость: Constant_0 -> 0.2
    setp(base + ':MaterialExpressionConstant_0', {'R': 0.2})
    log.append('speed set')

    # 2. ноды фазы
    n_objpos = add('MaterialExpressionObjectPositionWS', -1400, 400)
    n_c3v = add('MaterialExpressionConstant3Vector', -1400, 600)
    n_dot = add('MaterialExpressionDotProduct', -1200, 500)
    n_sine = add('MaterialExpressionSine', -1050, 500)
    n_c43k = add('MaterialExpressionConstant', -1200, 700)
    n_mul1 = add('MaterialExpressionMultiply', -900, 550)
    n_frac = add('MaterialExpressionFrac', -750, 550)
    n_c2pi = add('MaterialExpressionConstant', -750, 700)
    n_mul2 = add('MaterialExpressionMultiply', -600, 550)
    n_add = add('MaterialExpressionAdd', -450, 400)
    log.append('nodes added')

    setp(n_c3v, {'Constant': {'R': 12.9898, 'G': 78.233, 'B': 37.719, 'A': 0.0}})
    setp(n_c43k, {'R': 43758.5453})
    setp(n_c2pi, {'R': 6.2831853})
    log.append('consts set')

    mult3 = base + ':MaterialExpressionMultiply_3'
    sine0 = base + ':MaterialExpressionSine_0'
    connect(n_objpos, n_dot, 'A')
    connect(n_c3v, n_dot, 'B')
    connect(n_dot, n_sine, '')
    connect(n_sine, n_mul1, 'A')
    connect(n_c43k, n_mul1, 'B')
    connect(n_mul1, n_frac, '')
    connect(n_frac, n_mul2, 'A')
    connect(n_c2pi, n_mul2, 'B')
    connect(n_mul2, n_add, 'B')
    connect(mult3, n_add, 'A')
    log.append('chain wired')

    # 3. переподключить Sine_0 на выход Add
    try:
        execute_tool(M + '.disconnect_expressions', json.dumps({
            'material_or_function': mat,
            'expression': {'refPath': sine0}, 'input_name': ''}))
        log.append('sine0 disconnected (named)')
    except Exception as e:
        log.append('disc err: ' + str(e)[:100])
    connect(n_add, sine0, '')
    log.append('sine0 reconnected')

    execute_tool(M + '.recompile', json.dumps({'material_or_function': mat}))
    log.append('recompiled')
    return {'log': log, 'nodes': [n_objpos, n_c3v, n_dot, n_sine, n_c43k, n_mul1, n_frac, n_c2pi, n_mul2, n_add]}
