def run():
    import json
    step = 200
    x0, x1 = -1600, 7000
    y0, y1 = -2200, 6400
    rows = []
    y = y0
    while y <= y1:
        chars = []
        x = x0
        while x <= x1:
            r = execute_tool('editor_toolset.toolsets.scene.SceneTools.trace_world', json.dumps({
                'start': {'x': x, 'y': y, 'z': 490},
                'end': {'x': x, 'y': y, 'z': -400}
            }))
            if isinstance(r, dict) and r.get('returnValue') is not None:
                z = 490 - r['returnValue']
                v = int(round((z + 400) / 10.0))
                v = max(0, min(89, v))
                chars.append(chr(33 + v))
            else:
                chars.append('~')  # нет хита
            x += step
        rows.append(''.join(chars))
        y += step
    return {'x0': x0, 'y0': y0, 'step': step, 'rows': rows}
