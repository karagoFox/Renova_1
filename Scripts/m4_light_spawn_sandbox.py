# -*- coding: utf-8 -*-
"""Фаза 3 (v3): светильники -4 строго по правилам владельца (22:18 28.11):
1. Никаких подвесных труб. Bulkhead-меш крепится задней плоской стенкой вплотную
   к стене/колонне (задняя крышка = локальный y=0 у обоих мешей, плафон в +Y).
2. Yaw: локальный +Y смотрит в комнату по нормали стены; pivot на поверхности стены
   + 0.5 см, без зазора и проваливания.
3. Перед установкой box-проверка 50x50x50 см перед точкой крепления (5 трасс);
   занято (трубы/наросты/пропсы) -> сдвиг на 100 см вдоль стены, до 4 попыток.
   Высота 240-280 см от пола.
4. Кабель: вертикально вверх ВПЛОТНУЮ к стене (2 см от стены), сбоку от корпуса,
   от верхней грани корпуса до потолка. Не в воздухе.
Идемпотентно: cleanup по папкам ROOT/*."""
import json, math

BATCH_START = 0   # раннер подставляет диапазон
BATCH_END = 999

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
OBJ = 'editor_toolset.toolsets.object.ObjectTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'

MESH_A = '/Game/UndergroundTunnel/Meshes/Props/SM_Light01a.SM_Light01a'
MESH_B = '/Game/UndergroundTunnel/Meshes/Props/SM_Light02b.SM_Light02b'
WIRE = '/Game/UndergroundTunnel/Meshes/Props/SM_ElectricalWire01a_Straight_100.SM_ElectricalWire01a_Straight_100'
SPOT = '/Script/Engine.SpotLight'
ROOT = 'Generated_Level4_Lights_And_Wires'
SCALE = 2.0
TOP_LAMP = 23.0  # верх корпуса при scale 2 (bounds z +11.4 * 2)


def run():
    log = []
    skipped = []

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

    plan_txt = call(AST, 'read_file', {'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/m4_light_plan.json'})
    if isinstance(plan_txt, dict):
        plan_txt = plan_txt.get('content', '')
    lamps = json.loads(plan_txt)['lamps']
    log.append('lamps to spawn: %d' % len(lamps))

    def xform(x, y, z, pitch=0.0, yaw=0.0, roll=0.0, s=1.0, sx=None):
        return {'location': {'x': x, 'y': y, 'z': z},
                'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': roll},
                'scale': {'x': sx if sx else s, 'y': s, 'z': s}}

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

    def nearest_wall(x, y, z, maxd=620.0):
        best = None
        for yaw, dx, dy in ((0, 1, 0), (90, 0, 1), (180, -1, 0), (270, 0, -1)):
            d = trace(x, y, z, x + dx * maxd, y + dy * maxd, z)
            if d is not None and 30 < d < maxd:
                if best is None or d < best[0]:
                    best = (d, yaw, dx, dy)
        return best

    def front_clear(wx, wy, wz, nx, ny):
        """Аппроксимация sphere_trace радиусом 70 см перед плафоном:
        сетка лучей наружу по нормали (3 по стене x 4 по z).
        Диапазон z покрывает оба меша (корпус свисает до -38 см ниже пивота).
        Ловит диагональные балки, трубы, лестницы. Чисто = True."""
        tx, ty = -ny, nx  # касательная вдоль стены
        for t_off in (0.0, 30.0, -30.0):
            for z_off in (-38.0, -19.0, 0.0, 12.0):
                sx0 = wx + nx * 2.0 + tx * t_off
                sy0 = wy + ny * 2.0 + ty * t_off
                d = trace(sx0, sy0, wz + z_off,
                          sx0 + nx * 70.0, sy0 + ny * 70.0, wz + z_off)
                if d is not None and d < 66.0:
                    return False
        return True

    def corner_clear(wx, wy, wz, nx, ny, tx, ty):
        """Отступ 70 см от внутренних углов: стена должна продолжаться
        на +/-70 см вдоль касательной на том же расстоянии."""
        for s in (70.0, -70.0):
            cx = wx + tx * s
            cy = wy + ty * s
            d = trace(cx + nx * 30.0, cy + ny * 30.0, wz,
                      cx - nx * 45.0, cy - ny * 45.0, wz)
            if d is None or d < 22.0 or d > 38.0:
                return False
        return True

    CH = ['ObjectTypeQuery1', 'ObjectTypeQuery2', 'ObjectTypeQuery3',
          'ObjectTypeQuery4', 'ObjectTypeQuery5', 'ObjectTypeQuery6']

    def volume_clear(wx, wy, wz, nx, ny, tx, ty):
        """Один нативный overlap-запрос: коробка от стены +2 до +70 см,
        +/-35 см вдоль стены, z -40..+25 (полный объём обоих мешей + зона
        перед плафоном). Ловит трубы вдоль стены, балки, лестницы, наросты.
        LevelBorder (редакторская рамка) игнорируется. Чисто = True."""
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
            if 'LevelBorder' in rp:
                continue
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
        # сдвиги вдоль стены: 0, +100, -100, +200, -200 (определяется после нахождения стены)
        for h in (260.0, 240.0, 280.0):
            if placed:
                break
            z = floor_z + h
            w = nearest_wall(px, py, z)
            if not w:
                continue
            d, yaw, dx, dy = w
            nx, ny = -dx, -dy          # нормаль в комнату
            tx, ty = -dy, dx           # касательная
            for shift in (0.0, 100.0, -100.0, 200.0, -200.0):
                # точка на стене с учётом сдвига вдоль неё
                wx = px + dx * d + tx * shift
                wy = py + dy * d + ty * shift
                # убедиться, что сдвинутая точка всё ещё у стены (не вылетела за угол)
                back = trace(wx + nx * 30.0, wy + ny * 30.0, z,
                             wx - nx * 30.0, wy - ny * 30.0, z)
                if back is None or back > 34.0 or back < 3.0:
                    continue
                if not corner_clear(wx, wy, z, nx, ny, tx, ty):
                    continue
                if not volume_clear(wx, wy, z, nx, ny, tx, ty):
                    continue
                # проверка "та же комната": в 50 см от стены пол должен быть
                # на высоте пола этой комнаты (иначе - стена чужой комнаты/фасад)
                fz = trace(wx + nx * 50.0, wy + ny * 50.0, z,
                           wx + nx * 50.0, wy + ny * 50.0, z - 600.0)
                if fz is None or abs(fz - h) > 80.0:
                    continue
                # --- спавн меша: лицевая сторона = локальный +X (make_rot_from_x
                # от нормали стены), пивот в ImpactPoint + нормаль * 2 см ---
                mx = wx + nx * 2.0
                my = wy + ny * 2.0
                mesh_yaw = (yaw + 180) % 360
                mesh_path = MESH_A if (n % 2 == 0) else MESH_B
                # pitch/roll всегда 0 (правка владельца: Y в ноль, без наклонов)
                mesh_ref = ref_of(call(SCN, 'add_to_scene_from_asset', {
                    'asset_path': mesh_path, 'name': 'Л4_Бра_%03d' % n,
                    'xform': xform(mx, my, z, pitch=0.0, yaw=mesh_yaw, s=SCALE)}))
                if mesh_ref:
                    folder_of(mesh_ref, 'Lamps')

                state = L['state']
                if state != 'broken':
                    # спот: +18 см наружу от стены (корпус не блокирует свет),
                    # вперёд от стены и вниз на 40° (правка владельца 29.11)
                    sx_, sy_ = wx + nx * 18.0, wy + ny * 18.0
                    spot_yaw = (yaw + 180) % 360
                    spot = ref_of(call(SCN, 'add_to_scene_from_class', {
                        'actor_type': {'refPath': SPOT}, 'name': 'Л4_Свет_%03d' % n,
                        'xform': xform(sx_, sy_, z - 5.0, pitch=-40.0, yaw=spot_yaw)}))
                    if not spot:
                        log.append('SPOT FAILED for lamp %d' % n)
                    if spot:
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

                # кабели/подвесные трубы НЕ ставим (правило владельца 28.11 22:39)
                placed = True
                break
        if not placed:
            skipped.append((n, px, py))

    return {'log': log + ['done: %d lamps, placed: %d, skipped: %s' %
                          (n, n - len(skipped), skipped)]}
