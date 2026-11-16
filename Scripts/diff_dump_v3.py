# -*- coding: utf-8 -*-
"""Сверка дампа после сети v3 с базовым дампом 2026-11-15 (утро).

Ожидание: изменились только акторы ArtPipes/CeilingNet (72 удалено, 86 добавлено)
и удалены пробы CALIB_*. Всё остальное — без изменений (позиция/вращение/масштаб).
"""
import json
from pathlib import Path

BASE = Path(r"E:\Games-with-AI\Renova 5.8\Scripts")
old = {a["name"]: a for a in json.loads((BASE / "level_dump_full_2026-11-15.json").read_text(encoding="utf-8"))["actors"]}
new = {a["name"]: a for a in json.loads((BASE / "level_dump_full_2026-11-15_after_network_v3.json").read_text(encoding="utf-8"))["actors"]}

removed = sorted(set(old) - set(new))
added = sorted(set(new) - set(old))
changed = []
for n in sorted(set(old) & set(new)):
    o, w = old[n], new[n]
    for k in ("loc", "rot", "scale", "folder", "label", "class"):
        if o.get(k) != w.get(k):
            changed.append((n, k, o.get(k), w.get(k)))
            break

print(f"было {len(old)}, стало {len(new)}")
print(f"удалено: {len(removed)}, добавлено: {len(added)}, изменено: {len(changed)}")
print("\n--- удалено (не CALIB, не CeilingNet):")
for n in removed:
    a = old[n]
    if not (n.startswith("CALIB_") or a["folder"].startswith("ArtPipes/CeilingNet")):
        print(" ", n, a["folder"])
print("\n--- добавлено (не CeilingNet):")
for n in added:
    a = new[n]
    if not a["folder"].startswith("ArtPipes/CeilingNet"):
        print(" ", n, a["folder"])
print("\n--- изменено:")
for n, k, ov, nv in changed[:30]:
    print(" ", n, k, ov, "->", nv)
