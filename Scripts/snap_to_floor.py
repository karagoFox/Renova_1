# -*- coding: utf-8 -*-
"""Прижимает нижнюю грань каждой модели арт-паса к верхней грани пола/фундамента.
Для каждого Актора: bounds -> трассировка вниз от нижней грани -> сдвиг по Z.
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
moves, skipped, nohit = [], [], []
for rec in plan:
    nl = ('А' + rec['old_label'][1:]) if rec['old_label'].startswith('К') else ('А_' + rec['old_label'])
    found = call(SCENE, "find_actors", {"name": nl, "tag": "", "collision_channels": []})["returnValue"]
    if not found:
        skipped.append(nl)
        continue
    ref = found[0]["refPath"]
    tf = call(ACTOR, "get_actor_transform", {"actor": {"refPath": ref}})["returnValue"]
    bd = call(ACTOR, "get_actor_bounds", {"actor": {"refPath": ref}})
    bb = bd["returnValue"]
    minz = bb["min"]["z"]
    x, y = tf["location"]["x"], tf["location"]["y"]
    # трассировка от точки на 1 см ниже нижней грани
    start_z = minz - 1.0
    tr = call(SCENE, "trace_world", {"start": {"x": x, "y": y, "z": start_z},
                                     "end": {"x": x, "y": y, "z": start_z - 500}})
    dist = tr["returnValue"]
    if dist is None:
        nohit.append(nl)
        continue
    floor_top = start_z - dist
    delta = floor_top - minz
    if abs(delta) < 0.5:
        continue  # уже в порядке
    new_z = tf["location"]["z"] + delta
    call(ACTOR, "set_actor_transform", {"actor": {"refPath": ref},
        "xform": {"location": {"x": x, "y": y, "z": new_z}}, "worldspace": True})
    moves.append((nl, round(delta, 1)))
    print(f"{nl}: сдвиг {delta:+.1f} см (пол на z={floor_top:.1f})")

print(f"\nперемещено: {len(moves)}, без изменений/пропущено: {len(plan)-len(moves)-len(nohit)-len(skipped)}, нет попадания: {len(nohit)}, не найдено: {len(skipped)}")
if nohit: print("нет попадания:", nohit)
if skipped: print("не найдено:", skipped)
json.dump(moves, open('Scripts/snap_moves.json', 'w'), ensure_ascii=False)
