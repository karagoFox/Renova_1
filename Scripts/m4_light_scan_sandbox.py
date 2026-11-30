# -*- coding: utf-8 -*-
"""Фаза 1: скан этажа -4. Сетка 300см: трасса вниз (пол) и вверх (потолок).
Плюс существующие источники света, двери, лестницы. Результат в Saved/m4_scan.json"""
import json

SCN = 'editor_toolset.toolsets.scene.SceneTools.'
ACT = 'editor_toolset.toolsets.actor.ActorTools.'
AST = 'editor_toolset.toolsets.asset.AssetTools.'

X0, X1 = -1200.0, 5100.0
Y0, Y1 = -400.0, 6050.0
STEP = 300.0
Z_TOP = 350.0     # старт трасс вниз (ниже потолка -4)
Z_BOT = -400.0    # конец трасс вниз
UP_DIST = 1200.0  # трасс вверх за потолком


def run():
    log = []

    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    def trace(x, y, z0, z1):
        return call(SCN, 'trace_world', {
            'start': {'x': x, 'y': y, 'z': z0},
            'end': {'x': x, 'y': y, 'z': z1}})

    # --- сетка сканирования ---
    pts = []
    nx = int((X1 - X0) / STEP) + 1
    ny = int((Y1 - Y0) / STEP) + 1
    for i in range(nx):
        for j in range(ny):
            x = X0 + i * STEP
            y = Y0 + j * STEP
            d = trace(x, y, Z_TOP, Z_BOT)
            if d is None:
                continue
            fz = Z_TOP - d
            d2 = trace(x, y, fz + 50.0, fz + 50.0 + UP_DIST)
            if d2 is None:
                continue
            cz = fz + 50.0 + d2
            pts.append({'x': x, 'y': y, 'floor': fz, 'ceil': cz})
    log.append('scan points: %d' % len(pts))

    # --- существующие источники света ---
    lights = []
    seen = set()
    for q in ('Свет', 'PointLight', 'SpotLight', 'Light'):
        try:
            refs = call(SCN, 'find_actors', {'name': q, 'tag': '', 'collision_channels': []})
        except Exception:
            continue
        for r in refs:
            rp = r.get('refPath') if isinstance(r, dict) else r
            if rp in seen:
                continue
            seen.add(rp)
            try:
                t = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
                loc = t.get('location', t.get('translation', {}))
                lights.append({'ref': rp.split('.')[-1], 'x': loc.get('x'), 'y': loc.get('y'), 'z': loc.get('z')})
            except Exception:
                pass
    log.append('lights: %d' % len(lights))

    # --- двери и лестницы ---
    POI = []
    for q in ('BP_Door', 'Stairs', 'лестн', 'Лестн'):
        try:
            refs = call(SCN, 'find_actors', {'name': q, 'tag': '', 'collision_channels': []})
        except Exception:
            continue
        for r in refs:
            rp = r.get('refPath') if isinstance(r, dict) else r
            try:
                t = call(ACT, 'get_actor_transform', {'actor': {'refPath': rp}})
                loc = t.get('location', t.get('translation', {}))
                if loc.get('z', 9999) < 400:  # только этаж -4
                    POI.append({'kind': q, 'ref': rp.split('.')[-1],
                                'x': loc.get('x'), 'y': loc.get('y'), 'z': loc.get('z')})
            except Exception:
                pass
    log.append('poi: %d' % len(POI))

    out = {'points': pts, 'lights': lights, 'poi': POI}
    call(AST, 'write_file', {'file_path': 'E:/Games-with-AI/Renova 5.8/Saved/m4_scan.json',
                             'content': json.dumps(out)})
    return {'log': log}
