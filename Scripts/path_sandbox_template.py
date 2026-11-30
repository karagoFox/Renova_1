# -*- coding: utf-8 -*-
"""Sandbox-скрипт для ProgrammaticToolset.execute_tool_script (Renova, -4).

Шаблон: локальный pipe_path_tool.py подставляет __JOB__ (json) и отправляет
через ue-mcp.py call ProgrammaticToolset execute_tool_script.

Режимы (job['mode']):
  make — актор Трасса_<name> (/Script/Engine.Actor) + SplineComponent;
         job['points'] (мировые xyz) -> начальные точки сплайна (LINEAR).
  gen  — прочитать splineCurves, ортогонализовать, проложить трубы
         pipe02 + фитинги pipe04 (углы) / pipe03 (Curve-точки <100°)
         по правилам владельца; чистит только метки АМ_Путь_<name>_.
  clean— удалить только сгенерированное (префикс АМ_Путь_<name>_).
  list — перечислить Трасса_* акторы.
"""
import json
import math

SCENE = 'editor_toolset.toolsets.scene.SceneTools'
ACT = 'editor_toolset.toolsets.actor.ActorTools'
APP = 'EditorToolset.EditorAppToolset'

KIT = '/Game/MY_Content/Art/Models/PipesKit/'
MESH = {
    'pipe':  KIT + 'modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02',
    'elbow': KIT + 'modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04',
    'arc':   KIT + 'modular_industrial_pipes_01_modular_industrial_pipes_01_pipe03',
}
PIPE_L0, PIPE_D0 = 1407.3, 49.6
MIN_LEN = 20.0
FOLDER = 'ArtPipes/CeilingNet'

CAND_ROTS = [[0, y, r] for y in (0, 90, -90, 180) for r in (0, 90, -90, 180)]
CAND_ROTS_V = [[p, y, r] for p in (90, -90) for y in (0, 90, -90, 180)
               for r in (0, 90, -90, 180)]

JOB = json.loads(r'''__JOB__''')


def t(toolset_prefix, tool, args):
    res = execute_tool(toolset_prefix + '.' + tool, json.dumps(args))
    rv = res.get('returnValue')
    if isinstance(rv, str):
        try:
            rv = json.loads(rv)
        except Exception:
            pass
    return rv


def find_actors(sub):
    return t(SCENE, 'find_actors', {'name': sub, 'tag': '', 'collision_channels': []}) or []


def label_of(ref):
    return t(ACT, 'get_label', {'actor': ref})


def xf_of(ref):
    return t(ACT, 'get_actor_transform', {'actor': ref})


def remove(ref):
    t(SCENE, 'remove_from_scene', {'actor': ref})


def set_folder(ref, folder):
    t(SCENE, 'set_actor_folder', {'actor': ref, 'folder_path': folder})


def bb_of(ref):
    b = t(ACT, 'get_actor_bounds', {'actor': ref})
    if isinstance(b, dict) and 'min' in b:
        return {k: (b['min'][k], b['max'][k]) for k in ('x', 'y', 'z')}
    raise RuntimeError('bounds неожиданны: ' + json.dumps(b)[:200])


def spawn_asset(asset, label, loc, rot, scale, folder=FOLDER):
    ref = t(SCENE, 'add_to_scene_from_asset', {
        'asset_path': asset, 'name': label,
        'xform': {'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]},
                  'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]},
                  'scale': {'x': scale[0], 'y': scale[1], 'z': scale[2]}}})
    if not ref:
        raise RuntimeError('spawn вернул пусто: ' + label)
    set_folder(ref, folder)
    return ref


# ------------------------------------------------------------------ геометрия

def openings_of(bb, d_cm):
    """Центры открытых торцевых граней bbox + фильтр формы: грань —
    отверстие только если её малый тангенциальный размер ≈ Ø (у pipe04
    патрубок Ø×высота изгиба; боковые грани колена оба размера >> Ø и
    отбрасываются — иначе бок принимался за патрубок)."""
    size = {k: bb[k][1] - bb[k][0] for k in bb}
    ctr = {k: (bb[k][0] + bb[k][1]) / 2 for k in bb}
    d = d_cm / 2.0 + 1.0
    out = []
    for ax in ('x', 'y', 'z'):
        others = [k for k in ('x', 'y', 'z') if k != ax]
        tang_min = min(size[others[0]], size[others[1]])
        for sgn in (-1, 1):
            if size[ax] < d * 1.2:
                continue
            if tang_min > d_cm * 1.6:
                continue
            c = dict(ctr)
            c[ax] = bb[ax][0] if sgn < 0 else bb[ax][1]
            out.append({'ax': ax, 'sgn': sgn, 'c': (c['x'], c['y'], c['z'])})
    return out


def ang2(a, b):
    la = math.hypot(a[0], a[1])
    lb = math.hypot(b[0], b[1])
    if la < 1e-6 or lb < 1e-6:
        return 180.0
    d = (a[0] * b[0] + a[1] * b[1]) / (la * lb)
    return math.degrees(math.acos(max(-1.0, min(1.0, d))))


def score_fitting(kind, reqs, ops, pt, z, s):
    """elbow: reqs=[dir1,dir2] (xy); elbow_v: reqs=(dir_h,'up'/'down')."""
    horiz_reqs = [tuple(reqs[0]), tuple(reqs[1])] if kind == 'elbow' else [tuple(reqs[0])]
    vert_req = None if kind == 'elbow' else reqs[1]
    if len(ops) < len(horiz_reqs) + (1 if vert_req else 0):
        return False, 999, None
    score = 0.0
    used = set()
    picked = {}
    for i, req in enumerate(horiz_reqs):
        best_a, best_j = 999, -1
        for j, o in enumerate(ops):
            if j in used or o['ax'] == 'z':
                continue
            v = (o['c'][0] - pt[0], o['c'][1] - pt[1])
            a = ang2(v, req)
            if a < best_a:
                best_a, best_j = a, j
        if best_a > 40.0 or best_j < 0:
            return False, 999, None
        used.add(best_j)
        picked['h%d' % i] = ops[best_j]
        score += best_a
    if vert_req:
        best_a, best_j = 999, -1
        for j, o in enumerate(ops):
            if j in used or o['ax'] != 'z':
                continue
            dz = o['c'][2] - z
            ok_dir = dz < -20 * s if vert_req == 'down' else dz > 20 * s
            if ok_dir:
                hd = math.hypot(o['c'][0] - pt[0], o['c'][1] - pt[1])
                if hd < 30 * s:
                    a = abs(abs(dz) - 40 * s)
                    if a < best_a:
                        best_a, best_j = a, j
        if best_j < 0:
            return False, 999, None
        used.add(best_j)
        picked['v'] = ops[best_j]
        score += best_a
    return True, score, picked


def place_fitting(label, kind, reqs, J, s, mesh='elbow', cands=None, check2=False):
    """Подбор rot эмпирически; h0 садится на линию входа, h1 проверяется
    (check2). Возврат {ref, openings{h0,h1,v}} или None."""
    if cands is None:
        cands = CAND_ROTS_V if kind == 'elbow_v' else CAND_ROTS
    d_eff = 40.0 * s
    best = None
    for rot in cands:
        ref = spawn_asset(MESH[mesh], label, (J[0], J[1], J[2]), rot, (s, s, s))
        try:
            bb = bb_of(ref)
        except Exception:
            remove(ref)
            continue
        ops = openings_of(bb, d_eff)
        ok, score, picked = score_fitting(kind, reqs, ops, (J[0], J[1]), J[2], s)
        if ok and (best is None or score < best[0]):
            if best is not None:
                remove(best[2])
            best = (score, rot, ref, picked)
            # Нулевая угловая ошибка — точное совпадение патрубков.
            # Не спавним остальные повороты: это замедляло каждый узел в разы.
            if score < 0.5:
                break
        else:
            remove(ref)
    if best is None:
        return None
    score, rot, ref, picked = best
    # anchor через ВИРТУАЛЬНЫЙ УГОЛ: пересечение осей патрубков
    # (ось патрубка = прямая через центр грани вдоль направления трубы).
    # Сдвигаем фитинг так, чтобы этот угол встал ровно в точку J —
    # тогда ОБЕ оси патрубков совпадут с осями участков.
    if kind == 'elbow':
        o0c = picked['h0']['c']
        o1c = picked['h1']['c']
        din = reqs[0]
        dout = reqs[1]
        # неподвижная координата каждой оси (перпендикуляр направлению)
        if abs(din[0]) > 0.5:   # вдоль x -> ось: y = const
            c_in = ('y', o0c[1])
        else:                    # вдоль y -> ось: x = const
            c_in = ('x', o0c[0])
        if abs(dout[0]) > 0.5:
            c_out = ('y', o1c[1])
        else:
            c_out = ('x', o1c[0])
        corner = [0.0, 0.0]
        corner[0 if c_in[0] == 'x' else 0] = 0.0  # placeholder
        # оси перпендикулярны: одна даёт x, другая y
        ax_in = 0 if c_in[0] == 'x' else 1
        ax_out = 0 if c_out[0] == 'x' else 1
        corner[ax_in] = c_in[1]
        corner[ax_out] = c_out[1]
        corner_z = o0c[2]
    else:  # elbow_v: горизонтальная ось + вертикальная ось стойки
        ohc = picked['h0']['c']
        ovc = picked['v']['c']
        dh = reqs[0]
        if abs(dh[0]) > 0.5:    # горизонталь вдоль x: ось y=ohc.y, стойка x=ovc.x
            corner = [ovc[0], ohc[1]]
        else:
            corner = [ohc[0], ovc[1]]
        corner_z = ohc[2]
    xf = xf_of(ref)
    L = xf['location']
    shift = (J[0] - corner[0], J[1] - corner[1], J[2] - corner_z)
    remove(ref)
    ref = spawn_asset(MESH[mesh], label,
                      (L['x'] + shift[0], L['y'] + shift[1], L['z'] + shift[2]),
                      rot, (s, s, s))
    bb = bb_of(ref)
    ops = openings_of(bb, d_eff)
    ok, score2, picked = score_fitting(kind, reqs, ops,
                                       (L['x'] + shift[0], L['y'] + shift[1]),
                                       L['z'] + shift[2], s)
    openings = {key: o['c'] for key, o in picked.items()}
    # контроль: виртуальный угол после сдвига должен снова бить в J
    if kind == 'elbow':
        o0c = picked['h0']['c']
        o1c = picked['h1']['c']
        din = reqs[0]
        dout = reqs[1]
        cin = o0c[1] if abs(din[0]) > 0.5 else o0c[0]
        cout = o1c[1] if abs(dout[0]) > 0.5 else o1c[0]
        dev = math.hypot(cin - (J[1] if abs(din[0]) > 0.5 else J[0]),
                         cout - (J[1] if abs(dout[0]) > 0.5 else J[0]))
        if dev > 5.0:
            remove(ref)
            return None
    else:
        ohc = picked['h0']['c']
        ovc = picked['v']['c']
        dh = reqs[0]
        if abs(dh[0]) > 0.5:
            dev = math.hypot(ovc[0] - J[0], ohc[1] - J[1])
        else:
            dev = math.hypot(ohc[0] - J[0], ovc[1] - J[1])
        if dev > 5.0:
            remove(ref)
            return None
    # проверка второго отверстия (для elbow — линия выхода)
    if check2 and 'h1' in picked:
        o1 = picked['h1']['c']
        k2 = math.hypot(o1[0] - (L['x'] + shift[0]), o1[1] - (L['y'] + shift[1]))
        tgt2 = (J[0] + reqs[1][0] * k2, J[1] + reqs[1][1] * k2, J[2])
        dev = math.hypot(o1[0] - tgt2[0], o1[1] - tgt2[1], o1[2] - tgt2[2])
        if dev > 5.0:
            remove(ref)
            return None
    return {'ref': ref, 'openings': openings, 'rot': rot}


def spawn_pipe_h(label, Pa, Pb, d):
    dx, dy = Pb[0] - Pa[0], Pb[1] - Pa[1]
    L = math.hypot(dx, dy)
    if L < MIN_LEN:
        raise RuntimeError('кусок %.0f см < %.0f' % (L, MIN_LEN))
    s_len = round(L / PIPE_L0, 3)
    s_d = round(d / PIPE_D0, 3)
    if abs(dx) >= abs(dy):
        piv = (max(Pa[0], Pb[0]), Pa[1], Pa[2])
        rot = (0, 0, 0)
    else:
        piv = (Pa[0], max(Pa[1], Pb[1]), Pa[2])
        rot = (0, 90, 0)
    return spawn_asset(MESH['pipe'], label, piv, rot, (s_len, s_d, s_d))


def spawn_pipe_v(label, z_top, z_bot, xy, d):
    Lc = z_top - z_bot
    if Lc < MIN_LEN:
        raise RuntimeError('стойка %.0f см < %.0f' % (Lc, MIN_LEN))
    s_len = round(Lc / PIPE_L0, 3)
    s_d = round(d / PIPE_D0, 3)
    return spawn_asset(MESH['pipe'], label, (xy[0], xy[1], z_top), (90, 0, 0),
                       (s_len, s_d, s_d))


def orthogonalize(pts):
    legs = []
    cur = list(pts[0])
    for target in pts[1:]:
        for ax_i, ax in enumerate('xyz'):
            d = target[ax_i] - cur[ax_i]
            if abs(d) < 25.0:
                cur[ax_i] = target[ax_i]
                continue
            start = tuple(cur)
            cur[ax_i] = target[ax_i]
            u = [0.0, 0.0, 0.0]
            u[ax_i] = 1.0 if d > 0 else -1.0
            legs.append((ax, tuple(u), start, tuple(cur)))
    return legs


# ------------------------------------------------------------------ режимы

def find_path_actor(name):
    for ref in find_actors('Трасса_'):
        try:
            if label_of(ref) == 'Трасса_' + name:
                return ref
        except Exception:
            continue
    return None


def do_make():
    name = JOB['name']
    if find_path_actor(name):
        raise RuntimeError('Трасса_%s уже существует' % name)
    pts = JOB.get('points') or [[1000.0, 2602.0, 470.0], [1400.0, 2602.0, 470.0]]
    loc = pts[0]
    ref = t(SCENE, 'add_to_scene_from_class', {
        'actor_type': {'refPath': '/Script/Engine.Actor'},
        'name': 'Трасса_' + name,
        'xform': {'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]}}})
    if not ref:
        raise RuntimeError('актор не создан')
    t(ACT, 'set_label', {'actor': ref, 'label': 'Трасса_' + name})
    set_folder(ref, 'ArtPipes/Paths')
    comp = t(ACT, 'add_component', {
        'owner': ref, 'component_type': {'refPath': '/Script/Engine.SplineComponent'},
        'name': 'Path'})
    if not comp:
        raise RuntimeError('SplineComponent не добавлен')
    # начальные точки: массив splineCurves нельзя менять по размеру
    # произвольно — только менять существующие или добавлять по одной
    # в конец (со старыми элементами без изменений).
    if len(pts) >= 2:
        loc_v = loc
        def world(p):
            return {'x': p[0] - loc_v[0], 'y': p[1] - loc_v[1], 'z': p[2] - loc_v[2]}

        def get_curves():
            got = t(OBJ_T(), 'get_properties', {'instance': comp,
                                                'properties': ['splineCurves']})
            return got['splineCurves']

        def mk_pt(i, out, rot=False, scale=False):
            if rot:
                ov = {'x': 0.0, 'y': 0.0, 'z': 0.0, 'w': 1.0}
                tg = {'x': 0.0, 'y': 0.0, 'z': 0.0, 'w': 1.0}
            elif scale:
                ov = {'x': 1.0, 'y': 1.0, 'z': 1.0}
                tg = {'x': 0.0, 'y': 0.0, 'z': 0.0}
            else:
                ov = out
                tg = {'x': 100.0, 'y': 0.0, 'z': 0.0}
            return {'inVal': float(i), 'outVal': ov, 'arriveTangent': tg,
                    'leaveTangent': dict(tg), 'interpMode': 'CIM_Linear'}

        # шаг 1: переопределяем две существующие точки
        curves = get_curves()
        curves['position']['points'][0]['outVal'] = world(pts[0])
        curves['position']['points'][1]['outVal'] = world(pts[1])
        for p in curves['position']['points']:
            p['interpMode'] = 'CIM_Linear'
        t(OBJ_T(), 'set_properties', {'instance': comp, 'values': json.dumps(
            {'splineCurves': {'position': curves['position']}})})
        # шаг 2: добавляем остальные по одной
        for i in range(2, len(pts)):
            curves = get_curves()
            n = len(curves['position']['points'])
            curves['position']['points'].append(mk_pt(n, world(pts[i])))
            curves['rotation']['points'].append(mk_pt(n, None, rot=True))
            curves['scale']['points'].append(mk_pt(n, None, scale=True))
            t(OBJ_T(), 'set_properties', {'instance': comp, 'values': json.dumps(
                {'splineCurves': {'position': curves['position'],
                                  'rotation': curves['rotation'],
                                  'scale': curves['scale']}})})
    try:
        t(APP, 'SelectActors', {'actors': [ref]})
    except Exception:
        pass
    return {'ok': True, 'actor': ref, 'points': len(pts)}


def OBJ_T():
    return 'editor_toolset.toolsets.object.ObjectTools'


def spline_data(actor_ref):
    comps = t(ACT, 'get_components', {'actor': actor_ref,
                                      'component_type': {'refPath': '/Script/Engine.SplineComponent'}}) or []
    if not comps:
        raise RuntimeError('SplineComponent не найден')
    comp = comps[0]
    xf = xf_of(actor_ref)
    L = xf['location']
    rot = xf['rotation'] if 'rotation' in xf else {}
    def rotv(k):
        return rot[k] if k in rot else 0.0
    if abs(rotv('pitch')) > 0.01 or abs(rotv('yaw')) > 0.01 or abs(rotv('roll')) > 0.01:
        raise RuntimeError('актор трассы повёрнут: повороты не поддерживаются, выставь 0')
    props = t(OBJ_T(), 'get_properties', {'instance': comp, 'properties': ['splineCurves']})
    curves = props['splineCurves']
    pts = []
    modes = []
    for p in curves['position']['points']:
        o = p['outVal']
        pts.append((L['x'] + o['x'], L['y'] + o['y'], L['z'] + o['z']))
        modes.append(p.get('interpMode', 'CIM_Linear'))
    return pts, modes


def do_setpts():
    """Переустановить точки существующей трассы (мировые координаты)."""
    name = JOB['name']
    pts = JOB['points']
    actor_ref = find_path_actor(name)
    if not actor_ref:
        raise RuntimeError('Трасса_%s не найдена' % name)
    xf = xf_of(actor_ref)
    L = xf['location']
    comps = t(ACT, 'get_components', {'actor': actor_ref,
                                      'component_type': {'refPath': '/Script/Engine.SplineComponent'}}) or []
    if not comps:
        raise RuntimeError('SplineComponent не найден')
    comp = comps[0]
    curves = t(OBJ_T(), 'get_properties', {'instance': comp,
                                           'properties': ['splineCurves']})['splineCurves']
    n = len(curves['position']['points'])
    if len(pts) > n:
        raise RuntimeError('точек %d больше существующих %d — добавьте во вьюпорте' % (len(pts), n))
    for i, p in enumerate(pts):
        curves['position']['points'][i]['outVal'] = {'x': p[0] - L['x'],
                                                     'y': p[1] - L['y'],
                                                     'z': p[2] - L['z']}
        curves['position']['points'][i]['interpMode'] = 'CIM_Linear'
    t(OBJ_T(), 'set_properties', {'instance': comp, 'values': json.dumps(
        {'splineCurves': {'position': curves['position']}})})
    return {'ok': True, 'set': len(pts)}


def do_gen():
    name = JOB['name']
    short = JOB['short'] if 'short' in JOB else name
    d = float(JOB['d']) if 'd' in JOB else 40.0
    prefix = 'АМ_Путь_%s_' % short
    log = []
    actor_ref = find_path_actor(name)
    if not actor_ref:
        raise RuntimeError('Трасса_%s не найдена' % name)
    pts, modes = spline_data(actor_ref)
    log.append('точек сплайна: %d' % len(pts))
    removed = 0
    for ref in find_actors(prefix):
        try:
            if label_of(ref).startswith(prefix):
                remove(ref)
                removed += 1
        except Exception:
            continue
    log.append('clean: удалено %d' % removed)
    legs = orthogonalize(pts)
    for i, (ax, u, s, e) in enumerate(legs):
        log.append('участок %d: %s (%.0f,%.0f,%.0f)->(%.0f,%.0f,%.0f) L=%.0f'
                   % (i, ax, s[0], s[1], s[2], e[0], e[1], e[2],
                      math.dist(s, e)))
    s_fit = round(d / 40.0, 3)
    joints = {}
    errors = []
    for i in range(1, len(legs)):
        ax_in, u_in, _, J = legs[i - 1]
        ax_out, u_out, _, _ = legs[i]
        J = legs[i][2]
        is_in_h = ax_in in ('x', 'y')
        is_out_h = ax_out in ('x', 'y')
        lbl = '%sФитинг_%d' % (prefix, i)
        fit = None
        try:
            if is_in_h and is_out_h:
                curve = modes[i] not in ('CIM_Linear', 'CIM_Constant')
                cos_a = -(u_in[0] * u_out[0] + u_in[1] * u_out[1])
                deg = math.degrees(math.acos(max(-1.0, min(1.0, cos_a))))
                if curve and deg < 100.0 and deg > 15.0:
                    fit = place_fitting(lbl, 'elbow',
                                        [(-u_in[0], -u_in[1]), (u_out[0], u_out[1])],
                                        J, s_fit, mesh='arc', cands=CAND_ROTS, check2=True)
                    if fit:
                        log.append('узел %d: дуга pipe03 (%.0f°)' % (i, deg))
                if fit is None:
                    fit = place_fitting(lbl, 'elbow',
                                        [(-u_in[0], -u_in[1]), (u_out[0], u_out[1])],
                                        J, s_fit)
            elif is_in_h and not is_out_h:
                fit = place_fitting(lbl, 'elbow_v',
                                    ((-u_in[0], -u_in[1]), 'up' if u_out[2] > 0 else 'down'),
                                    J, s_fit)
            elif not is_in_h and is_out_h:
                fit = place_fitting(lbl, 'elbow_v',
                                    ((u_out[0], u_out[1]), 'up' if u_in[2] > 0 else 'down'),
                                    J, s_fit)
            else:
                raise RuntimeError('вертикаль->вертикаль невозможна')
        except Exception as e:
            errors.append('узел %d: %s' % (i, e))
        if fit is None:
            if 'узел %d' % i not in ' '.join(errors):
                errors.append('узел %d (%s->%s): rot не подобрался' % (i, ax_in, ax_out))
        else:
            op = fit['openings']
            # направленная схема: 'in' — патрубок к предыдущему участку,
            # 'out' — к следующему (для труб не важно, h0 это или h1)
            if is_in_h and is_out_h:
                joints[i] = {'in': op['h0'], 'out': op['h1']}
            elif is_in_h:
                joints[i] = {'in': op['h0'], 'out': op['v']}
            else:
                joints[i] = {'in': op['v'], 'out': op['h0']}
            log.append('OK %s rot=%s' % (lbl, fit['rot']))
    for i, (ax, u, S, E) in enumerate(legs):
        lbl = '%sТруба_%d' % (prefix, i + 1)
        try:
            if ax in ('x', 'y'):
                if i == 0:
                    Pa = S
                else:
                    o = joints[i]['out']
                    Pa = (o[0] - u[0] * 1.0, o[1] - u[1] * 1.0, o[2])
                if i == len(legs) - 1:
                    Pb = E
                else:
                    o = joints[i + 1]['in']
                    Pb = (o[0] + u[0] * 1.0, o[1] + u[1] * 1.0, o[2])
                spawn_pipe_h(lbl, Pa, Pb, d)
            else:
                u_up = u[2] > 0
                # начало стойки: свободно только если стойка первая,
                # иначе — заход в верт. отверстие фитинга у начала
                if i == 0:
                    xy = (S[0], S[1])
                    z0 = S[2]
                else:
                    # у спуска начало сверху ('out' верхнего h→v фитинга),
                    # у подъёма начало снизу ('in' нижнего v→h фитинга)
                    ov = joints[i]['in'] if u_up else joints[i]['out']
                    xy = (ov[0], ov[1])
                    # спуск: начало сверху, отверстие смотрит вниз (+1 сверху);
                    # подъём: начало снизу, отверстие смотрит вверх (−1 снизу)
                    z0 = ov[2] + (-1.0 if u_up else 1.0)
                # конец стойки: свободно только если стойка последняя,
                # иначе — заход в верт. отверстие у конца
                if i == len(legs) - 1:
                    z1 = E[2]
                else:
                    ov2 = joints[i + 1]['out'] if u_up else joints[i + 1]['in']
                    z1 = ov2[2] + (1.0 if u_up else -1.0)
                    if i == 0:
                        xy = (ov2[0], ov2[1])
                spawn_pipe_v(lbl, max(z0, z1), min(z0, z1), xy, d)
            log.append('OK ' + lbl)
        except Exception as e:
            errors.append('%s: %s' % (lbl, e))
    log.append('ИТОГО: Ø%.0f, узлов %d, ошибок %d' % (d, len(joints), len(errors)))
    for e in errors:
        log.append('ОШИБКА: ' + e)
    return {'ok': not errors, 'log': log, 'errors': errors}


def do_clean():
    short = JOB['short'] if 'short' in JOB else JOB['name']
    prefix = 'АМ_Путь_%s_' % short
    n = 0
    for ref in find_actors(prefix):
        try:
            if label_of(ref).startswith(prefix):
                remove(ref)
                n += 1
        except Exception:
            continue
    return {'ok': True, 'removed': n}


def do_list():
    out = []
    for ref in find_actors('Трасса_'):
        try:
            out.append(label_of(ref))
        except Exception:
            continue
    return {'ok': True, 'traces': sorted(out)}


def run():
    mode = JOB['mode']
    if mode == 'make':
        return do_make()
    if mode == 'setpts':
        return do_setpts()
    if mode == 'gen':
        return do_gen()
    if mode == 'clean':
        return do_clean()
    if mode == 'list':
        return do_list()
    raise RuntimeError('неизвестный режим ' + mode)
