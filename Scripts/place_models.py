# -*- coding: utf-8 -*-
"""Замена примитивов этажа -4 на импортированные CC0-модели.
Идемпотентно: если актора с новой меткой уже нет — создаёт; старый примитив удаляет.
Usage: python place_models.py [--only N] [--start N] [--limit N]
"""
import json, subprocess, os, sys

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"

only = start = limit = None
argv = sys.argv[1:]
while argv:
    a = argv.pop(0)
    if a == "--only": only = int(argv.pop(0))
    elif a == "--start": start = int(argv.pop(0))
    elif a == "--limit": limit = int(argv.pop(0))

def call(toolset, tool, args):
    p = subprocess.run(["python", UE, "call", toolset, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool} failed: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

plan = json.load(open('Scripts/art_pass_plan.json', encoding='utf-8'))
bounds = json.load(open('Scripts/model_bounds.json', encoding='utf-8'))

def new_label(old):
    # К10_Насос_0 -> А10_Насос_0
    if old.startswith('К'):
        return 'А' + old[1:]
    return 'А_' + old

records = plan[only:only+1] if only is not None else plan[start or 0: (start or 0) + limit if limit else None]

for i, rec in enumerate(records):
    name = rec['model']
    b = bounds[name]
    size = {k: b['max'][k] - b['min'][k] for k in 'xyz'}
    # равномерный масштаб под целевой габарит (fit-inside)
    s = min(rec['desired'][j] * 100.0 / size[ax] for j, ax in enumerate('xyz'))
    bottom_z = rec['loc'][2] - rec['prim_scale'][2] * 50.0          # низ примитива, см
    new_z = bottom_z - b['min']['z'] * s                            # учёт пивота модели
    rot = rec['rot']  # [pitch, yaw, roll] из дампа
    label = new_label(rec['old_label'])

    # 1) есть ли уже наш актор? (идемпотентность)
    existing = call(SCENE, "find_actors", {"name": label, "tag": "", "collision_channels": []})["returnValue"]
    if existing:
        print(f"[{i}] {label} уже существует, пропуск создания")
        new_ref = existing[0]
    else:
        r = call(SCENE, "add_to_scene_from_asset", {
            "asset_path": f"/Game/MY_Content/Art/Models/{name}",
            "name": label,
            "xform": {
                "location": {"x": rec['loc'][0], "y": rec['loc'][1], "z": new_z},
                "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                "scale": {"x": s, "y": s, "z": s},
            },
        })
        new_ref = r["returnValue"]
        print(f"[{i}] {label} <- {name} scale={s:.3f} z={new_z:.1f}")

    # 2) папка
    ref = new_ref["refPath"] if isinstance(new_ref, dict) else new_ref
    call(SCENE, "set_actor_folder", {"actor": {"refPath": ref},
                                     "folder_path": f"Art/Room_{rec['room']}"})

    # 3) удалить старый примитив
    old = call(SCENE, "find_actors", {"name": rec['old_label'], "tag": "", "collision_channels": []})["returnValue"]
    if old:
        call(SCENE, "remove_from_scene", {"actor": old[0]})
        print(f"[{i}]   старый '{rec['old_label']}' удалён")
    else:
        print(f"[{i}]   старый '{rec['old_label']}' НЕ НАЙДЕН")

print("DONE")
