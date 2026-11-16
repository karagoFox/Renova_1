# -*- coding: utf-8 -*-
"""Ближайшие живые соседи для 10 потолочных kit-моделей (стыки потолочной трассы)."""
import json, math

def load_bounds(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    out = []
    for a in data:
        try:
            mn, mx = a["min"], a["max"]
            out.append({"label": a["label"], "min": mn, "max": mx})
        except Exception:
            pass
    return out

kit = json.load(open("Scripts/diag_kit_actors.json", encoding='utf-8'))
live = []
for p in ("Scripts/diag_pipes_live_bounds.json", "Scripts/diag_ktubes_live.json", "Scripts/r9_live_full.json"):
    live += load_bounds(p)

def gap(a, b):
    """минимальное расстояние между боксами по 3 осям (отрицательное = пересечение)"""
    return max(
        max(a["min"]["x"] - b["max"]["x"], b["min"]["x"] - a["max"]["x"]),
        max(a["min"]["y"] - b["max"]["y"], b["min"]["y"] - a["max"]["y"]),
        max(a["min"]["z"] - b["max"]["z"], b["min"]["z"] - a["max"]["z"]),
    )

for k in kit:
    ds = sorted(((gap(k, l), l["label"]) for l in live), key=lambda t: t[0])
    print(f"\n{k['label']}  loc=({k['loc']['x']},{k['loc']['y']},{k['loc']['z']}) rot=({k['rot']['pitch']:.0f},{k['rot']['yaw']:.0f},{k['rot']['roll']:.0f})")
    for d, lbl in ds[:3]:
        print(f"   gap={d:7.1f} см  {lbl}")
