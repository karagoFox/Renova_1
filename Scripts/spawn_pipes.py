# -*- coding: utf-8 -*-
"""Расстановка трубных систем −4.
Для каждой стены: трассировка пола на середине стены -> ярусы 0.5/1.1/1.7 м,
стояки на концах, отводы в узлах, кабель на 2.3 м. Идемпотентно (метка АТ_).
"""
import json, subprocess, os, math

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

walls_plan = json.load(open('Scripts/pipe_walls.json', encoding='utf-8'))
TIERS = [0.5, 1.1, 1.7]
CABLE_Z = 2.3
FAILSAFE_FLOOR = {'Room_04': 105.0, 'Room_14': 105.0}

spawned, failed_floors = 0, []

def spawn(label, x, y, z, rot, scale, folder, asset):
    global spawned
    ex = call("find_actors", {"name": label, "tag": "", "collision_channels": []})["returnValue"]
    if ex:
        return
    r = call("add_to_scene_from_asset", {
        "asset_path": asset,
        "name": label,
        "xform": {"location": {"x": x, "y": y, "z": z},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}},
    })
    ref = r["returnValue"]["refPath"]
    call("set_actor_folder", {"actor": {"refPath": ref}, "folder_path": folder})
    spawned += 1

for wp in walls_plan:
    room, axis, fixed, a0, a1, inward, diam, tag = wp
    mid = (a0 + a1) / 2
    fx, fy = (fixed, mid) if axis == 'y' else (mid, fixed)
    floor = trace_floor(fx, fy)
    if floor is None:
        floor = FAILSAFE_FLOOR.get(room)
    if floor is None:
        failed_floors.append((room, tag))
        continue
    off = fixed + inward  # линия труб внутри комнаты
    z0, z1 = floor + TIERS[0] * 100, floor + TIERS[-1] * 100
    L = a1 - a0
    rot_h = [90, 90, 0] if axis == 'y' else [90, 0, 0]
    if axis == 'y':
        loc_h = [off, mid, 0]; loc_v = [off, 0, (z0 + z1) / 2]
    else:
        loc_h = [mid, off, 0]; loc_v = [0, off, (z0 + z1) / 2]
    for ti, tz in enumerate(TIERS):
        loc = list(loc_h); loc[2] = floor + tz * 100
        spawn(f"АТ_{tag}_Ярус_{ti}", loc[0], loc[1], loc[2], rot_h, [diam, diam, L / 100], f"ArtPipes/{room}", "/Engine/BasicShapes/Cylinder.Cylinder")
    # кабель
    cab_off = off + (12 if inward > 0 else -12)
    loc = list(loc_h)
    if axis == 'y': loc[0] = cab_off
    else: loc[1] = cab_off
    loc[2] = floor + CABLE_Z * 100
    spawn(f"АТ_{tag}_Кабель", loc[0], loc[1], loc[2], rot_h, [0.08, 0.08, L / 100], f"ArtPipes/{room}", "/Engine/BasicShapes/Cylinder.Cylinder")
    # стояки и отводы на концах
    for ei, e in enumerate((a0, a1)):
        if axis == 'y':
            spawn(f"АТ_{tag}_Стояк_{ei}", off, e, (z0 + z1) / 2, [0, 0, 0], [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", "/Engine/BasicShapes/Cylinder.Cylinder")
            for ti, tz in enumerate(TIERS):
                spawn(f"АТ_{tag}_Отвод_{ei}_{ti}", off, e, floor + tz * 100, [0, 0, 0], [diam * 1.15] * 3, f"ArtPipes/{room}", "/Engine/BasicShapes/Sphere.Sphere")
        else:
            spawn(f"АТ_{tag}_Стояк_{ei}", e, off, (z0 + z1) / 2, [0, 0, 0], [diam, diam, (z1 - z0) / 100], f"ArtPipes/{room}", "/Engine/BasicShapes/Cylinder.Cylinder")
            for ti, tz in enumerate(TIERS):
                spawn(f"АТ_{tag}_Отвод_{ei}_{ti}", e, off, floor + tz * 100, [0, 0, 0], [diam * 1.15] * 3, f"ArtPipes/{room}", "/Engine/BasicShapes/Sphere.Sphere")
    print(f"{room} {tag}: пол {floor:.1f}, трасса {'Y' if axis=='y' else 'X'} {a0:.0f}..{a1:.0f}")

print(f"\nсоздано: {spawned}, пол не найден: {failed_floors}")
