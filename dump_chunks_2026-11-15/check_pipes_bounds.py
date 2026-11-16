# -*- coding: utf-8 -*-
"""Проверка труб −4 по живым bounds: стены (сквозняк), двери +1.4 м, шахта +1 м.
Возвращает структурированные нарушения: {pipe, kind, detail}."""
import json

F = "editor_toolset.toolsets.scene.SceneTools.find_actors"
L = "editor_toolset.toolsets.actor.ActorTools.get_label"
B = "editor_toolset.toolsets.actor.ActorTools.get_actor_bounds"

def call(tool, args):
    return execute_tool(tool, json.dumps(args))["returnValue"]

def run():
    def label_of(ref):
        return call(L, {"actor": ref})

    def bounds_of(ref):
        b = call(B, {"actor": ref})
        return {k: [b["min"][k], b["max"][k]] for k in ("x", "y", "z")}

    def ov(a, b2, m=0.0):
        return all(a[k][0] - m < b2[k][1] and b2[k][0] < a[k][1] + m for k in ("x", "y", "z"))

    groups = {}
    for key, pat in (("pipes", "АМ_"), ("walls", "LevelBorder"), ("doors", "Дверь"), ("shafts", "К02_Шахта")):
        items = []
        for r in call(F, {"name": pat, "tag": "", "collision_channels": []}):
            lb = label_of(r)
            if key == "pipes" and "Труба" not in lb:
                continue
            if key in ("walls", "doors") and not lb.startswith(pat):
                continue
            items.append((lb, bounds_of(r)))
        groups[key] = items

    out = []
    for lb, b in groups["pipes"]:
        exts = {k: b[k][1] - b[k][0] for k in ("x", "y", "z")}
        for wl, wb in groups["walls"]:
            if not ov(b, wb):
                continue
            host = False
            if exts["x"] > exts["y"] * 3 and (wb["x"][1] - wb["x"][0]) > (wb["y"][1] - wb["y"][0]) * 3 and \
               abs((wb["y"][0] + wb["y"][1]) / 2 - (b["y"][0] + b["y"][1]) / 2) < 60:
                host = True
            if exts["y"] > exts["x"] * 3 and (wb["y"][1] - wb["y"][0]) > (wb["x"][1] - wb["x"][0]) * 3 and \
               abs((wb["x"][0] + wb["x"][1]) / 2 - (b["x"][0] + b["x"][1]) / 2) < 60:
                host = True
            if not host:
                out.append({
                    "pipe": lb,
                    "kind": "through_wall",
                    "detail": f"СКВОЗЬ {wl} | труба x{b['x'][0]:.0f}..{b['x'][1]:.0f} y{b['y'][0]:.0f}..{b['y'][1]:.0f} z{b['z'][0]:.0f}..{b['z'][1]:.0f} | стена x{wb['x'][0]:.0f}..{wb['x'][1]:.0f} y{wb['y'][0]:.0f}..{wb['y'][1]:.0f} z{wb['z'][0]:.0f}..{wb['z'][1]:.0f}",
                })
        for dl, db in groups["doors"]:
            if ov(b, db, 140):
                out.append({"pipe": lb, "kind": "near_door", "detail": f"<1.4м от двери {dl}"})
        for sl, sb in groups["shafts"]:
            if b["x"][0] < sb["x"][1] + 100 and b["x"][1] > sb["x"][0] - 100 and \
               b["y"][0] < sb["y"][1] + 100 and b["y"][1] > sb["y"][0] - 100:
                out.append({"pipe": lb, "kind": "shaft_footprint", "detail": f"footprint шахты+1м ({sl})"})

    bad = {}
    for v in out:
        bad.setdefault(v["pipe"], []).append(v["kind"])
    return {
        "counts": {k: len(v) for k, v in groups.items()},
        "violations": out,
        "bad_pipes": sorted(bad.keys()),
        "bad_pipes_count": len(bad),
    }
