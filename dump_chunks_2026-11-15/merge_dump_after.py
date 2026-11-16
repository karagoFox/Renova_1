# -*- coding: utf-8 -*-
"""Сливает чанки дампа в Scripts/level_dump_full_2026-11-15.json и сверяет счётчики."""
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).parent
OUT = BASE / "out_after"
TARGET = Path(r"E:\Games-with-AI\Renova 5.8\Scripts\level_dump_full_2026-11-15_after_pipes_fix.json")

EXPECTED = {
    "Art": 60, "ArtPipes": 199, "Blockout": 139, "Blockout_M2": 84, "Blockout_M3": 120,
    "Details": 63, "Details_M2": 270, "Details_M3": 34, "Growth": 385, "Growth_M2": 281,
    "Growth_M3": 761, "Lighting": 22, "Lighting_M2": 108, "Lighting_M3": 67, "Quest": 4,
    "Structures": 103, "Structures_M2": 89, "Structures_M3": 75, "System": 199,
    "System_M2": 253, "System_M3": 490,
}

def top_folder(fp):
    if fp == "(root)":
        return fp
    return fp.split("/")[0]

def main():
    chunks = {}
    missing = []
    for f in sorted(OUT.glob("C*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            chunks[d["chunk"]] = d
        except Exception as e:
            print(f"[BAD] {f.name}: {e}")
    expected_chunks = {f"C{i:02d}" for i in range(1, 40)}
    missing = sorted(expected_chunks - set(chunks))
    if missing:
        print(f"[MISSING CHUNKS] {missing}")

    actors = []
    for name in sorted(chunks):
        actors.extend(chunks[name]["actors"])

    # дедупликация по системному имени (уникально на уровень)
    seen = {}
    dupes = 0
    for a in actors:
        key = a.get("name") or (a["folder"], a["label"])
        if key in seen:
            dupes += 1
            continue
        seen[key] = a
    unique = list(seen.values())

    counts = Counter(top_folder(a["folder"]) for a in unique)
    print(f"всего записей: {len(actors)}, уникальных: {len(unique)}, дублей: {dupes}")
    print(f"{'группа':<15} {'ожид.':>6} {'снято':>6}")
    ok = True
    for g, exp in EXPECTED.items():
        got = counts.get(g, 0)
        mark = "" if got == exp else "  <-- РАСХОЖДЕНИЕ"
        if got != exp:
            ok = False
        print(f"{g:<15} {exp:>6} {got:>6}{mark}")
    print(f"{'(root)':<15} {'?':>6} {counts.get('(root)', 0):>6}")
    total_expected = sum(EXPECTED.values())
    print(f"итого в папках: {total_expected} (ожид.) vs {sum(counts[g] for g in EXPECTED)} (снято)")
    print(f"итого с корнем: {len(unique)} (find_actors давал 3878)")

    if "--write" not in sys.argv:
        print("\n(без --write файл не записан)")
        return

    unique.sort(key=lambda a: (a["folder"], a["label"]))
    dump = {
        "meta": {
            "date": "2026-11-15",
            "level": "/Game/TFPMovement/Demo/Levels/L_Default_DevMap",
            "total_actors": len(unique),
            "fields": "name (уникально на уровень), label, class, class_path, folder, loc[x,y,z](cm), rot[pitch,yaw,roll](deg), scale(xYZ, m)",
            "note": "масштаб в метрах-множителях, координаты в см; ключ сверки — name",
        },
        "actors": unique,
    }
    TARGET.write_text(json.dumps(dump, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nзаписано: {TARGET} ({TARGET.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
