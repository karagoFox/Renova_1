# Дополнительные трубы этажа -3: вертикальность и проходимые маршруты.
# НЕ пересоздаёт этаж: удаляет только свои объекты (метки Н_Магистраль/Стояк/Отвод).
# Горизонтальные магистрали ярусами вдоль стен: 0.5/1.1/1.7/2.3/2.9 м,
# верхняя труба - проходимая (крупный диаметр), ярусы - ступени подъёма.
import unreal
import json
import os
import math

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
Z = lambda room: Z0 + ROOMS[room]["dz"]

cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
counters = {}
stats = {"main": 0, "riser": 0, "elbow": 0}


def spawn(asset, x, y, z, sx, sy, sz, folder, label, rot=(0, 0, 0)):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(x, y, z),
        unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    if not actor:
        unreal.log_error(f"Spawn failed: {label}")
        return None
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
    actor.set_folder_path(folder)
    return actor


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        lab = actor.get_actor_label()
        if lab.startswith(("Н_Магистраль_", "Н_Стояк_марш_", "Н_Отвод_марш_")):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M3 pipes cleanup: removed {removed}")


def rect(name):
    r = ROOMS[name]
    return r["x0"], r["y0"], r["x1"], r["y1"]


def main_pipe(room, p0, p1, z, diameter, label="Н_Магистраль"):
    cx, cy = WX((p0[0] + p1[0]) / 2), WY((p0[1] + p1[1]) / 2)
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * PX
    horiz = abs(p1[1] - p0[1]) < 0.6
    # труба лежит с pitch (ось Y) = 90; yaw 0 - вдоль X, yaw 90 - вдоль Y (см. AGENTS.md §11)
    spawn(cyl, cx, cy, Z(room) + z * 100.0, diameter, diameter, ln / 100.0,
          f"System_M3/{room}", label, rot=(90, 0, 0) if horiz else (90, 90, 0))
    stats["main"] += 1


def riser(room, px, py, z_top, diameter=0.8):
    spawn(cyl, WX(px), WY(py), Z(room) + z_top * 50.0, diameter, diameter, z_top,
          f"System_M3/{room}", "Н_Стояк_марш")
    stats["riser"] += 1


def elbow(room, px, py, z, diameter=0.8):
    spawn(sph, WX(px), WY(py), Z(room) + z * 100.0, diameter, diameter, diameter,
          f"System_M3/{room}", "Н_Отвод_марш")
    stats["elbow"] += 1


# конфигурация: комната -> список стен (n/s/w/e) с ярусными магистралями.
# ярусы (высота м, диаметр м): подъём ступенчато, верхняя - проходимая трасса.
LEVELS = [(0.5, 1.2), (1.1, 1.2), (1.7, 1.4), (2.3, 1.6), (3.3, 0.8)]
ROUTES = {
    "Room_03": ["w", "s"],        # насосная А: два маршрута
    "Room_04": ["s", "e"],        # насосная В
    "Room_12": ["s", "e"],        # теплообменный узел
    "Room_16": ["e", "n"],        # сливной тоннель
    "Room_11": ["w", "n"],        # узел клапанов
    "Room_08": ["n"],             # фильтрационная 1
    "Room_09": ["n"],             # фильтрационная 2 (сухая)
    "Room_07": ["w", "e"],        # вдоль канала
    "Room_02": ["w", "e"],        # распределительный коридор
    "Room_13": ["n"],             # компрессорная
    "Room_06": ["s"],             # резервуар реагентов
}

def place_routes():
    for room, sides in ROUTES.items():
        x0, y0, x1, y1 = rect(room)
        inset = 14  # px от стены (труба прижата к стене, не в проходе)
        for side in sides:
            if side == "n":
                p0, p1 = (x0 + inset, y0 + inset), (x1 - inset, y0 + inset)
            elif side == "s":
                p0, p1 = (x0 + inset, y1 - inset), (x1 - inset, y1 - inset)
            elif side == "w":
                p0, p1 = (x0 + inset, y0 + inset), (x0 + inset, y1 - inset)
            else:
                p0, p1 = (x1 - inset, y0 + inset), (x1 - inset, y1 - inset)
            for z, diam in LEVELS:
                main_pipe(room, p0, p1, z, diam)
            # стояки на концах маршрута + отводы на каждом ярусе
            for end in (p0, p1):
                riser(room, end[0], end[1], LEVELS[-1][0], 0.8)
                for z, _ in LEVELS:
                    elbow(room, end[0], end[1], z, 0.7)


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    place_routes()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M3 pipes placed: {stats}")


main()
