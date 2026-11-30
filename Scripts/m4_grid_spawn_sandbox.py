# -*- coding: utf-8 -*-
"""Спавнер сетки освещения -4 (29.11, правила владельца):
1. Полный охват: узлы сетки 350 см по всему боксу этажа (план Saved/m4_grid_plan.json),
   без радиуса вокруг камеры.
2. Каждый узел крепится к ближайшей стене/колонне (4 осевых луча, до 700 см)
   на высоте пол+250 см. Большие залы -> фонари на всех стенах и колоннах,
   т.к. узлы сетки есть у каждой стены.
3. SpotLight строго по координатам меша: lamp_loc + wall_normal * 12 см,
   Z = Z меша, без смещения вдоль стены; наклон вниз 40°.
4. Проверки: угол 70 см, overlap-объём (стена+2 .. +70 см, +/-35 по стене,
   z -40..+25), та же комната по полу. Сдвиги вдоль стены 0/+/-100/+/-200.
5. Лог: Saved/m4_spawn_log_NN.json на батч + секторная сводка.
Идемпотентно: cleanup по папкам ROOT/* в первом батче."""
import json, math

BATCH_START = 0   # раннер подставляет диапазон
BATCH_END = 999

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'

MESH_A = '/Game/UndergroundTunnel/Meshes/Props/SM_Light01a.SM_Light01a'
MESH_B = '/Game/UndergroundTunnel/Meshes/Props/SM_Light02b.SM_Light02b'
SPOT = '/Script/Engine.SpotLight'
ROOT = 'Generated_Level4_Lights_And_Wires'
SCALE = 2.0
CH = ['ObjectTypeQuery1', 'ObjectTypeQuery2', 'ObjectTypeQuery3',
      'ObjectTypeQuery4', 'ObjectTypeQuery5', 'ObjectTypeQuery6']


def run():
    log = []
    skipped = []
    sector_counts = {}

    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    # --- cleanup (только первый батч) ---
    removed = 0
    if BATCH_START <= 1:
        try:
            fres = call(SCN, 'get_folders', {})
            existing = set(fres) if isinstance(fres, list) else set()
        except Exception:
            existing = None
        for sub in ('', '/Lamps', '/Lights', '/Wires'):
            fp = ROOT + sub
            if existing is not None and fp not in existing:
                continue
            try:
                actors = call(SCN, 'get_actors_in_folder', {'folder_path': fp})
            except Exception:
                actors = []
            for a in actors or []:
                rp = a.get('refPath') if isinstance(a, dict) else a
                try:
                    call(SCN, 'remove_from_scene', {'actor': {'refPath': rp}})
                    removed += 1
                except Exception:
                    pass
    log.append('cleanup removed: %d' % removed)

    plan_txt = call(AST, 'read_file', {'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/m4_grid_plan.json'})
    if isinstance(plan_txt, dict):
        plan_txt = plan_txt.get('content', '')
    lamps = json.loads(plan_txt)['lamps']
    log.append('grid lamps to try: %d' % len(lamps))

    def xform(x, y, z, pitch=0.0, yaw=0.0, roll=0.0, s=1.0):
        return {'location': {'x': x, 'y': y, 'z': z},
                'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': roll},
                'scale': {'x': s, 'y': s, 'z': s}}

    def ref_of(res):
        if isinstance(res, dict):
            return res.get('refPath') or res.get('actor', {}).get('refPath')
        return res

    def folder_of(actor_ref, sub):
        try:
            call(SCN, 'set_actor_folder', {'actor': {'refPath': actor_ref},
                                           'folder_path': ROOT + '/' + sub})
        except Exception:
            pass

    def trace(x0, y0, z0, x1, y1, z1):
        return call(SCN, 'trace_world', {'start': {'x': x0, 'y': y0, 'z': z0},
                                         'end': {'x': x1, 'y': y1, 'z': z1}})

    def nearest_wall(x, y, z, maxd=700.0):
        best = None
        for yaw, dx, dy in ((0, 1, 0), (90, 0, 1), (180, -1, 0), (270, 0, -1)):
            d = trace(x, y, z, x + dx * maxd, y + dy * maxd, z)
            if d is not None and 30 < d < maxd:
                if best is None or d < best[0]:
                    best = (d, yaw, dx, dy)
        return best

    def corner_clear(wx, wy, wz, nx, ny, tx, ty):
        for s in (70.0, -70.0):
            cx = wx + tx * s
            cy = wy + ty * s
            d = trace(cx + nx * 30.0, cy + ny * 30.0, wz,
                      cx - nx * 45.0, cy - ny * 45.0, wz)
            if d is None or d < 22.0 or d > 38.0:
                return False
        return True

    def volume_clear(wx, wy, wz, nx, ny, tx, ty):
        pts = []
        for dn in (2.0, 70.0):
            for dt in (-35.0, 35.0):
                for dz in (-40.0, 25.0):
                    pts.append((wx + nx * dn + tx * dt,
                                wy + ny * dn + ty * dt, wz + dz))
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        zs = [p[2] for p in pts]
        box = {'min': {'x': min(xs), 'y': min(ys), 'z': min(zs)},
               'max': {'x': max(xs), 'y': max(ys), 'z': max(zs)},
               'isValid': True}
        try:
            res = call(SCN, 'find_actors', {'name': None, 'tag': None, 'root': None,
                                            'actor_type': None, 'bounds': box,
                                            'collision_channels': CH})
        except Exception:
            return False
        for a in res or []:
            rp = a.get('refPath') if isinstance(a, dict) else str(a)
            # refPath не содержит метки; LevelBorder-стены отсекаем по толщине:
            # стена крепления начинается за dn>=2, соседние стены = реальное
            # препятствие (угол) и должны блокировать
            return False
        return True

    n = 0
    for L in lamps:
        n += 1
        if n < BATCH_START or n > BATCH_END:
            continue
        floor_z = L['floor']
        px, py = L['x'], L['y']
        placed = False
        z = floor_z + 250.0
        w = nearest_wall(px, py, z)
        if w:
            d, yaw, dx, dy = w
            nx, ny = -dx, -dy          # нормаль в комнату
            tx, ty = -dy, dx           # касательная
            for shift in (0.0, 100.0, -100.0, 200.0, -200.0):
                wx = px + dx * d + tx * shift
                wy = py + dy * d + ty * shift
                back = trace(wx + nx * 30.0, wy + ny * 30.0, z,
                             wx - nx * 30.0, wy - ny * 30.0, z)
                if back is None or back > 34.0 or back < 3.0:
                    continue
                if not corner_clear(wx, wy, z, nx, ny, tx, ty):
                    continue
                if not volume_clear(wx, wy, z, nx, ny, tx, ty):
                    continue
                # та же комната: в 50 см от стены пол на высоте этой комнаты
                # (fz = глубина луча от z до пола; ждём ~250 см)
                fz = trace(wx + nx * 50.0, wy + ny * 50.0, z,
                           wx + nx * 50.0, wy + ny * 50.0, z - 600.0)
                if fz is None or abs(250.0 - fz) > 80.0:
                    continue
                # --- меш: пивот на поверхности стены + 2 см, фронт в комнату ---
                mx = wx + nx * 2.0
                my = wy + ny * 2.0
                mesh_yaw = (yaw + 180) % 360
                mesh_path = MESH_A if (n % 2 == 0) else MESH_B
                mesh_ref = ref_of(call(SCN, 'add_to_scene_from_asset', {
                    'asset_path': mesh_path, 'name': 'Л4_Бра_g%03d' % n,
                    'xform': xform(mx, my, z, pitch=0.0, yaw=mesh_yaw, s=SCALE)}))
                if mesh_ref:
                    folder_of(mesh_ref, 'Lamps')

                state = L['state']
                if state != 'broken':
                    # спот строго по координатам меша: +12 см по нормали, Z меша
                    sx_, sy_ = mx + nx * 12.0, my + ny * 12.0
                    spot = ref_of(call(SCN, 'add_to_scene_from_class', {
                        'actor_type': {'refPath': SPOT}, 'name': 'Л4_Свет_g%03d' % n,
                        'xform': xform(sx_, sy_, z, pitch=-40.0, yaw=mesh_yaw)}))
                    if not spot:
                        log.append('SPOT FAILED g%03d' % n)
                    else:
                        comp = call(ACT, 'get_root_component', {'actor': {'refPath': spot}})
                        comp_ref = comp.get('refPath') if isinstance(comp, dict) else comp
                        if state == 'working':
                            props = {'Intensity': 12.0, 'AttenuationRadius': 750.0,
                                     'OuterConeAngle': 75.0, 'InnerConeAngle': 45.0,
                                     'bUseTemperature': True, 'Temperature': 3400.0,
                                     'bUseInverseSquaredFalloff': True,
                                     'CastShadows': bool(L.get('shadow')),
                                     'VolumetricScatteringIntensity': 0.3}
                        else:
                            cold = (n % 2 == 0)
                            props = {'Intensity': 3.5, 'AttenuationRadius': 500.0,
                                     'OuterConeAngle': 80.0, 'InnerConeAngle': 55.0,
                                     'bUseTemperature': True,
                                     'Temperature': 6000.0 if cold else 2200.0,
                                     'bUseInverseSquaredFalloff': True,
                                     'CastShadows': False,
                                     'VolumetricScatteringIntensity': 0.25}
                        call(OBJ, 'set_properties', {'instance': {'refPath': comp_ref},
                                                     'values': json.dumps(props)})
                        folder_of(spot, 'Lights')

                sec = (int(math.floor(wx / 1000.0)) * 1000,
                       int(math.floor(wy / 1000.0)) * 1000)
                sector_counts[sec] = sector_counts.get(sec, 0) + 1
                placed = True
                break
        if not placed:
            skipped.append((n, px, py))

    # --- лог батча в файл ---
    try:
        call(AST, 'write_file', {
            'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/m4_spawn_log_%03d.json' % BATCH_START,
            'content': json.dumps({'batch': BATCH_START,
                                   'placed': sum(sector_counts.values()),
                                   'sectors': {'%d,%d' % k: v for k, v in sector_counts.items()},
                                   'skipped': skipped}, ensure_ascii=False)})
    except Exception:
        pass

    return {'log': log + ['done batch %d-%d: placed %d, skipped %s' %
                          (BATCH_START, BATCH_END, sum(sector_counts.values()), skipped)]}
