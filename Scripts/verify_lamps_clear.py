# -*- coding: utf-8 -*-
# Проверка: ни один фонарь Л4_Бра_* не пересекает трубы/меши.
# Нативный overlap по коробке: от стены до +70 см, вдоль стены по реальным
# границам меша (+5 см запас), z по реальным границам (+5 см запас).
import json, math

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
CH = ['ObjectTypeQuery1', 'ObjectTypeQuery2', 'ObjectTypeQuery3',
      'ObjectTypeQuery4', 'ObjectTypeQuery5', 'ObjectTypeQuery6']


def call(prefix, tool, args):
    res = execute_tool(prefix + tool, json.dumps(args))
    rv = res['returnValue'] if 'returnValue' in res else res
    if isinstance(rv, str):
        try:
            rv = json.loads(rv)
        except Exception:
            pass
    return rv


def run():
    out = {'checked': 0, 'bad': [], 'errs': []}
    try:
        actors = call(SCN, 'get_actors_in_folder',
                      {'folder_path': 'Generated_Level4_Lights_And_Wires/Lamps'})
    except Exception as e:
        return {'errs': ['folder: %s' % e]}
    for a in actors or []:
        rp = a['refPath'] if isinstance(a, dict) else str(a)
        try:
            label = call(ACT, 'get_label', {'actor': {'refPath': rp}})
            tr = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
            bd = call(ACT, 'get_actor_bounds', {'actor': {'refPath': rp}})
            loc = tr['location'] if 'location' in tr else tr['translation']
            yaw = math.radians(tr['rotation']['yaw'])
            nx, ny = math.cos(yaw), math.sin(yaw)   # лицевая сторона -> в комнату
            tx, ty = -ny, nx
            # коробка: от стены (loc - 2см по нормали) до +70 см наружу;
            # по касательной и z - реальные bounds + 5 см запаса
            cx = (bd['min']['x'] + bd['max']['x']) / 2.0
            cy = (bd['min']['y'] + bd['max']['y']) / 2.0
            # проекции bounds на касательную
            corners_t = []
            for bx in (bd['min']['x'], bd['max']['x']):
                for by in (bd['min']['y'], bd['max']['y']):
                    corners_t.append((bx - cx) * tx + (by - cy) * ty)
            t_half = max(abs(c) for c in corners_t) + 5.0
            pts = []
            for dn in (3.0, 70.0):
                for dt in (-t_half, t_half):
                    for dz in (bd['min']['z'] - 5.0, bd['max']['z'] + 5.0):
                        wx = loc['x'] - nx * 2.0
                        wy = loc['y'] - ny * 2.0
                        pts.append((wx + nx * dn + tx * dt,
                                    wy + ny * dn + ty * dt, dz))
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            zs = [p[2] for p in pts]
            box = {'min': {'x': min(xs), 'y': min(ys), 'z': min(zs)},
                   'max': {'x': max(xs), 'y': max(ys), 'z': max(zs)},
                   'isValid': True}
            res = call(SCN, 'find_actors', {'name': None, 'tag': None, 'root': None,
                                            'actor_type': None, 'bounds': box,
                                            'collision_channels': CH})
            hits = []
            for o in res or []:
                orp = o['refPath'] if isinstance(o, dict) else str(o)
                if orp == rp or 'LevelBorder' in orp:
                    continue
                try:
                    ol = call(ACT, 'get_label', {'actor': {'refPath': orp}})
                except Exception:
                    ol = orp[-40:]
                hits.append(ol)
            out['checked'] += 1
            if hits:
                out['bad'].append({'lamp': label, 'overlap': hits[:6],
                                   'loc': [round(loc['x']), round(loc['y']),
                                           round(loc['z'])]})
        except Exception as e:
            out['errs'].append(str(e)[:100])
    return out
