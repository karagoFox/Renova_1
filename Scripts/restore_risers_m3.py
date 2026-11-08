# Восстановление 16 стояков клапанов (Н_Стояк), случайно удалённых очисткой труб.
# R11: решётка 4x3 (diam 0.3, h 2.0, z+60). R16: 4 стояка у восточной стены (0.35, 2.4).
import unreal
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus3_v3.json"), encoding="utf-8") as f:
    L = json.load(f)
Z0 = L["z0"]
PX = L["scale_m_per_px"] * 100.0
LP = L["lift"]["plan_px"]
LW = L["lift"]["world"]
WX = lambda px: (px - LP[0]) * PX + LW[0]
WY = lambda py: (py - LP[1]) * PX + LW[1]
ROOMS = {r["name"]: r for r in L["rooms"]}
cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
n = 0


def frac(name, fx, fy):
    r = ROOMS[name]
    return WX(r["x0"] + (r["x1"] - r["x0"]) * fx), WY(r["y0"] + (r["y1"] - r["y0"]) * fy)


def restore(room, x, y, diam, h):
    global n
    n += 1
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        cyl, unreal.Vector(x, y, Z0 + ROOMS[room]["dz"] + 60))
    actor.set_actor_scale3d(unreal.Vector(diam, diam, h))
    actor.set_actor_label(f"Н_Стояк_{n:02d}")
    actor.set_folder_path(f"System_M3/{room}")


unreal.EditorLevelLibrary.load_level(L["level"])
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing = sum(1 for a in sub.get_all_level_actors() if a.get_actor_label().startswith("Н_Стояк_")
               and not a.get_actor_label().startswith("Н_Стояк_марш"))
unreal.log(f"Risers before restore: {existing}")
if existing < 16:
    for row in range(3):
        for col in range(4):
            x, y = frac("Room_11", 0.2 + 0.2 * col, 0.25 + 0.25 * row)
            restore("Room_11", x, y, 0.3, 2.0)
    for i in range(4):
        x, y = frac("Room_16", 0.9, 0.2 + 0.2 * i)
        restore("Room_16", x, y, 0.35, 2.4)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log(f"Risers restored: {n}")
