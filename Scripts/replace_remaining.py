# -*- coding: utf-8 -*-
"""Замена оставшихся примитивных труб/проводов −4 на модели PipesKit. v2
Цели: К*_Труба_* (кроме К09), Магистраль_*, Потолок_Труба_*, Потолок_Кабель_*.
Старый цилиндр: длина вдоль локального Z (pivot в центре), диаметр scale.x.
Модель pipe02: длина вдоль локальной X, нативно 1407.3 см, Ø 49.6 см,
геометрия от pivot на -703.7*sx по X. cab_l: 1396.7 см вдоль X, центр -698.3.
Повороты модели: X=(0,0,0), Y=(0,90,0), Z=(90,0,0) — вертикально.
Ось старой трубы определяем из R*(0,0,1) через rotmath (проверен).
"""
import json, subprocess, os, sys, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rotmath import rotator_to_matrix, apply_rot

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

KIT = "/Game/MY_Content/Art/Models/PipesKit/"
A_PIPE = KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"
A_CABLE = KIT + "modular_electric_cables_cable_straight_long"

PIPE_L0, PIPE_D0, PIPE_HALF = 1407.3, 49.6, 703.65
CAB_L0, CAB_HALF = 1396.7, 698.3

ROTS = {'X': (0, 0, 0), 'Y': (0, 90, 0), 'Z': (90, 0, 0)}

def pivot_for_axis(axis, half_scaled, target):
    if axis == 'X':
        return (target[0] + half_scaled, target[1], target[2])
    if axis == 'Y':
        return (target[0], target[1] + half_scaled, target[2])
    return (target[0], target[1], target[2] + half_scaled)

# метки целей из дампа (актуально: сверяем по живому уровню)
d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
targets = []  # (label, folder)
for a in d:
    lab = a['label']
    f = a.get('folder') or ''
    if '_M2' in f or '_M3' in f:
        continue
    if lab.startswith('К09'):
        continue
    if re.match(r'К\d\d_Труба', lab) or re.match(r'(Магистраль|Потолок_Труба|Потолок_Кабель)_', lab):
        targets.append((lab, f))
print("целей по дампу:", len(targets))

replaced = 0
skipped = 0
for lab, folder in targets:
    refs = call(SCENE, "find_actors", {"name": lab, "tag": "", "collision_channels": []})["returnValue"]
    if not refs:
        skipped += 1
        continue
    ref = refs[0]
    tr = call(ACT, "get_actor_transform", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
    loc = tr["location"]
    rot = tr["rotation"]
    sc = tr.get("scale") or {"x": 1, "y": 1, "z": 1}
    is_cable = 'Кабель' in lab
    L = sc["z"] * 100
    D = sc["x"] * 100 if sc["x"] > 0.01 else (8.0 if is_cable else 40.0)
    # ось старой трубы: куда смотрит локальный Z
    R = rotator_to_matrix(rot["pitch"], rot["yaw"], rot["roll"])
    dvec = apply_rot(R, [0, 0, 1])
    axis = max(('X', 'Y', 'Z'), key=lambda a_: abs(dvec[{'X': 0, 'Y': 1, 'Z': 2}[a_]]))
    target = (loc["x"], loc["y"], loc["z"])
    if is_cable:
        s_len = round(L / CAB_L0, 3)
        half = CAB_HALF * s_len
        p = pivot_for_axis(axis, half, target)
        scale = {"x": s_len, "y": 1, "z": 1}
        asset = A_CABLE
    else:
        s_len = round(L / PIPE_L0, 3)
        s_diam = round(D / PIPE_D0, 3)
        half = PIPE_HALF * s_len
        p = pivot_for_axis(axis, half, target)
        scale = {"x": s_len, "y": s_diam, "z": s_diam}
        asset = A_PIPE
    pr = ROTS[axis]
    r = call(SCENE, "add_to_scene_from_asset", {
        "asset_path": asset, "name": "АМ_" + lab,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": pr[0], "yaw": pr[1], "roll": pr[2]},
                  "scale": scale}})["returnValue"]
    call(SCENE, "set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})
    call(SCENE, "remove_from_scene", {"actor": ref})
    replaced += 1
    if replaced % 20 == 0:
        print(f"заменено {replaced}...")
print(f"заменено: {replaced}, пропущено (не найдены): {skipped}")
