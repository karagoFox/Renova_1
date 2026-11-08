import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
actors = json.loads((ROOT / "level_dump_after_user_edits.json").read_text(encoding="utf-8"))
items = []
for actor in actors:
    x, y, z = actor["loc"]
    if -800 <= x <= 1100 and 1250 <= y <= 2950:
        root = actor["folder"].split("/")[0]
        if root in {"Structures", "Blockout", "Details", "System", "Lighting", "None"}:
            items.append(actor)
items.sort(key=lambda a: (a["folder"], a["label"]))
print(f"R1 area actors: {len(items)}")
for actor in items:
    x, y, z = actor["loc"]
    print(f"{actor['folder']:24} {actor['label']:38} loc=({x:7.1f},{y:7.1f},{z:6.1f}) rot={actor['rot']} scale={actor['scale']} mesh={actor.get('mesh')}")
