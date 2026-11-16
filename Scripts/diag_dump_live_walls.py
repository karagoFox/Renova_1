# -*- coding: utf-8 -*-
"""Живой дамп: LevelBorder* (стены −4) + К*Труба* (не АМ_) с границами."""
import json, subprocess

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

def dump(pattern, pred, out):
    refs = call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})["returnValue"]
    n = 0
    with open(out, 'w', encoding='utf-8') as f:
        f.write('[\n')
        first = True
        for ref in refs:
            try:
                lab = label_of(ref)
            except Exception:
                continue
            if not pred(lab):
                continue
            b = call(ACT, "get_actor_bounds", {"actor": {"refPath": ref["refPath"]}, "only_colliding_components": False})["returnValue"]
            f.write(('' if first else ',\n') + json.dumps({"label": lab, "min": b["min"], "max": b["max"]}, ensure_ascii=False))
            f.flush()
            first = False
            n += 1
        f.write('\n]\n')
    print(f"{out}: {n}", flush=True)

dump("LevelBorder", lambda l: l.startswith("LevelBorder"), "Scripts/diag_levelborders_live.json")
dump("Труба_", lambda l: ('Труба' in l) and (not l.startswith('АМ_')), "Scripts/diag_ktubes_live.json")
print("done", flush=True)
