# -*- coding: utf-8 -*-
"""R12 -3: заменяет наложение угла и северной трубы одним измеренным тройником."""
import json
import math

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
KIT = '/Game/MY_Content/Art/Models/PipesKit/'
PIPE = KIT + 'modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02'
TEE = KIT + 'modular_industrial_pipes_01_modular_industrial_pipes_01_pipe06'
J = None
S = 1.5  # Ø60 по калибровке фитингов d/40


def call(prefix, tool, args):
    rv = execute_tool(prefix + tool, json.dumps(args)).get('returnValue')
    if isinstance(rv, str):
        try:
            rv = json.loads(rv)
        except Exception:
            pass
    return rv


def actors(prefix):
    return call(SCN, 'find_actors', {'name': prefix, 'tag': '', 'collision_channels': []}) or []


def label(ref):
    return call(ACT, 'get_label', {'actor': ref}) or ''


def maybe(name):
    for ref in actors(name):
        if label(ref) == name:
            return ref
    return None


def exact(name):
    ref = maybe(name)
    if ref is None:
        raise RuntimeError('не найден ' + name)
    return ref


def bb(ref):
    return call(ACT, 'get_actor_bounds', {'actor': ref})


def spawn(asset, name, loc, rot, scale):
    ref = call(SCN, 'add_to_scene_from_asset', {
        'asset_path': asset, 'name': name,
        'xform': {'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]},
                  'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]},
                  'scale': {'x': scale[0], 'y': scale[1], 'z': scale[2]}}})
    if not ref:
        raise RuntimeError('spawn ' + name)
    call(SCN, 'set_actor_folder', {'actor': ref, 'folder_path': 'Pipes_M3/Room_12'})
    return ref


def remove(ref):
    call(SCN, 'remove_from_scene', {'actor': ref})


def openings(b, d=60.0):
    size = {k: b['max'][k] - b['min'][k] for k in ('x', 'y', 'z')}
    ctr = {k: (b['max'][k] + b['min'][k]) / 2 for k in ('x', 'y', 'z')}
    out = []
    for ax in ('x', 'y', 'z'):
        others = [k for k in ('x', 'y', 'z') if k != ax]
        if size[ax] < (d / 2 + 1) * 1.2:
            continue
        if min(size[others[0]], size[others[1]]) > d * 1.6:
            continue
        for sign in (-1, 1):
            c = dict(ctr)
            c[ax] = b['min'][ax] if sign < 0 else b['max'][ax]
            out.append((c['x'], c['y'], c['z']))
    return out


def pick3(ops):
    reqs = {'W': (-1, 0), 'N': (0, -1), 'S': (0, 1)}
    best = None
    for iw, w in enumerate(ops):
        vw = (w[0] - J[0], w[1] - J[1])
        for inn, n in enumerate(ops):
            if inn == iw:
                continue
            vn = (n[0] - J[0], n[1] - J[1])
            for is_, s in enumerate(ops):
                if is_ in (iw, inn):
                    continue
                vs = (s[0] - J[0], s[1] - J[1])
                # Виртуальный центр: ось N-S и ось бокового патрубка W.
                # Не используем пивот как центр геометрии.
                main_x = (n[0] + s[0]) / 2
                main_z = (n[2] + s[2]) / 2
                corner_y = w[1]
                if abs(n[0] - s[0]) > 8 or abs(n[2] - s[2]) > 8:
                    continue
                if abs(w[2] - main_z) > 8:
                    continue
                if n[1] >= corner_y or s[1] <= corner_y or w[0] >= main_x:
                    continue
                err = (abs(n[0] - s[0]) + abs(n[2] - s[2]) + abs(w[2] - main_z) +
                       abs((n[1] + s[1]) / 2 - corner_y))
                if best is None or err < best[0]:
                    best = (err, {'W': w, 'N': n, 'S': s})
    return best


def pipe_h(name, pa, pb, d=60.0):
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    length = math.hypot(dx, dy)
    if length < 20:
        raise RuntimeError('%s: короткий участок %.1f' % (name, length))
    if abs(dx) >= abs(dy):
        piv = (max(pa[0], pb[0]), pa[1], pa[2]); rot = (0, 0, 0)
    else:
        piv = (pa[0], max(pa[1], pb[1]), pa[2]); rot = (0, 90, 0)
    return spawn(PIPE, name, piv, rot, (length / 1407.3, d / 49.6, d / 49.6))


def run():
    global J, S
    old5 = maybe('АМ_Путь_M3_R12_Collector_Труба_5')
    old6 = exact('АМ_Путь_M3_R12_Collector_Труба_6')
    oldn = maybe('АМ_Путь_M3_R12_North_Труба_2')
    fit4 = exact('АМ_Путь_M3_R12_Collector_Фитинг_4')
    fitn1 = exact('АМ_Путь_M3_R12_North_Фитинг_1')
    b5 = bb(old5) if old5 else None
    b6 = bb(old6)
    bn = bb(oldn) if oldn else None
    # Виртуальный угол из плана: px(1200,620), пол R12=620, магистраль +330.
    J = (6573.5, 3661.75, 950.0)
    best = None
    for yaw in (0, 90, -90, 180):
        for roll in (0, 90, -90, 180):
            rot = (0, yaw, roll)
            ref = spawn(TEE, 'ДИАГ_M3_R12_Тройник', J, rot, (S, S, S))
            picked = pick3(openings(bb(ref)))
            if picked and (best is None or picked[0] < best[0]):
                if best:
                    remove(best[1])
                best = (picked[0], ref, rot, picked[1])
            else:
                remove(ref)
            if best and best[0] < 3.0:
                break
        if best and best[0] < 3.0:
            break
    if not best:
        raise RuntimeError('тройник: ориентация не найдена')
    err, temp, rot, op = best
    # Ось N-S задаёт x/z, боковой патрубок W — y виртуального узла.
    shift = (J[0] - (op['N'][0] + op['S'][0]) / 2,
             J[1] - op['W'][1],
             J[2] - (op['N'][2] + op['S'][2]) / 2)
    loc = (J[0] + shift[0], J[1] + shift[1], J[2] + shift[2])
    remove(temp)
    tee = spawn(TEE, 'АМ_Путь_M3_R12_Junction_Фитинг_T', loc, rot, (S, S, S))
    picked = pick3(openings(bb(tee)))
    if not picked:
        raise RuntimeError('тройник потерял патрубки после сдвига')
    op = picked[1]
    # Дальние концы сохраняем. Если короткая pipe5 не была создана генератором,
    # берём восточный патрубок предыдущего угла напрямую по его геометрии.
    if b5:
        start5 = b5['min']['x']
    else:
        start5 = max(openings(bb(fit4)), key=lambda p: p[0])[0] - 1
    pa5 = (start5, J[1], J[2])
    pb5 = (op['W'][0] + 1, J[1], J[2])
    pa6 = (J[0], op['S'][1] - 1, J[2])
    pb6 = (J[0], b6['max']['y'], J[2])
    startn = bn['min']['y'] if bn else max(openings(bb(fitn1)), key=lambda p: p[1])[1] - 1
    pan = (J[0], startn, J[2])
    pbn = (J[0], op['N'][1] + 1, J[2])
    for name, pa, pb in (
            ('pipe5', pa5, pb5), ('pipe6', pa6, pb6), ('north2', pan, pbn)):
        if math.hypot(pb[0] - pa[0], pb[1] - pa[1]) < 20:
            raise RuntimeError('%s: недопустимо короткий участок' % name)
    remove(exact('АМ_Путь_M3_R12_Collector_Фитинг_5'))
    if old5:
        remove(old5)
    remove(old6)
    if oldn:
        remove(oldn)
    pipe_h('АМ_Путь_M3_R12_Collector_Труба_5', pa5, pb5)
    pipe_h('АМ_Путь_M3_R12_Collector_Труба_6', pa6, pb6)
    pipe_h('АМ_Путь_M3_R12_North_Труба_2', pan, pbn)
    return {'ok': True, 'joint': J, 'rotation': rot, 'error_cm': err,
            'openings': op, 'old_pipe5_present': bool(b5), 'created': 4}
