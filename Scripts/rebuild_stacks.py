# -*- coding: utf-8 -*-
"""Починка штабелей v2.
- Штабель = записи с ОДИНАКОВЫМИ XY (разные Z).
- Только многоярусные группы: нижний ярус на пол, выше — друг на друге.
- Одиночные объекты не трогаем (кроме бочек/насосов R10 — возврат на место).
- Восстанавливает пропавшие ящики.
"""
import json, subprocess, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
os.chdir(r"E:\Games-with-AI\Renova 5.8")
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACTOR = "editor_toolset.toolsets.actor.ActorTools"

def call(toolset, tool, args):
    p = subprocess.run(["python", UE, "call", toolset, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

plan = json.load(open('Scripts/art_pass_plan.json', encoding='utf-8'))
bounds = json.load(open('Scripts/model_bounds.json', encoding='utf-8'))

FLOOR = {'04': 105.0, '07': -40.0, '10': 5.0, '14': 105.0}
R13_FLOORS = {}  # (x,y) -> пол платформы

def find(label):
    r = call(SCENE, "find_actors", {"name": label, "tag": "", "collision_channels": []})
    return r["returnValue"]

def move(ref, x, y, z):
    call(ACTOR, "set_actor_transform", {"actor": {"refPath": ref},
        "xform": {"location": {"x": x, "y": y, "z": z}}, "worldspace": True})

def height(ref):
    bb = call(ACTOR, "get_actor_bounds", {"actor": {"refPath": ref}})["returnValue"]
    return bb["max"]["z"] - bb["min"]["z"], bb

# 1) группировка по XY
groups = {}
for rec in plan:
    key = (round(rec['loc'][0]), round(rec['loc'][1]))
    groups.setdefault(key, []).append(rec)

for key, recs in sorted(groups.items()):
    recs = sorted(recs, key=lambda r: r['loc'][2])
    room = recs[0]['room']
    if len(recs) < 2:
        # одиночный объект: возврат R10 бочек/насосов, остальное не трогаем
        rec = recs[0]
        if room == '10' and ('Бочки' in rec['old_label'] or 'Насос' in rec['old_label']):
            nl = 'А' + rec['old_label'][1:]
            found = find(nl)
            if found:
                b = bounds[rec['model']]
                size = {k: b['max'][k] - b['min'][k] for k in 'xyz'}
                s = min(rec['desired'][j] * 100.0 / size[ax] for j, ax in enumerate('xyz'))
                floor = -40.0 if 'Бочки' in rec['old_label'] else None
                if floor is not None:
                    z = floor - b['min']['z'] * s
                else:
                    z = rec['loc'][2] - rec['prim_scale'][2] * 50.0 - b['min']['z'] * s
                move(found[0]["refPath"], rec['loc'][0], rec['loc'][1], z)
                print(f"возврат {nl} на z={z:.1f}")
        continue
    if room != '13' and room not in FLOOR:
        continue

    # акторы (воссоздаём пропавших)
    actors = []
    for rec in recs:
        nl = 'А' + rec['old_label'][1:]
        found = find(nl)
        if not found:
            b = bounds[rec['model']]
            size = {k: b['max'][k] - b['min'][k] for k in 'xyz'}
            s = min(rec['desired'][j] * 100.0 / size[ax] for j, ax in enumerate('xyz'))
            r = call(SCENE, "add_to_scene_from_asset", {
                "asset_path": f"/Game/MY_Content/Art/Models/{rec['model']}",
                "name": nl,
                "xform": {
                    "location": {"x": rec['loc'][0], "y": rec['loc'][1], "z": 0.0},
                    "rotation": {"pitch": rec['rot'][0], "yaw": rec['rot'][1], "roll": rec['rot'][2]},
                    "scale": {"x": s, "y": s, "z": s},
                },
            })
            ref = r["returnValue"]["refPath"]
            call(SCENE, "set_actor_folder", {"actor": {"refPath": ref}, "folder_path": f"Art/Room_{room}"})
            print(f"воссоздан {nl}")
            found = [{"refPath": ref}]
        actors.append((rec, found[0]["refPath"]))

    # пол колонки
    if room == '13':
        if key not in R13_FLOORS:
            _, bb = height(actors[-1][1])  # верхний ящик сидит на платформе
            R13_FLOORS[key] = bb["min"]["z"]
        floor = R13_FLOORS[key]
    else:
        floor = FLOOR[room]

    z = floor
    for rec, ref in actors:
        h, bb = height(ref)
        tf = call(ACTOR, "get_actor_transform", {"actor": {"refPath": ref}})["returnValue"]
        x, y, zz = tf["location"]["x"], tf["location"]["y"], tf["location"]["z"]
        delta = z - bb["min"]["z"]
        if abs(delta) > 0.3:
            move(ref, x, y, zz + delta)
        print(f"  А{rec['old_label'][1:]}: ярус z={z:.1f} (пол {floor:.1f})")
        z += h

print("DONE")
