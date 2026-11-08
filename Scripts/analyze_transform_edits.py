import json
import math
import runpy
import sys
import types
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Vector:
    def __init__(self, *values):
        self.x = values[0]
        self.y = values[1]
        self.z = values[2] if len(values) > 2 else 0.0


class Rotator:
    def __init__(self, *values):
        self.pitch, self.yaw, self.roll = values


class Class:
    def get_name(self):
        return "StaticMeshActor"


class Actor:
    def __init__(self, loc, rot, records):
        self.loc = list(loc)
        self.rot = list(rot)
        self.scale = [1.0, 1.0, 1.0]
        self.label = ""
        self.folder = ""
        self.records = records

    def set_actor_scale3d(self, value):
        self.scale = [value.x, value.y, value.z]

    def get_actor_scale3d(self):
        return Vector(*self.scale)

    def set_actor_label(self, value):
        self.label = value

    def get_actor_label(self):
        return self.label

    def set_folder_path(self, value):
        self.folder = str(value)

    def get_folder_path(self):
        return self.folder

    def get_actor_location(self):
        return Vector(*self.loc)

    def get_actor_rotation(self):
        return Rotator(*self.rot)

    def get_class(self):
        return Class()


class LevelEditor:
    def save_current_level(self):
        pass


class EditorLevelLibrary:
    records = []

    @classmethod
    def load_level(cls, _level):
        pass

    @classmethod
    def spawn_actor_from_object(cls, _asset, loc, rot):
        actor = Actor((loc.x, loc.y, loc.z), (rot.pitch, rot.yaw, rot.roll), cls.records)
        cls.records.append(actor)
        return actor

    @classmethod
    def get_all_level_actors(cls):
        return list(cls.records)

    @classmethod
    def destroy_actor(cls, actor):
        if actor in cls.records:
            cls.records.remove(actor)


class EditorAssetLibrary:
    @staticmethod
    def load_asset(_path):
        return object()


fake = types.ModuleType("unreal")
fake.Vector = Vector
fake.Rotator = Rotator
fake.EditorLevelLibrary = EditorLevelLibrary
fake.EditorAssetLibrary = EditorAssetLibrary
fake.LevelEditorSubsystem = LevelEditor
fake.get_editor_subsystem = lambda _cls: LevelEditor()
fake.log = lambda *_args: None
fake.log_error = lambda *_args: None
fake.log_warning = lambda *_args: None


def run_script(path):
    EditorLevelLibrary.records = []
    old = sys.modules.get("unreal")
    sys.modules["unreal"] = fake
    try:
        runpy.run_path(str(path), run_name="__main__")
    finally:
        if old is None:
            del sys.modules["unreal"]
        else:
            sys.modules["unreal"] = old
    return list(EditorLevelLibrary.records)


def actor_item(actor):
    return {
        "label": actor.label,
        "folder": actor.folder,
        "loc": actor.loc,
        "rot": actor.rot,
        "scale": actor.scale,
    }


def pipe_item(p1, p2, radius, name, folder):
    dx, dy, dz = (p2[i] - p1[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid = [(p1[i] + p2[i]) / 2 for i in range(3)]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    return {"label": name, "folder": folder, "loc": mid, "rot": [0, pitch, yaw], "scale": [radius * 2, radius * 2, length / 100]}


# Исходный блокаут и детали.
rebuild = run_script(ROOT / "rebuild_blockout.py")
expected = {a.label: actor_item(a) for a in rebuild}
for actor in rebuild:
    if any(key in actor.label for key in ("Труба", "Магистраль", "Коллектор")):
        factor = 2.2 if "К10_" in actor.label else 1.5
        actor.scale[0] *= factor
        actor.scale[1] *= factor
        expected[actor.label]["scale"] = list(actor.scale)

# Стены и исходные потолочные линии.
structures = json.loads((ROOT / "structures_dump.json").read_text(encoding="utf-8"))
for item in structures:
    # Старый дамп хранил вращение как Roll, Pitch, Yaw; новый — Pitch, Yaw, Roll.
    normalized = dict(item)
    roll, pitch, yaw = item["rot"]
    normalized["rot"] = [pitch, yaw, roll]
    expected[item["label"]] = normalized
centers = [(100, 2100), (1835, 155), (3065, 185), (4540, 1495), (3565, 1885), (1860, 1625), (4175, 3390), (4465, 4950), (2940, 5145), (2500, 3400), (855, 5330), (195, 3790), (-35, 2580), (-95, 1630)]
cx = sum(p[0] for p in centers) / len(centers)
cy = sum(p[1] for p in centers) / len(centers)
for wall in structures:
    label = wall["label"]
    if not label.startswith("LevelBorder"):
        continue
    x, y, _z = wall["loc"]
    half_len = wall["scale"][0] * 50
    yaw = wall["rot"][2]
    along_x = abs(abs(yaw) - 90) > 45
    if along_x:
        d = (1, 0)
        perp = (0, 1 if cy > y else -1)
    else:
        d = (0, 1)
        perp = (1 if cx > x else -1, 0)
    start = [x - d[0] * half_len, y - d[1] * half_len]
    end = [x + d[0] * half_len, y + d[1] * half_len]
    p1 = [start[0] + perp[0] * 45, start[1] + perp[1] * 45, 450]
    p2 = [end[0] + perp[0] * 45, end[1] + perp[1] * 45, 450]
    c1 = [start[0] + perp[0] * 75, start[1] + perp[1] * 75, 415]
    c2 = [end[0] + perp[0] * 75, end[1] + perp[1] * 75, 415]
    expected[f"Потолок_Труба_{label}"] = pipe_item(p1, p2, 0.2, f"Потолок_Труба_{label}", "Blockout/CeilingLines")
    expected[f"Потолок_Кабель_{label}"] = pipe_item(c1, c2, 0.04, f"Потолок_Кабель_{label}", "Blockout/CeilingLines")

# Системная расстановка.
for actor in run_script(ROOT / "structure_rooms.py"):
    expected[actor.label] = actor_item(actor)

baseline = json.loads((ROOT / "level_dump_before_user_edits.json").read_text(encoding="utf-8"))
current = {a["label"]: a for a in json.loads((ROOT / "level_dump_after_user_edits.json").read_text(encoding="utf-8"))}
validation = []
for old in baseline:
    exp = expected.get(old["label"])
    if exp and math.dist(old["loc"], exp["loc"]) > 1.0:
        validation.append((old["label"], old["loc"], exp["loc"]))

invalid_labels = {item[0] for item in validation}
scale_changed = []
rot_changed = []
for label, new in current.items():
    old = expected.get(label)
    if not old or label in invalid_labels:
        continue
    if any(abs(new["scale"][i] - old["scale"][i]) > 0.001 for i in range(3)):
        scale_changed.append({"label": label, "from": old["scale"], "to": new["scale"], "folder": new["folder"]})
    if any(abs(new["rot"][i] - old["rot"][i]) > 0.1 for i in range(3)):
        rot_changed.append({"label": label, "from": old["rot"], "to": new["rot"], "folder": new["folder"]})

result = {
    "expected_actors": len(expected),
    "validation_location_mismatches": validation,
    "scale_changed": scale_changed,
    "rot_changed": rot_changed,
}
(ROOT / "user_edits_transforms.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("EXPECTED", len(expected), "VALIDATION MISMATCHES", len(validation))
print("SCALE CHANGED", len(scale_changed))
for item in scale_changed:
    print(item)
print("ROT CHANGED", len(rot_changed))
for item in rot_changed:
    print(item)
materials = Counter(mat for actor in current.values() for mat in actor.get("materials", []))
print("MATERIALS", materials)
