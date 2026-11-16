# -*- coding: utf-8 -*-
"""Валидация: пересечения трубных стен (АМ_*) с оборудованием System/Room_XX.
Отчёт: pipe-метка × оборудование × объём пересечения (см³), только > 0."""
import json, subprocess, re

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

def label_of(ref):
    return call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})["returnValue"]

def bounds_of(ref):
    b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}})["returnValue"]
    return {k: (b["min"][k], b["max"][k]) for k in ("x", "y", "z")}

def overlap(a, b):
    dx = min(a["x"][1], b["x"][1]) - max(a["x"][0], b["x"][0])
    dy = min(a["y"][1], b["y"][1]) - max(a["y"][0], b["y"][0])
    dz = min(a["z"][1], b["z"][1]) - max(a["z"][0], b["z"][0])
    if dx > 0 and dy > 0 and dz > 0:
        return dx * dy * dz
    return 0.0

EQUIP = re.compile(r'(Насос|Фильтр|Бак|Коллектор|Щит|Шкаф|Вентилятор|Резервуар|Насосная|Задвижка|Вентиль)')

# трубы
pipe_refs = []
for ref in call(SCENE, "find_actors", {"name": "АМ_", "tag": "", "collision_channels": []})["returnValue"]:
    lab = label_of(ref)
    m = re.match(r'АМ_(\d\d)_\d_', lab)
    if m and m.group(1) != '09':
        pipe_refs.append((lab, ref))
print("трубных объектов:", len(pipe_refs))

# оборудование по папкам System/Room_XX (живой уровень)
equip = []
for room in range(1, 15):
    folder = f"System/Room_{room:02d}"
    try:
        refs = call(SCENE, "get_actors_in_folder", {"folder_path": folder})["returnValue"]
    except Exception:
        continue
    for ref in refs:
        try:
            lab = label_of(ref)
        except Exception:
            continue
        if EQUIP.search(lab):
            equip.append((lab, ref))
print("оборудования:", len(equip))

pipes = [(lab, bounds_of(ref)) for lab, ref in pipe_refs]
conflicts = []
for elab, eref in equip:
    eb = bounds_of(eref)
    for plab, pb in pipes:
        v = overlap(pb, eb)
        if v > 1000:  # > 1 литр
            conflicts.append((v, plab, elab))
conflicts.sort(reverse=True)
print("пересечений:", len(conflicts))
for v, plab, elab in conflicts[:60]:
    print(f"  {v/1e6:6.2f} м³  {plab:24s} × {elab}")
json.dump([[v, p, e] for v, p, e in conflicts],
          open('Scripts/pipe_conflicts.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
