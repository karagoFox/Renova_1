# -*- coding: utf-8 -*-
"""Крупные трассы −3 с родными UndergroundTunnel-фитингами.

Для каждого маршрута: родной joint_90elbow -> фактические открытые грани ->
прямая труба того же семейства точно между этими гранями. Маршруты PipesKit
(семейство PK02) не изменяются. Без аргументов обрабатываются все M3_T_*,
аргументы — точные имена маршрутов для пробы.
"""
import json
import os
import subprocess
import sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
UT = '/Game/UndergroundTunnel/Meshes/Props/'
FAMILIES = {
    '04a': {'straight': UT + 'SM_Pipe04a_500cm', 'elbow': UT + 'SM_Pipe04a_joint_90elbow',
            'axis': 'x', 'length': 500.0, 'diameter': 150.0},
    '04b': {'straight': UT + 'SM_Pipe04b_200cm', 'elbow': UT + 'SM_Pipe04a_joint_90elbow',
            'axis': 'x', 'length': 200.0, 'diameter': 150.0},
    '01a': {'straight': UT + 'SM_Pipe01a_4m', 'elbow': UT + 'SM_Pipe01a_joint_90elbow',
            'axis': 'y', 'length': 400.0, 'diameter': 40.0},
    '01b': {'straight': UT + 'SM_Pipe01b_4m', 'elbow': UT + 'SM_Pipe02a_joint_90elbow',
            'axis': 'y', 'length': 400.0, 'diameter': 30.0},
    '01c': {'straight': UT + 'SM_Pipe01c_4m', 'elbow': UT + 'SM_Pipe01a_joint_90elbow',
            'axis': 'y', 'length': 400.0, 'diameter': 40.0},
    '02a': {'straight': UT + 'SM_Pipe02a_4m', 'elbow': UT + 'SM_Pipe02a_joint_90elbow',
            'axis': 'y', 'length': 400.0, 'diameter': 30.0},
    '02b': {'straight': UT + 'SM_Pipe02b_4m', 'elbow': UT + 'SM_Pipe02a_joint_90elbow',
            'axis': 'y', 'length': 400.0, 'diameter': 20.0},
    '03a': {'straight': UT + 'SM_Pipe03a_4m', 'elbow': UT + 'SM_Pipe03a_joint_90elbow_A',
            'axis': 'y', 'length': 400.0, 'diameter': 11.0},
}
# Чередование внутри самой комнаты: соседние ярусы получают разные готовые семейства.
LOW_SEQUENCE = {
    'R03': ['04a', '04b', '01a', '01c'],
    'R04': ['04b', '04a', '01c', '01a'],
    'R05': ['PK02', '04a', '04b', '01a'],
    'R06': ['01a', '04a', '04b', '01c'],
    'R08': ['04a', '01c', '04b', 'PK02'],
    'R09': ['04b', '01b', '04a', '01c'],
    'R11': ['01c', '04a', '01b', 'PK02'],
    'R12': ['04a', '04b', '01a', 'PK02'],
    'R13W': ['01b', '01a', '01c', '02a'],
    'R13E': ['02a', '01c', '01a', '01b'],
    'R14': ['04b', '01a', '04a', 'PK02'],
    'R16': ['PK02', '04b', '04a', '01b'],
}
HIGH_FAMILY = {'R03': '01c', 'R09': '01b', 'R12': '01c'}


def family_for(route_name):
    if not route_name.startswith('M3_T_'):
        return 'PK02'
    body = route_name[5:]
    for key in sorted(LOW_SEQUENCE, key=len, reverse=True):
        if body.startswith(key + '_L'):
            tier = int(body.rsplit('_L', 1)[1])
            return LOW_SEQUENCE[key][tier - 1]
        if body == key + '_H':
            return HIGH_FAMILY[key]
    return 'PK02'


def main():
    only = set(sys.argv[1:])
    plan = json.load(open(os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_trunk_plan.json'), encoding='utf-8'))
    routes = []
    for route in plan:
        if only and route['name'] not in only:
            continue
        family = family_for(route['name'])
        if family == 'PK02':
            continue
        routes.append({'name': route['name'], 'short': route['short'], 'room': route['room'],
                       'diameter': route['diameter'], 'points': route['points'],
                       'family': family, 'family_data': FAMILIES[family]})
    out_plan = os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_native_plan.json')
    json.dump(routes, open(out_plan, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    if not routes:
        print(json.dumps({'ok': True, 'routes': 0, 'message': 'только PK02 или маршрут не найден'},
                         ensure_ascii=False))
        return
    ue_script = r'''import json, math
ROUTES = json.loads(r''' + repr(json.dumps(routes, ensure_ascii=False)) + r''')
SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
def call(prefix, tool, args):
    result = execute_tool(prefix + tool, json.dumps(args))
    return result['returnValue'] if 'returnValue' in result else result
def label(ref):
    return call(ACT, 'get_label', {'actor': ref})
def remove(ref):
    call(SCN, 'remove_from_scene', {'actor': ref})
def spawn(asset, name, loc, rot, scale, folder):
    ref = call(SCN, 'add_to_scene_from_asset', {
        'asset_path': asset, 'name': name,
        'xform': {'location': loc, 'rotation': rot, 'scale': scale}})
    call(SCN, 'set_actor_folder', {'actor': ref, 'folder_path': folder})
    return ref
def bounds(ref):
    return call(ACT, 'get_actor_bounds', {'actor': ref})
def vec_sub(a, b):
    return (a['x'] - b['x'], a['y'] - b['y'])
def angle(a, b):
    la = math.hypot(a[0], a[1]); lb = math.hypot(b[0], b[1])
    if la < 0.5 or lb < 0.5:
        return 0.0
    dot = max(-1.0, min(1.0, (a[0] * b[0] + a[1] * b[1]) / (la * lb)))
    return math.degrees(math.acos(dot))
def openings_xy(bb, diameter):
    spans = {k: bb['max'][k] - bb['min'][k] for k in ('x', 'y', 'z')}
    center = {k: (bb['max'][k] + bb['min'][k]) / 2 for k in ('x', 'y', 'z')}
    result = []
    for axis in ('x', 'y'):
        if spans[axis] < diameter * 0.62:
            continue
        for sign in (-1, 1):
            point = dict(center)
            point[axis] = bb['min'][axis] if sign < 0 else bb['max'][axis]
            result.append({'axis': axis, 'sign': sign, 'center': point})
    return result
def clean_route(name):
    removed = 0
    prefix = 'АМ_Путь_' + name + '_'
    for ref in call(SCN, 'find_actors', {'name': prefix, 'tag': '', 'collision_channels': []}) or []:
        try:
            if label(ref).startswith(prefix):
                remove(ref); removed += 1
        except Exception:
            pass
    return removed
def spawn_elbow(route, index, point, incoming, outgoing):
    family = route['family_data']; diameter = route['diameter']
    radial = diameter / family['diameter']
    folder = 'Pipes_M3/' + route['room']
    name = 'АМ_Путь_%s_Фитинг_%d' % (route['short'], index)
    candidates = [(0, yaw, 0) for yaw in (0, 90, -90, 180)]
    candidates += [(0, yaw, roll) for roll in (90, -90, 180) for yaw in (0, 90, -90, 180)]
    best = None
    for rot in candidates:
        ref = spawn(family['elbow'], name,
                    {'x': point['x'], 'y': point['y'], 'z': point['z']},
                    {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]},
                    {'x': radial, 'y': radial, 'z': radial}, folder)
        bb = bounds(ref)
        ops = openings_xy(bb, diameter)
        used = set(); score = 0.0; chosen = []
        for req in (incoming, outgoing):
            candidate = None
            for j, opening in enumerate(ops):
                if j in used:
                    continue
                current = angle(vec_sub(opening['center'], point), req)
                if candidate is None or current < candidate[0]:
                    candidate = (current, j, opening)
            if candidate is None or candidate[0] > 42.0:
                chosen = None; break
            used.add(candidate[1]); score += candidate[0]; chosen.append(candidate[2])
        if chosen and (best is None or score < best[0]):
            if best is not None:
                remove(best[1])
            best = (score, ref, rot, chosen)
        else:
            remove(ref)
    if best is None:
        raise RuntimeError('%s: не подобран поворот родного угла' % name)
    return {'ref': best[1], 'rotation': best[2], 'incoming': best[3][0], 'outgoing': best[3][1]}
def spawn_straight(route, index, start, end):
    family = route['family_data']; diameter = route['diameter']
    delta = {'x': end['x'] - start['x'], 'y': end['y'] - start['y'], 'z': end['z'] - start['z']}
    spans = {key: abs(value) for key, value in delta.items()}
    axis = max(spans, key=spans.get)
    length = spans[axis]
    radial = diameter / family['diameter']
    scale = {'x': radial, 'y': radial, 'z': radial}
    scale[family['axis']] = length / family['length']
    location = {'x': min(start['x'], end['x']), 'y': min(start['y'], end['y']),
                'z': min(start['z'], end['z'])}
    # У горизонтальных труб оба поперечных центра совпадают; у вертикали — XY.
    if axis != 'z':
        other = 'y' if axis == 'x' else 'x'
        location[other] = (start[other] + end[other]) / 2
        location['z'] = (start['z'] + end['z']) / 2
    else:
        location['x'] = (start['x'] + end['x']) / 2
        location['y'] = (start['y'] + end['y']) / 2
    rotation = {'pitch': 0.0, 'yaw': 0.0, 'roll': 0.0}
    if axis == 'z':
        if family['axis'] == 'x': rotation['pitch'] = 90.0
        else: rotation['roll'] = 90.0
    elif family['axis'] == 'x':
        rotation['yaw'] = 90.0 if axis == 'y' else 0.0
    else:
        rotation['yaw'] = 0.0 if axis == 'y' else -90.0
    return spawn(family['straight'], 'АМ_Путь_%s_Труба_%d' % (route['short'], index),
                 location, rotation, scale, 'Pipes_M3/' + route['room'])
def build_route(route):
    removed = clean_route(route['short'])
    points = route['points']
    fittings = {}
    for index in range(1, len(points) - 1):
        previous, point, following = points[index - 1], points[index], points[index + 1]
        incoming = (previous['x'] - point['x'], previous['y'] - point['y'])
        outgoing = (following['x'] - point['x'], following['y'] - point['y'])
        fittings[index] = spawn_elbow(route, index, point, incoming, outgoing)
    spawned = 0
    for leg in range(len(points) - 1):
        start = points[leg] if leg == 0 else fittings[leg]['outgoing']['center']
        end = points[leg + 1] if leg == len(points) - 2 else fittings[leg + 1]['incoming']['center']
        spawn_straight(route, leg + 1, start, end)
        spawned += 1
    return {'removed': removed, 'pipes': spawned, 'fittings': len(fittings)}
def run():
    results = []
    for route in ROUTES:
        item = {'route': route['name'], 'family': route['family']}
        try:
            item.update(build_route(route)); item['ok'] = True
        except Exception as exc:
            item['ok'] = False; item['error'] = str(exc)
        results.append(item)
        print(('OK ' if item['ok'] else 'ERR ') + route['name'] + ' ' + route['family'], flush=True)
    return {'ok': all(item['ok'] for item in results), 'routes': results,
            'rebuilt': sum(1 for item in results if item['ok'])}
'''
    process = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                             input=json.dumps({'script': ue_script}), capture_output=True,
                             text=True, encoding='utf-8', errors='replace')
    if process.returncode:
        raise RuntimeError(process.stdout[-1500:] + process.stderr[-500:])
    outer = json.loads(process.stdout)
    value = outer.get('returnValue')
    if isinstance(value, str):
        value = json.loads(value)
    print(json.dumps(value, ensure_ascii=False, indent=2))
    json.dump(value, open(os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_native_results.json'), 'w',
                          encoding='utf-8'), ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
