def run():
    import json
    res = []
    step = 200
    y = 4300
    while y <= 6600:
        x = 4400
        chars = []
        while x <= 6900:
            r = execute_tool('editor_toolset.toolsets.scene.SceneTools.trace_world', json.dumps({
                'start': {'x': x, 'y': y, 'z': 1000},
                'end': {'x': x, 'y': y, 'z': 480}
            }))
            if isinstance(r, dict) and r.get('returnValue') is not None:
                z = 1000 - r['returnValue']
                v = int(round((z - 400) / 10.0))
                v = max(0, min(89, v))
                chars.append(chr(33 + v))
            else:
                chars.append('~')
            x += step
        res.append(''.join(chars))
        y += step
    return {'x0': 4400, 'y0': 4300, 'step': step, 'zbase': 400, 'rows': res}
