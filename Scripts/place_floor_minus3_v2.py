# Блокаут этажа -3 по layouts/floor_minus3_v2.json (референс v2, ~61x68 м).
# Стены: объединение коллинеарных сегментов -> без дублей и нахлёстов.
# Двери: вырезаются из объединённых линий, каждая ставится один раз.
# Масштаб: кубы задаются в см (делим на 100 -> базовый куб 1 м), цилиндры/сферы в м.
# Все объекты в папках *_M3, префикс Н_. Перезапуск: сначала чистит *_M3.
import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(SCRIPT_DIR, "layouts", "floor_minus3_v2.json")
MAT_GRID = "/Game/TFPMovement/Demo/EpicContent/LevelPrototyping/Materials/MI_PrototypeGrid_Dark"
MAT_WATER = "/Game/WaterMaterials/Materials/M_PondScum"

with open(LAYOUT, "r", encoding="utf-8") as f:
    L = json.load(f)

Z0 = L["z0"]              # 600 см
H = L["wall_h"]           # 400 см
T = L["wall_t"]           # 0.35 м
PX = L["scale_m_per_px"] * 100.0   # см на пиксель плана
LP = L["lift"]["plan_px"]
LW = L["lift"]["world"]
WX = lambda px: (px - LP[0]) * PX + LW[0]
WY = lambda py: (py - LP[1]) * PX + LW[1]
DOOR_HALF_PX = 1.0 / L["scale_m_per_px"]   # половина 2-метрового проёма в px

cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_grid = unreal.EditorAssetLibrary.load_asset(MAT_GRID)
mat_water = unreal.EditorAssetLibrary.load_asset(MAT_WATER)

counters = {}
stats = {"floor": 0, "ceil": 0, "wall": 0, "door": 0, "water": 0,
         "pump": 0, "tank": 0, "filter": 0, "pipe": 0, "props": 0, "stairs": 0}
ROOMS = {r["name"]: r for r in L["rooms"]}


def spawn(asset, x, y, z, sx, sy, sz, folder, label, mat=None, rot=(0, 0, 0)):
    # rot = (pitch, yaw, roll) - передаём ТОЛЬКО ключами: позиционный порядок
    # конструктора unreal.Rotator - (roll, pitch, yaw) (проверено пробой 11.11)!
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        asset, unreal.Vector(x, y, z),
        unreal.Rotator(pitch=rot[0], yaw=rot[1], roll=rot[2]))
    if not actor:
        unreal.log_error(f"Spawn failed: {label}")
        return None
    if asset == cube:
        sx, sy, sz = sx / 100.0, sy / 100.0, sz / 100.0
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
    actor.set_folder_path(folder)
    if mat:
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, mat)
    return actor


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        f = str(actor.get_folder_path())
        if f.endswith("_M3") or "_M3/" in f:
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M3 cleanup: removed {removed}")


def rect(name):
    r = ROOMS[name]
    return r["x0"], r["y0"], r["x1"], r["y1"]


def frac(name, fx, fy):
    """Точка внутри комнаты по долям (0..1) -> мировые см."""
    x0, y0, x1, y1 = rect(name)
    return WX(x0 + (x1 - x0) * fx), WY(y0 + (y1 - y0) * fy)


def size_m(name):
    x0, y0, x1, y1 = rect(name)
    return (x1 - x0) * PX / 100.0, (y1 - y0) * PX / 100.0


def place_floors_ceilings():
    for name, r in ROOMS.items():
        cx, cy = WX((r["x0"] + r["x1"]) / 2), WY((r["y0"] + r["y1"]) / 2)
        w, d = (r["x1"] - r["x0"]) * PX, (r["y1"] - r["y0"]) * PX
        spawn(cube, cx, cy, Z0 - 5, w, d, 10, "Structures_M3", f"Н_{name}_Пол", mat_grid)
        spawn(cube, cx, cy, Z0 + H + 5, w, d, 10, "Structures_M3", f"Н_{name}_Потолок", mat_grid)
        stats["floor"] += 1
        stats["ceil"] += 1


def union_intervals(intervals):
    """Слияние пересекающихся/соприкасающихся отрезков."""
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 0.6:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def place_walls():
    lines = {}  # (axis, fixed) -> интервалы
    for r in L["rooms"]:
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        edges = [("h", y0, x0, x1), ("h", y1, x0, x1),
                 ("v", x0, y0, y1), ("v", x1, y0, y1)]
        for axis, fixed, lo, hi in edges:
            lines.setdefault((axis, round(fixed, 1)), []).append((lo, hi))
    doors_by_line = {}
    for d in L["doors"]:
        doors_by_line.setdefault((d["axis"], round(d["fixed"], 1)), []).append(d)
    for (axis, fixed), intervals in lines.items():
        merged = union_intervals(intervals)
        cuts = sorted(doors_by_line.get((axis, fixed), []), key=lambda d: d["pos"])
        cur_segments = [tuple(s) for s in merged]
        for d in cuts:
            p = d["pos"]
            new_segments = []
            placed = False
            for lo, hi in cur_segments:
                if lo - 0.6 <= p <= hi + 0.6 and not placed:
                    placed = True
                    if p - DOOR_HALF_PX - lo > 4:
                        new_segments.append((lo, p - DOOR_HALF_PX))
                    if hi - (p + DOOR_HALF_PX) > 4:
                        new_segments.append((p + DOOR_HALF_PX, hi))
                    # дверь: наличники + перемычка (один раз)
                    for sgn in (-1, 1):
                        jp = p + sgn * DOOR_HALF_PX
                        jx, jy = (WX(jp), WY(fixed)) if axis == "h" else (WX(fixed), WY(jp))
                        jsx, jsy = (25, T * 100) if axis == "h" else (T * 100, 25)
                        spawn(cube, jx, jy, Z0 + 110, jsx, jsy, 220,
                              "Blockout_M3/Doors", f"Н_Дверь_{d['a']}_{d['b']}_наличник")
                    cx, cy = (WX(p), WY(fixed)) if axis == "h" else (WX(fixed), WY(p))
                    lw = 2 * DOOR_HALF_PX * PX + 25
                    spawn(cube, cx, cy, Z0 + 232, lw if axis == "h" else T * 100,
                          T * 100 if axis == "h" else lw, 25,
                          "Blockout_M3/Doors", f"Н_Дверь_{d['a']}_{d['b']}_перемычка")
                    stats["door"] += 1
                else:
                    new_segments.append((lo, hi))
            cur_segments = new_segments
        for lo, hi in cur_segments:
            ln = (hi - lo) * PX
            if ln < 30:
                continue
            mid = (lo + hi) / 2
            cx, cy = (WX(mid), WY(fixed)) if axis == "h" else (WX(fixed), WY(mid))
            spawn(cube, cx, cy, Z0 + H / 2,
                  ln if axis == "h" else T * 100, T * 100 if axis == "h" else ln, H,
                  "Structures_M3", "Н_Стена")
            stats["wall"] += 1


def pipe_run(room, p0, p1, z, diameter):
    """Горизонтальная труба между точками плана (px). z - см от пола."""
    cx, cy = WX((p0[0] + p1[0]) / 2), WY((p0[1] + p1[1]) / 2)
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * PX
    horiz = abs(p1[1] - p0[1]) < 0.6
    # труба лежит с pitch (ось Y) = 90; направление - yaw: 0 вдоль X, 90 вдоль Y (см. AGENTS.md §11)
    spawn(cyl, cx, cy, Z0 + z, diameter, diameter, ln / 100.0,
          f"System_M3/{room}", "Н_Труба", rot=(90, 0, 0) if horiz else (90, 90, 0))
    stats["pipe"] += 1


def place_water():
    for w in L["water"]:
        room = w["room"]
        cx, cy = WX((w["x0"] + w["x1"]) / 2), WY((w["y0"] + w["y1"]) / 2)
        sx, sy = (w["x1"] - w["x0"]) * PX, (w["y1"] - w["y0"]) * PX
        spawn(cube, cx, cy, Z0 + w["depth"] * 100, sx, sy, 8,
              "Details_M3/" + room, "Н_Вода", mat_water)
        stats["water"] += 1
        if room == "Room_05":
            rim = 130
            for (ax0, ay0, ax1, ay1) in [(w["x0"], w["y0"], w["x1"], w["y0"]),
                                         (w["x0"], w["y1"], w["x1"], w["y1"]),
                                         (w["x0"], w["y0"], w["x0"], w["y1"]),
                                         (w["x1"], w["y0"], w["x1"], w["y1"])]:
                cx, cy = WX((ax0 + ax1) / 2), WY((ay0 + ay1) / 2)
                ln = max(ax1 - ax0, ay1 - ay0) * PX
                horiz = ay0 == ay1
                spawn(cube, cx, cy, Z0 + rim / 2, ln if horiz else 20,
                      20 if horiz else ln, rim, "Details_M3/Room_05", "Н_Резервуар_борт")
            for i in range(6):
                px = w["x0"] + (w["x1"] - w["x0"]) * (0.1 + 0.8 * i / 5)
                spawn(cyl, WX(px), cy, Z0 + 60, 0.8, 0.8, 2.4,
                      "Details_M3/Room_05", "Н_Резервуар_колонна")


def pump_group(room, fx, fy, big=False):
    s = 1.4 if big else 1.0
    x, y = frac(room, fx, fy)
    f = f"System_M3/{room}"
    spawn(cube, x, y, Z0 + 10 * s, 120 * s, 90 * s, 20, f, "Н_Насос_фундамент")
    spawn(cube, x, y, Z0 + 45 * s, 80 * s, 60 * s, 70 * s, f, "Н_Насос_корпус")
    spawn(cyl, x, y, Z0 + 115 * s, 0.55 * s, 0.55 * s, 1.4 * s, f, "Н_Насос_цилиндр")
    off = 1.6 * s / L["scale_m_per_px"]  # смещение в px
    spawn(cyl, x - 160 * s, y, Z0 + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_подача", rot=(90, 0, 0))
    spawn(cyl, x + 160 * s, y, Z0 + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "Н_Насос_отвод", rot=(90, 0, 0))
    spawn(sph, x + 310 * s, y, Z0 + 45 * s, 0.5 * s, 0.5 * s, 0.5 * s, f, "Н_Задвижка")
    stats["pump"] += 1


def place_equipment():
    # R3 насосный зал А: 3 насоса рядом + коллектор
    for fx in (0.25, 0.5, 0.75):
        pump_group("Room_03", fx, 0.45)
    x0, y0, x1, y1 = rect("Room_03")
    pipe_run("Room_03", (x0 + 20, y1 - 45), (x1 - 20, y1 - 45), 40, 1.4)
    for fx in (0.25, 0.5, 0.75):
        px = x0 + (x1 - x0) * fx
        pipe_run("Room_03", (px, y1 - 45), (px, y0 + (y1 - y0) * 0.55), 40, 0.6)
    # R4 насосный зал В: 2 крупных насоса + центральная машина
    for fx in (0.3, 0.7):
        pump_group("Room_04", fx, 0.4, big=True)
    mx, my = frac("Room_04", 0.5, 0.72)
    spawn(cube, mx, my, Z0 + 60, 150, 120, 120, "System_M3/Room_04", "Н_Машина_центральная")
    spawn(cyl, mx, my, Z0 + 150, 1.2, 1.2, 1.6, "System_M3/Room_04", "Н_Машина_барабан")
    x0, y0, x1, y1 = rect("Room_04")
    pipe_run("Room_04", (x0 + 20, y1 - 40), (x1 - 20, y1 - 40), 50, 2.0)
    for fx in (0.3, 0.7):
        px = x0 + (x1 - x0) * fx
        pipe_run("Room_04", (px, y1 - 40), (px, y0 + (y1 - y0) * 0.5), 50, 0.8)
    # R6 цистерна реагентов на седлах
    x0, y0, x1, y1 = rect("Room_06")
    cx, cy = frac("Room_06", 0.5, 0.5)
    length_m = (x1 - x0) * 0.7 * PX / 100.0
    spawn(cyl, cx, cy, Z0 + 70, 2.2, 2.2, length_m, "Details_M3/Room_06", "Н_Цистерна_реагентов", rot=(90, 0, 0))
    for fx in (0.25, 0.75):
        sx_, sy_ = frac("Room_06", fx, 0.5)
        spawn(cube, sx_, sy_, Z0 + 25, 60, 120, 50, "Details_M3/Room_06", "Н_Седло")
    pipe_run("Room_06", ((x0 + x1) / 2, (y0 + y1) / 2), ((x0 + x1) / 2, y0 + 25), 30, 0.5)
    stats["tank"] += 1
    # R8/R9 фильтры с коллекторами
    for room, n in [("Room_08", 3), ("Room_09", 4)]:
        x0, y0, x1, y1 = rect(room)
        for i in range(n):
            fx = 0.15 + 0.7 * i / (n - 1)
            fx_, fy_ = frac(room, fx, 0.5)
            spawn(cyl, fx_, fy_, Z0 + 90, 1.1, 1.1, 3.6, f"System_M3/{room}", "Н_Фильтр")
            px = x0 + (x1 - x0) * fx
            pipe_run(room, (px, y0 + (y1 - y0) * 0.5), (px, y0 + 30), 130, 0.35)
            stats["filter"] += 1
        pipe_run(room, (x0 + 20, y0 + 30), (x1 - 20, y0 + 30), 130, 0.7)
    # R10 кольцо перил + центральная колонна + радиальные трубы
    cx, cy = frac("Room_10", 0.5, 0.5)
    w_m, d_m = size_m("Room_10")
    r_m = min(w_m, d_m) * 0.32
    r_px = r_m / L["scale_m_per_px"]
    x0, y0 = rect("Room_10")[0], rect("Room_10")[1]
    pcx = (rect("Room_10")[0] + rect("Room_10")[2]) / 2
    pcy = (rect("Room_10")[1] + rect("Room_10")[3]) / 2
    for i in range(12):
        a = 6.283 * i / 12
        px, py = pcx + r_px * math.cos(a), pcy + r_px * math.sin(a)
        spawn(cube, WX(px), WY(py), Z0 + 55, 8, 8, 110, "System_M3/Room_10", "Н_Перила_стойка")
    for i in range(12):
        a = 6.283 * (i + 0.5) / 12
        px, py = pcx + r_px * math.cos(a), pcy + r_px * math.sin(a)
        seg = 2 * r_m * math.sin(3.1416 / 12) * 100
        spawn(cube, WX(px), WY(py), Z0 + 105, seg, 6, 8, "System_M3/Room_10", "Н_Перила_поручень",
              rot=(0, 0, -math.degrees(a)))
    spawn(cyl, cx, cy, Z0 + 100, 1.5, 1.5, 4.0, "System_M3/Room_10", "Н_Центральная_колонна")
    for a in (0, 90, 180, 270):
        rad = math.radians(a)
        pipe_run("Room_10", (pcx, pcy), (pcx + r_px * 1.2 * math.cos(rad), pcy + r_px * 1.2 * math.sin(rad)), 15, 1.0)
    # R11 задвижки на северной стене
    x0, y0, x1, y1 = rect("Room_11")
    for i in range(4):
        vx, vy = frac("Room_11", 0.2 + 0.2 * i, 0.06)
        spawn(sph, vx, vy, Z0 + 120, 0.5, 0.5, 0.5, "System_M3/Room_11", "Н_Вентиль")
        spawn(cyl, vx, vy, Z0 + 60, 0.3, 0.3, 2.0, "System_M3/Room_11", "Н_Стояк")
    pipe_run("Room_11", (x0 + 20, y0 + 12), (x1 - 20, y0 + 12), 120, 0.5)
    # R13 компрессорная: стол, лавки, шкафы
    tx, ty = frac("Room_13", 0.5, 0.55)
    spawn(cube, tx, ty, Z0 + 45, 160, 90, 8, "Details_M3/Room_13", "Н_Стол")
    bx1, by1 = frac("Room_13", 0.5, 0.38)
    bx2, by2 = frac("Room_13", 0.5, 0.72)
    spawn(cube, bx1, by1, Z0 + 25, 160, 30, 40, "Details_M3/Room_13", "Н_Лавка")
    spawn(cube, bx2, by2, Z0 + 25, 160, 30, 40, "Details_M3/Room_13", "Н_Лавка")
    for i in range(3):
        wx_, wy_ = frac("Room_13", 0.06, 0.2 + 0.25 * i)
        spawn(cube, wx_, wy_, Z0 + 90, 60, 40, 180, "Details_M3/Room_13", "Н_Шкаф")
    stats["props"] += 6
    # R14 склад: стеллажи + ящики
    for row in range(2):
        for i in range(4):
            sx_, sy_ = frac("Room_14", 0.12 + 0.14 * i, 0.25 + 0.35 * row)
            spawn(cube, sx_, sy_, Z0 + 75, 60, 180, 150, "Details_M3/Room_14", "Н_Стеллаж")
    for i in range(3):
        for j in range(2):
            bx_, by_ = frac("Room_14", 0.78 + 0.07 * i, 0.3 + 0.2 * j)
            spawn(cube, bx_, by_, Z0 + 25, 60, 50, 50, "Details_M3/Room_14", "Н_Ящик")
    stats["props"] += 14
    # R16 трубы вдоль стен + задвижки
    x0, y0, x1, y1 = rect("Room_16")
    pipe_run("Room_16", (x0 + 20, y0 + 25), (x1 - 20, y0 + 25), 60, 1.2)
    pipe_run("Room_16", (x0 + 20, y1 - 25), (x1 - 20, y1 - 25), 60, 1.2)
    for i in range(3):
        vx, vy = frac("Room_16", 0.25 + 0.25 * i, 0.08)
        spawn(sph, vx, vy, Z0 + 60, 0.6, 0.6, 0.6, "System_M3/Room_16", "Н_Задвижка")
    # трубы под потолком вдоль стен коридоров
    for room, side in [("Room_02", "w"), ("Room_07", "n"), ("Corr_09", "n"),
                       ("Corr_12", "e"), ("Corr_1015", "w"), ("Room_15", "w"),
                       ("Room_02T", "n")]:
        x0, y0, x1, y1 = rect(room)
        if side == "w":
            pipe_run(room, (x0 + 10, y0 + 10), (x0 + 10, y1 - 10), 320, 0.35)
        elif side == "e":
            pipe_run(room, (x1 - 10, y0 + 10), (x1 - 10, y1 - 10), 320, 0.35)
        else:
            pipe_run(room, (x0 + 10, y0 + 10), (x1 - 10, y0 + 10), 320, 0.35)


def place_stairs():
    st = L["stairs"]
    room = st["room"]
    x0, y0, x1, y1 = rect(room)
    cx_px = (x0 + x1) / 2
    n = st["steps"]
    rise = st["rise_cm"]
    depth = 0.45  # м
    depth_px = depth / L["scale_m_per_px"]
    # марш с юга на север: нижняя ступень у южной части, подъём на север
    start_py = y1 - 25
    for i in range(n):
        py = start_py - (i + 0.5) * depth_px
        h = rise * (i + 1)
        spawn(cube, WX(cx_px), WY(py), Z0 + h / 2, st["width_m"] * 100, depth * 100, h,
              "Blockout_M3/Room_15", "Н_Лестница_ступень")
        stats["stairs"] += 1
    top_py = start_py - n * depth_px
    spawn(cube, WX(cx_px), WY(top_py - 12), Z0 + rise * n - 5, st["width_m"] * 100, 180, 10,
          "Blockout_M3/Room_15", "Н_Лестница_площадка")


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    place_floors_ceilings()
    place_walls()
    place_water()
    place_equipment()
    place_stairs()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M3 v2 blockout placed: {stats}")


main()
