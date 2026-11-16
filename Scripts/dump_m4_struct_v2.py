# -*- coding: utf-8 -*-
"""Целевой дамп -4 v2: таймауты на каждый вызов, построчный прогресс в лог,
запись инкрементальная. Только структурные группы."""
import json, subprocess, time, os

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"
LOG = open(r"E:\Games-with-AI\Renova 5.8\Scripts\dump_m4_struct_v2.log", "w", encoding="utf-8")

def log(msg):
    LOG.write(msg + "\n")
    LOG.flush()

def call(ts, tool, args, timeout=40):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout[:200]} {p.stderr[:200]}")
    return json.loads(p.stdout)

PATTERNS = [
    "LevelBorder", "Потолок", "Дверь", "К02_", "К06_", "К01_", "К05_",
    "П_Вода", "П_Бассейн", "П_Канал", "Магистраль",
    "К03_", "К04_", "К07_", "К08_", "К10_", "К11_", "К12_", "К13_", "К14_",
    "АМ_",
]

seen = {}
t0 = time.time()
for pat in PATTERNS:
    try:
        refs = call(SCENE, "find_actors", {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
    except Exception as e:
        log(f"FIND-FAIL {pat}: {e}")
        continue
    new = [r for r in refs if r["refPath"] not in seen]
    log(f"PATTERN {pat}: refs={len(refs)} new={len(new)} elapsed={time.time()-t0:.0f}s")
    for i, ref in enumerate(new):
        rp = ref["refPath"]
        try:
            lab = call(ACT, "get_label", {"actor": {"refPath": rp}})["returnValue"]
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": rp}, "only_colliding_components": False})["returnValue"]
        except subprocess.TimeoutExpired:
            log(f"  TIMEOUT {rp}")
            continue
        except Exception as e:
            log(f"  ERR {rp}: {str(e)[:120]}")
            continue
        seen[rp] = {"label": lab, "min": b["min"], "max": b["max"]}
        if len(seen) % 100 == 0:
            log(f"  progress: {len(seen)} actors, {time.time()-t0:.0f}s")

out = r"E:\Games-with-AI\Renova 5.8\Scripts\m4_struct_2026-11-14.json"
with open(out, "w", encoding="utf-8") as f:
    json.dump(list(seen.values()), f, ensure_ascii=False, indent=1)
log(f"TOTAL: {len(seen)} in {time.time()-t0:.0f}s")
LOG.close()
print("DONE", len(seen))
