# -*- coding: utf-8 -*-
import json

SANDBOX = r'''
import json, math
def jload(p):
    f = open(p, 'r', encoding='utf-8')
    d = json.load(f)
    f.close()
    return d
PLAN = jload(r'E:\Games-with-AI\Renova 5.8\Scripts\props_plan.json')
B = jload(r'E:\Games-with-AI\Renova 5.8\Scripts\ut_bounds.json')
WALLS = jload(r'E:\Games-with-AI\Renova 5.8\Scripts\walls_m4.json')
OCC = jload(r'E:\Games-with-AI\Renova 5.8\Scripts\occupied_m4.json')
EXTRA = [[2450,4060,150],[2300,615,150],[5300,2600,200],[5850,2950,200],[150,2380,150],[-450,2660,100],[-450,2830,100]]
for e in EXTRA:
    OCC.append([e[0], e[1], e[2], 'extra'])
def call(tool, args):
    r = execute_tool(tool, json.dumps(args))
    try:
        return r['returnValue']
    except Exception:
        return r
def run():
    summary = []
    for room, cfg in PLAN['rooms'].items():
        x0, y0, x1, y1, specs = cfg[0], cfg[1], cfg[2], cfg[3], cfg[4]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        walls = []
        for w in WALLS:
            wcx, wcy = w['cx'], w['cy']
            if x0 - 250 <= wcx <= x1 + 250 and y0 - 250 <= wcy <= y1 + 250:
                walls.append(w)
        walls.sort(key=lambda w: (w['cx'] - cx) ** 2 + (w['cy'] - cy) ** 2)
        if not walls:
            summary.append('R' + room + ' no walls')
            continue
        occ = list(OCC)
        for spec in specs:
            model, count, mode = spec[0], spec[1], spec[2]
            if room not in ('13','14') or count == 0:
                continue
            placed = 0
            attempts = 0
            for w in walls:
                if placed >= count or attempts > 80:
                    break
                along_x = w['ex'] >= w['ey']
                for t in (0.2, 0.4, 0.6, 0.8, 0.1, 0.3, 0.5, 0.7, 0.9):
                    if placed >= count or attempts > 80:
                        break
                    attempts += 1
                    if along_x:
                        px = w['cx'] - w['ex'] + 2 * w['ex'] * t
                        py = w['cy']
                    else:
                        px = w['cx']
                        py = w['cy'] - w['ey'] + 2 * w['ey'] * t
                    dx, dy = cx - w['cx'], cy - w['cy']
                    if along_x:
                        ny = 1.0 if dy >= 0 else -1.0
                        nx = 0.0
                    else:
                        nx = 1.0 if dx >= 0 else -1.0
                        ny = 0.0
                    if mode == 'wire':
                        mdl = PLAN['wires'][placed % len(PLAN['wires'])]
                        ln = B[mdl]['size'][0]
                        if along_x:
                            sx = px - ln / 2.0
                            sy = py + ny * 25.0
                            yaww = 0.0
                        else:
                            sx = px + nx * 25.0
                            sy = py - ln / 2.0
                            yaww = 90.0
                        zc = w['cz'] + 300.0
                        try:
                            a = call('editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset', {'asset_path': PLAN['paths'][mdl], 'name': 'SM_R' + room + '_Wire_' + str(placed), 'xform': {'location': {'x': sx, 'y': sy, 'z': zc}, 'rotation': {'pitch': 0, 'yaw': yaww, 'roll': 0}}})
                            call('editor_toolset.toolsets.scene.SceneTools.set_actor_folder', {'actor': a, 'folder_path': 'Art/Room_' + room})
                            placed += 1
                        except Exception as e:
                            summary.append('wire ERR ' + str(e)[:80])
                        continue
                    P = PLAN['props'][model]
                    depth = P['depth']
                    qx = px + nx * (depth + 45.0)
                    qy = py + ny * (depth + 45.0)
                    try:
                        d = call('editor_toolset.toolsets.scene.SceneTools.trace_world', {'start': {'x': qx, 'y': qy, 'z': 500.0}, 'end': {'x': qx, 'y': qy, 'z': -350.0}})
                        if isinstance(d, (int, float)):
                            zf = 500.0 - d
                        elif isinstance(d, dict):
                            zf = 500.0 - d['distance']
                        else:
                            continue
                    except Exception:
                        continue
                    if zf < -160.0 or zf > 120.0:
                        continue
                    size = B[model]['size']
                    pr = max(size[0], size[1]) / 2.0
                    zc = zf + P['zoff'] + (0 if B[model]['minv'][2] <= 0 else B[model]['minv'][2])
                    clash = False
                    for o in occ:
                        if abs(o[2] - 900) < 1 and False:
                            continue
                        dxo = o[0] - qx
                        dyo = o[1] - qy
                        rr = o[2] + pr + 10.0
                        if zf < 200 and dxo * dxo + dyo * dyo < rr * rr:
                            clash = True
                            break
                    if clash:
                        continue
                    yawf = math.degrees(math.atan2(ny, nx))
                    if model.startswith('SM_MetalShelf') or model.startswith('SM_WoodPallet'):
                        yawf = round(yawf / 90.0) * 90.0
                    else:
                        yawf = yawf + ((attempts * 13) % 17) - 8.0
                    try:
                        a = call('editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset', {'asset_path': PLAN['paths'][model], 'name': 'SM_R' + room + '_' + model + '_' + str(placed), 'xform': {'location': {'x': qx, 'y': qy, 'z': zc}, 'rotation': {'pitch': 0, 'yaw': yawf, 'roll': 0}}})
                        call('editor_toolset.toolsets.scene.SceneTools.set_actor_folder', {'actor': a, 'folder_path': 'Art/Room_' + room})
                        occ.append([qx, qy, pr, model])
                        placed += 1
                    except Exception as e:
                        summary.append('spawn ERR ' + model + ' ' + str(e)[:80])
            summary.append('R' + room + ' ' + model + ': ' + str(placed) + '/' + str(count))
    return {'summary': summary}
'''

json.dump({'script': SANDBOX}, open('Scripts/args_props.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('args written', len(SANDBOX))
