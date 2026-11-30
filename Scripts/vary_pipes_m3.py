# -*- coding: utf-8 -*-
"""Заменяет прямые PipesKit pipe02 на готовые разновидности UndergroundTunnel.

Модель выбирается для целого маршрута, а не случайно для каждого участка.
Фитинги, точки сплайнов, диаметры и длины сохраняются. Без аргументов обрабатываются
все ещё не заменённые прямые; аргументы — точные имена M3_... маршрутов для пробы.
"""
import json
import os
import re
import subprocess
import sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
UT = '/Game/UndergroundTunnel/Meshes/Props/'
FAMILIES = {
    '04a': {'path': UT + 'SM_Pipe04a_500cm', 'axis': 'x', 'length': 500.0, 'diameter': 150.0},
    '04b': {'path': UT + 'SM_Pipe04b_200cm', 'axis': 'x', 'length': 200.0, 'diameter': 150.0},
    '01a': {'path': UT + 'SM_Pipe01a_4m', 'axis': 'y', 'length': 400.0, 'diameter': 40.0},
    '01b': {'path': UT + 'SM_Pipe01b_4m', 'axis': 'y', 'length': 400.0, 'diameter': 30.0},
    '01c': {'path': UT + 'SM_Pipe01c_4m', 'axis': 'y', 'length': 400.0, 'diameter': 40.0},
    '02a': {'path': UT + 'SM_Pipe02a_4m', 'axis': 'y', 'length': 400.0, 'diameter': 30.0},
    '02b': {'path': UT + 'SM_Pipe02b_4m', 'axis': 'y', 'length': 400.0, 'diameter': 20.0},
    '03a': {'path': UT + 'SM_Pipe03a_4m', 'axis': 'y', 'length': 400.0, 'diameter': 11.0},
}
LARGE = {
    'Room_02': '01c', 'Room_03': '04a', 'Room_04': '04b', 'Room_05': 'PK02',
    'Room_06': '01a', 'Room_07': '01c', 'Room_08': '04a', 'Room_09': '04b',
    'Room_10': '04a', 'Room_11': '01c', 'Room_12': '04a', 'Room_13': '01b',
    'Room_14': '04b', 'Room_15': '01a', 'Room_16': 'PK02',
    'Corr_09': '02a', 'Corr_12': '01b', 'Corr_1015': '01c', 'Corr_16': '02a',
}
SMALL = {
    'Room_02': '02a', 'Room_03': '01a', 'Room_04': '02a', 'Room_05': '01c',
    'Room_06': '02b', 'Room_07': '02a', 'Room_08': '01c', 'Room_09': '02a',
    'Room_10': '01b', 'Room_11': '02b', 'Room_12': '01a', 'Room_13': '03a',
    'Room_14': '01c', 'Room_15': '02b', 'Room_16': '01b',
    'Corr_09': '02a', 'Corr_12': '02b', 'Corr_1015': '03a', 'Corr_16': '02a',
}


def route_of(label):
    match = re.match(r'АМ_Путь_(M3_.+?)_Труба_', label)
    return match.group(1) if match else ''


def choose(actor):
    diameter = actor['transform']['scale'].get('y', 1.0) * 49.6
    mapping = LARGE if diameter >= 75 else SMALL
    return mapping.get(actor['room'], '01a'), diameter


def make_job(actor, family_key, diameter):
    fam = FAMILIES[family_key]
    bounds = actor['bounds']
    mn, mx = bounds['min'], bounds['max']
    spans = {axis: mx[axis] - mn[axis] for axis in ('x', 'y', 'z')}
    axis = max(spans, key=spans.get)
    length = spans[axis]
    mid = {key: (mn[key] + mx[key]) / 2 for key in ('x', 'y', 'z')}
    loc = dict(mid)
    loc[axis] = mn[axis]
    radial = diameter / fam['diameter']
    scale = {'x': radial, 'y': radial, 'z': radial}
    scale[fam['axis']] = length / fam['length']
    rotation = {'pitch': 0.0, 'yaw': 0.0, 'roll': 0.0}
    if axis == 'z':
        if fam['axis'] == 'x':
            rotation['pitch'] = 90.0
        else:
            rotation['roll'] = 90.0
    elif fam['axis'] == 'x':
        rotation['yaw'] = 90.0 if axis == 'y' else 0.0
    else:
        rotation['yaw'] = 0.0 if axis == 'y' else -90.0
    return {
        'old': {'refPath': actor['ref']}, 'label': actor['label'],
        'room': actor['room'], 'family': family_key, 'asset': fam['path'],
        'axis': axis, 'length': round(length, 2), 'diameter': round(diameter, 1),
        'xform': {'location': loc, 'rotation': rotation, 'scale': scale},
    }


def main():
    only = set(sys.argv[1:])
    completed = set()
    previous_path = os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_variety_results.json')
    if not only and os.path.exists(previous_path):
        previous = json.load(open(previous_path, encoding='utf-8'))
        if previous.get('ok'):
            completed = set(previous.get('routes', []))
    dump = json.load(open(os.path.join(WS, 'Saved/pipes_m3_dump.json'), encoding='utf-8'))
    jobs = []
    skipped = []
    for actor in dump:
        if actor['kind'] != 'pipe' or not actor.get('bounds'):
            continue
        route = route_of(actor['label'])
        if (only and route not in only) or route in completed:
            continue
        family, diameter = choose(actor)
        if family == 'PK02' or 'modular_industrial_pipes_01_pipe02' not in (actor.get('mesh') or ''):
            skipped.append({'label': actor['label'], 'family': family})
            continue
        jobs.append(make_job(actor, family, diameter))
    result_path = os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_variety_plan.json')
    json.dump({'jobs': jobs, 'skipped': skipped}, open(result_path, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)
    if not jobs:
        print(json.dumps({'ok': True, 'replaced': 0, 'skipped': len(skipped)}, ensure_ascii=False))
        return
    ue_script = r'''import json
JOBS = json.loads(r''' + repr(json.dumps(jobs, ensure_ascii=False)) + r''')
SCN = 'editor_toolset.toolsets.scene.SceneTools.'
def call(tool, args):
    result = execute_tool(SCN + tool, json.dumps(args))
    return result['returnValue'] if 'returnValue' in result else result
def run():
    replaced = []
    errors = []
    for job in JOBS:
        try:
            call('remove_from_scene', {'actor': job['old']})
            ref = call('add_to_scene_from_asset', {
                'asset_path': job['asset'], 'name': job['label'], 'xform': job['xform']})
            call('set_actor_folder', {'actor': ref, 'folder_path': 'Pipes_M3/' + job['room']})
            replaced.append({'label': job['label'], 'family': job['family']})
        except Exception as exc:
            errors.append({'label': job['label'], 'error': str(exc)})
    return {'ok': not errors, 'replaced': len(replaced), 'errors': errors,
            'families': {key: sum(1 for item in replaced if item['family'] == key)
                         for key in sorted(set(item['family'] for item in replaced))}}
'''
    process = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                             input=json.dumps({'script': ue_script}), capture_output=True,
                             text=True, encoding='utf-8', errors='replace')
    if process.returncode:
        raise RuntimeError(process.stdout[-1000:] + process.stderr[-500:])
    outer = json.loads(process.stdout)
    value = outer.get('returnValue')
    if isinstance(value, str):
        value = json.loads(value)
    value['planned'] = len(jobs)
    value['skipped'] = len(skipped)
    value['routes'] = sorted(only)
    print(json.dumps(value, ensure_ascii=False, indent=2))
    json.dump(value, open(os.path.join(WS, 'Scripts/tmp_m3/pipes_m3_variety_results.json'), 'w',
                          encoding='utf-8'), ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
