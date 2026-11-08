import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
before = json.loads((ROOT / "level_dump_before_user_edits.json").read_text(encoding="utf-8"))
after = json.loads((ROOT / "level_dump_after_user_edits.json").read_text(encoding="utf-8"))
b = {a["label"]: a for a in before}
a = {a["label"]: a for a in after}

removed = sorted(set(b) - set(a))
added = sorted(set(a) - set(b))
common = sorted(set(b) & set(a))
moved = []
folder_changed = []
class_changed = []
for label in common:
    old, new = b[label], a[label]
    distance = math.dist(old["loc"], new["loc"])
    if distance >= 0.5:
        moved.append({"label": label, "from": old["loc"], "to": new["loc"], "distance_cm": round(distance, 2), "folder": new["folder"]})
    if old["folder"] != new["folder"]:
        folder_changed.append({"label": label, "from": old["folder"], "to": new["folder"]})
    if old["class"] != new["class"]:
        class_changed.append({"label": label, "from": old["class"], "to": new["class"]})
moved.sort(key=lambda item: -item["distance_cm"])

def room_of(item):
    match = re.match(r"К(\d+)_", item["label"])
    if match:
        return f"R{int(match.group(1)):02d}"
    match = re.search(r"(?:Room_|R)(\d+)", item["folder"], re.I)
    if match:
        return f"R{int(match.group(1)):02d}"
    match = re.search(r"_R(\d+)_", item["label"], re.I)
    if match:
        return f"R{int(match.group(1)):02d}"
    return item["folder"].split("/")[0] or "None"

def grouped(labels, source):
    groups = defaultdict(list)
    for label in labels:
        groups[room_of(source[label])].append(label)
    return {room: sorted(names) for room, names in sorted(groups.items())}

result = {
    "counts": {"before": len(before), "after": len(after), "removed": len(removed), "added": len(added), "moved": len(moved), "folder_changed": len(folder_changed), "class_changed": len(class_changed)},
    "removed_by_room": grouped(removed, b),
    "added_by_room": grouped(added, a),
    "moved": moved,
    "moved_by_room": dict(Counter(room_of(a[item["label"]]) for item in moved)),
    "folder_changed": folder_changed,
    "class_changed": class_changed,
    "folder_counts_before": dict(Counter(x["folder"].split("/")[0] for x in before)),
    "folder_counts_after": dict(Counter(x["folder"].split("/")[0] for x in after)),
}
(ROOT / "user_edits_diff.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

print("COUNTS", result["counts"])
print("FOLDERS BEFORE", result["folder_counts_before"])
print("FOLDERS AFTER", result["folder_counts_after"])
for title, groups in (("REMOVED", result["removed_by_room"]), ("ADDED", result["added_by_room"])):
    print(f"\n{title}")
    for room, names in groups.items():
        print(f"{room}: {len(names)}")
        print("  " + ", ".join(names))
print("\nMOVED BY ROOM", result["moved_by_room"])
print("\nMOVED OBJECTS")
for item in moved:
    print(f"{item['label']}: {item['from']} -> {item['to']} ({item['distance_cm']} cm)")
print("\nFOLDER CHANGED", folder_changed)
print("CLASS CHANGED", class_changed)
