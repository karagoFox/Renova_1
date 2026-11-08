import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "user_edits_transforms.json").read_text(encoding="utf-8"))


def group(label, folder):
    match = re.match(r"К(\d+)_", label)
    if match:
        return f"R{int(match.group(1)):02d}"
    if label.startswith("Потолок_"):
        return "Потолочные линии"
    if folder.startswith("Structures"):
        return "Структуры"
    if label.startswith("Магистраль") or label.startswith("Кор_"):
        return "Коридоры и магистрали"
    return folder.split("/")[0]


for kind in ("scale_changed", "rot_changed"):
    items = data[kind]
    print("\n", kind, len(items))
    print(Counter(group(x["label"], x["folder"]) for x in items))
    print("NON-CEILING:")
    for item in items:
        if not item["label"].startswith("Потолок_"):
            print(item)

current = {x["label"]: x for x in json.loads((ROOT / "level_dump_after_user_edits.json").read_text(encoding="utf-8"))}
print("\nADDED STRUCTURES/LIGHTS")
for label in ("Cube41", "LevelBorder73", "Stairs2", "К02_Свет2", "К06_Свет2", "К06_Свет3", "К11_Свет2"):
    print(current.get(label))
