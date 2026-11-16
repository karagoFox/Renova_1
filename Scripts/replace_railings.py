# -*- coding: utf-8 -*-
"""Замена примитивных перил (К*_Перила_*/К*_Поручень_*) на модели pipe02. v2
Геометрия сохраняется 1:1 (позиция/поворот/Ø/длина), меняется только меш.
Старый цилиндр: длина scale.z вдоль локального Z, pivot в центре.
Модель: длина вдоль локальной X, нативно 1407.3 см, Ø 49.6 см, pivot-смещение
-703.7*sx. Повороты: X=(0,0,0), Y=(0,90,0), Z=(90,0,0) — вертикально.
Ось определяем из R*(0,0,1) через rotmath (проверен).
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

A_PIPE = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"
PIPE_L0, PIPE_D0, PIPE_HALF = 1407.3, 49.6, 703.65
ROTS = {'X': (0, 0, 0), 'Y': (0, 90, 0), 'Z': (90, 0, 0)}

def pivot_for_axis(axis, half_scaled, target):
    if axis == 'X':
        return (target[0] + half_scaled, target[1], target[2])
    if axis == 'Y':
        return (target[0], target[1] + half_scaled, target[2])
    return (target[0], target[1], target[2] + half_scaled)

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
targets = []
for a in d:
    lab = a['label']
    f = a.get('folder') or ''
    if '_M2' in f or '_M3' in f:
        continue
    if re.search(r'К\d\d_Перила', lab) or re.search(r'К\d\d_Поручень', lab):
        targets.append((lab, f))
print("перил по дампу:", len(targets))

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
    L = sc["z"] * 100
    D = sc["x"] * 100
    R = rotator_to_matrix(rot["pitch"], rot["yaw"], rot["roll"])
    dvec = apply_rot(R, [0, 0, 1])
    axis = max(('X', 'Y', 'Z'), key=lambda a_: abs(dvec[{'X': 0, 'Y': 1, 'Z': 2}[a_]]))
    target = (loc["x"], loc["y"], loc["z"])
    s_len = round(L / PIPE_L0, 3)
    s_diam = round(D / PIPE_D0, 3)
    p = pivot_for_axis(axis, PIPE_HALF * s_len, target)
    pr = ROTS[axis]
    r = call(SCENE, "add_to_scene_from_asset", {
        "asset_path": A_PIPE, "name": "АМ_" + lab,
        "xform": {"location": {"x": p[0], "y": p[1], "z": p[2]},
                  "rotation": {"pitch": pr[0], "yaw": pr[1], "roll": pr[2]},
                  "scale": {"x": s_len, "y": s_diam, "z": s_diam}}})["returnValue"]
    call(SCENE, "set_actor_folder", {"actor": {"refPath": r["refPath"]}, "folder_path": folder})
    call(SCENE, "remove_from_scene", {"actor": ref})
    replaced += 1
    if replaced % 30 == 0:
        print(f"заменено {replaced}...")
print(f"перил заменено: {replaced}, пропущено: {skipped}")
