# -*- coding: utf-8 -*-
"""Проба якорей перед генерацией: bounds её фитингов/труб для точных стыковок."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"


def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout[-300:]} {p.stderr[-300:]}")
    return json.loads(p.stdout).get("returnValue")


def openings_of(bb, d_cm):
    size = {k: bb[k][1] - bb[k][0] for k in bb}
    ctr = {k: (bb[k][0] + bb[k][1]) / 2 for k in bb}
    d = d_cm / 2.0 + 1.0
    out = []
    for ax in ("x", "y", "z"):
        for sgn in (-1, 1):
            if size[ax] < d * 1.2:
                continue
            c = {k: ctr[k] for k in ctr}
            c[ax] = bb[ax][0] if sgn < 0 else bb[ax][1]
            out.append((ax, sgn, (round(c["x"], 1), round(c["y"], 1), round(c["z"], 1))))
    return out


for pattern, d in [
    ("АМ_Сеть_M1_shaft_r10_Труба_04", 40),
    ("АМ_Сеть_M2_r10_r8pump_Излом_6", 40),
    ("АМ_Сеть_M2_r10_r8pump_Труба_08", 40),
    ("АМ_Сеть_M2_r10_r8pump_П_Излом_8", 25),
]:
    refs = call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})
    if not refs:
        print(f"{pattern}: НЕ НАЙДЕН")
        continue
    b = call(ACT, "get_actor_bounds", {"actor": refs[0]})
    bb = {k: (b["min"][k], b["max"][k]) for k in ("x", "y", "z")}
    size = {k: round(bb[k][1] - bb[k][0], 1) for k in bb}
    ctr = {k: round((bb[k][0] + bb[k][1]) / 2, 1) for k in bb}
    print(f"{pattern}: size={size} ctr={ctr}")
    print("   openings:", openings_of(bb, d))
