# -*- coding: utf-8 -*-
"""Исправление трубных трасс с ошибочным полом: удаление и переспавн с правильным z."""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

def call(tool, args):
    p = subprocess.run(["python", UE, "call", SCENE, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

# исправленные пола (по данным трассировок комнат)
FIX = {
    '01_0': 5.0, '01_1': 5.0, '02_0': 5.0, '02_1': 5.0,
    '05_0': 55.0, '05_1': 55.0,
    '12_0': 5.0, '12_1': 5.0,
    '14_1': 105.0,
    'dor_to_07_0': None,  # определим трассировкой четвертных точек
    'dor_to_07_1': None,
}

def trace_floor(x, y):
    for z0 in (100.0, 220.0):
        tr = call("trace_world", {"start": {"x": x, "y": y, "z": z0},
                                  "end": {"x": x, "y": y, "z": z0 - 600}})
        dist = tr["returnValue"]
        if dist is not None and dist > 1:
            top = z0 - dist
            if top < z0 - 2:
                return top
    return None

walls = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
TIERS = [0.5, 1.1, 1.7]
CABLE_Z = 2.3

# удаляем неправильные трассы
for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if tag not in FIX:
        continue
    labels = [f"АТ_{tag}_Ярус_{i}" for i in range(3)] + [f"АТ_{tag}_Кабель",
              f"АТ_{tag}_Стояк_0", f"АТ_{tag}_Стояк_1"] + \
             [f"АТ_{tag}_Отвод_{e}_{t}" for e in (0, 1) for t in range(3)]
    for lb in labels:
        for ref in call("find_actors", {"name": lb, "tag": "", "collision_channels": []})["returnValue"]:
            call("remove_from_scene", {"actor": ref})
    print(f"удалена трасса {tag}")

# определяем пол коридора по четвертным точкам
corr = [w for w in walls if w[7].startswith('dor_to_07')]
for wp in corr:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    hs = []
    for fx in (a0 + (a1 - a0) * 0.25, a0 + (a1 - a0) * 0.75):
        h = trace_floor(fx, fixed)
        if h is not None:
            hs.append(h)
    hs = [h for h in hs if -60 <= h <= 80] or hs
    FIX[tag] = min(hs) if hs else 35.0
    print(f"коридор {tag}: пол {FIX[tag]}")

CYL = "/Engine/BasicShapes/Cylinder.Cylinder"
SPH = "/Engine/BasicShapes/Sphere.Sphere"
spawned = 0

def spawn(label, x, y, z, rot, scale, folder, asset):
    global spawned
    r = call("add_to_scene_from_asset", {
        "asset_path": asset, "name": label,
        "xform": {"location": {"x": x, "y": y, "z": z},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}},
    })
    ref = r["returnValue"]["refPath"]
    call("set_actor_folder", {"actor": {"refPath": ref}, "folder_path": folder})
    spawned += 1

for wp in walls:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    if tag not in FIX:
        continue
    floor = FIX[tag]
    off = fixed + inward
    z0, z1 = floor + TIERS[0] * 100, floor + TIERS[-1] * 100
    L = a1 - a0
    mid = (a0 + a1) / 2
    rot_h = [90, 90, 0] if axis == 'y' else [90, 0, 0]
    if axis == 'y':
        c = (off, mid)
    else:
        c = (mid, off)
    for ti, tz in enumerate(TIERS):
        spawn(f"АТ_{tag}_Ярус_{ti}", c[0], c[1], floor + tz * 100, rot_h, [diam, diam, L / 100], f"ArtPipes/{room}", CYL)
    cab = list(c)
    if axis == 'y':
        cab[0] += 12 if inward > 0 else -12
    else:
        cab[1] += 12 if inward > 0 else -12
    spawn(f"АТ_{tag}_Кабель", cab[0], cab[1], floor + CABLE_Z * 100, rot_h, [0.08, 0.08, L / 100], f"ArtPipes/{room}", CYL)
    for ei, e in enumerate((a0, a1)):
        if axis == 'y':
            spawn(f"АТ_{tag}_Стояк_{ei}", off, e, (z0 + z1) / 2, [0, 0, 0], [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", CYL)
            for ti, tz in enumerate(TIERS):
                spawn(f"АТ_{tag}_Отвод_{ei}_{ti}", off, e, floor + tz * 100, [0, 0, 0], [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
        else:
            spawn(f"АТ_{tag}_Стояк_{ei}", e, off, (z0 + z1) / 2, [0, 0, 0], [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", CYL)
            for ti, tz in enumerate(TIERS):
                spawn(f"АТ_{tag}_Отвод_{ei}_{ti}", e, off, floor + tz * 100, [0, 0, 0], [diam * 1.15] * 3, f"ArtPipes/{room}", SPH)
    print(f"переспавн {tag}: пол {floor}")

print(f"создано {spawned}")
