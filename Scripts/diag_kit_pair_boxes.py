# -*- coding: utf-8 -*-
"""Детали bbox пар потолочные-уголки x потолочные трубы."""
import json

def load_bounds(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    out = []
    for a in data:
        try:
            out.append({"label": a["label"], "min": a["min"], "max": a["max"]})
        except Exception:
            pass
    return out

kit = json.load(open("Scripts/diag_kit_actors.json", encoding='utf-8'))
live = []
for p in ("Scripts/diag_pipes_live_bounds.json", "Scripts/diag_ktubes_live.json"):
    live += load_bounds(p)
by_label = {}
for l in live:
    by_label.setdefault(l["label"], []).append(l)

def show(lbl):
    for a in by_label.get(lbl, []):
        mn, mx = a["min"], a["max"]
        print(f"  {lbl}: x[{mn['x']:.0f},{mx['x']:.0f}] y[{mn['y']:.0f},{mx['y']:.0f}] z[{mn['z']:.0f},{mx['z']:.0f}]")

pairs = [
    ("pipe04  (1901,5785) rot(0,0,90)", ["АМ_Потолок_Труба_LevelBorder46", "АМ_Потолок_Труба_LevelBorder53"]),
    ("pipe5   (3962,5745) rot(0,-90,90)", ["АМ_Потолок_Труба_LevelBorder51", "АМ_Потолок_Труба_LevelBorder50"]),
    ("pipe03  (3238,5768) rot(0,0,0)", ["АМ_Потолок_Труба_LevelBorder51", "АМ_Потолок_Труба_LevelBorder53"]),
    ("pipe6   (3962,5144) rot(0,90,-90)", ["АМ_Потолок_Труба_LevelBorder50", "АМ_Потолок_Труба_LevelBorder52"]),
    ("pipe05  (3354,5125) rot(0,-90,90) x2", ["АМ_Потолок_Труба_LevelBorder55", "АМ_Потолок_Труба_LevelBorder52"]),
    ("pipe8   (3962,5105) rot(0,-90,90)", ["АМ_Потолок_Труба_LevelBorder39", "АМ_Потолок_Труба_LevelBorder55"]),
    ("pipe7   (1901,4347) rot(0,0,90)", ["АМ_Потолок_Труба_LevelBorder48", "АМ_Потолок_Труба_LevelBorder78"]),
    ("pipe4   (3286,3796) rot(0,-90,-180)", ["АМ_Потолок_Труба_LevelBorder77", "АМ_Потолок_Труба_LevelBorder76"]),
    ("pipe9   (1942,3983) rot(0,180,90)", ["АМ_Потолок_Труба_LevelBorder78", "АМ_Потолок_Труба_LevelBorder74"]),
    ("pipe10  (1561,3942) rot(0,0,90)", ["АМ_Потолок_Труба_LevelBorder74", "АМ_Потолок_Труба_LevelBorder79"]),
]
for title, labels in pairs:
    print("\n== " + title)
    for lbl in labels:
        show(lbl)
