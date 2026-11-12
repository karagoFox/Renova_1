# Блокаут этажа -2 (техническое подполье) по layouts/floor_minus2.json.
# Заражение НЕ ставим (указание владельца, 08.11.2026).
# ВНИМАНИЕ: уровень после ручной правки владельца 11.11.2026 - ЭТАЛОН, этот
# скрипт НЕ запускать на нём (глобальная перегенерация запрещена, AGENTS.md §13.5).
# Старые значения ниже - исторические (до правки 11.11): Z0 = 1020 строго над
# потолком -3 (плита 1000..1010); достройка ступеней 900 -> 1020 в шахте R15.
# Актуальное правило перекрытия: пол и потолок смежных этажей - одна плита 0.3 м;
# стены нижнего к нижней грани, верхнего к верхней (см. AGENTS.md §11).
# Кубы в см (делим на 100 при спавне), цилиндры/сферы в м. Папки *_M2, префикс П_.
# Трубы лежат параллельно полу: pitch (ось Y) = 90; yaw 0 - вдоль X, yaw 90 - вдоль Y.
import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LAYOUT = os.path.join(SCRIPT_DIR, "layouts", "floor_minus2.json")
MAT_GRID = "/Game/TFPMovement/Demo/EpicContent/LevelPrototyping/Materials/MI_PrototypeGrid_Dark"
MAT_WATER = "/Game/WaterMaterials/Materials/M_PondScum"

with open(LAYOUT, "r", encoding="utf-8") as f:
    L = json.load(f)

Z0 = L["z0"]
H = L["wall_h"]
T = L["wall_t"]
PX = L["scale_m_per_px"] * 100.0
SP = L["spawn"]["plan_px"]
SW = L["spawn"]["world"]
WX = lambda px: (px - SP[0]) * PX + SW[0]
WY = lambda py: (py - SP[1]) * PX + SW[1]
DOOR_HALF_PX = 1.0 / L["scale_m_per_px"]

cube = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
sph = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Sphere")
mat_grid = unreal.EditorAssetLibrary.load_asset(MAT_GRID)
mat_water = unreal.EditorAssetLibrary.load_asset(MAT_WATER)

counters = {}
stats = {"floor": 0, "ceil": 0, "wall": 0, "door": 0, "water": 0,
         "pump": 0, "tank": 0, "pipe": 0, "props": 0, "stairs": 0, "rail": 0}
ROOMS = {r["name"]: r for r in L["rooms"]}


def Z(room):
    return Z0 + ROOMS[room]["dz"]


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
        if f.endswith("_M2") or "_M2/" in f:
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M2 cleanup: removed {removed}")


def rect(name):
    r = ROOMS[name]
    return r["x0"], r["y0"], r["x1"], r["y1"]


def frac(name, fx, fy):
    x0, y0, x1, y1 = rect(name)
    return WX(x0 + (x1 - x0) * fx), WY(y0 + (y1 - y0) * fy)


def place_floors_ceilings():
    holes_by_room = {}
    for h in L.get("floor_holes", []):
        holes_by_room.setdefault(h["room"], []).append(h)
    for name, r in ROOMS.items():
        holes = holes_by_room.get(name, [])
        zw = Z(name) - 5
        if not holes:
            cx, cy = WX((r["x0"] + r["x1"]) / 2), WY((r["y0"] + r["y1"]) / 2)
            w, d = (r["x1"] - r["x0"]) * PX, (r["y1"] - r["y0"]) * PX
            spawn(cube, cx, cy, zw, w, d, 10, "Structures_M2", f"П_{name}_Пол", mat_grid)
            stats["floor"] += 1
        else:
            # пол собирается из плит вокруг прорезей (шахта лестницы)
            for h in holes:
                slabs = [
                    (r["x0"], r["y0"], h["x0"], r["y1"]),
                    (h["x1"], r["y0"], r["x1"], r["y1"]),
                    (h["x0"], r["y0"], h["x1"], h["y0"]),
                    (h["x0"], h["y1"], h["x1"], r["y1"]),
                ]
                for (sx0, sy0, sx1, sy1) in slabs:
                    if sx1 - sx0 < 2 or sy1 - sy0 < 2:
                        continue
                    cx, cy = WX((sx0 + sx1) / 2), WY((sy0 + sy1) / 2)
                    w, d = (sx1 - sx0) * PX, (sy1 - sy0) * PX
                    spawn(cube, cx, cy, zw, w, d, 10, "Structures_M2",
                          f"П_{name}_Пол", mat_grid)
                    stats["floor"] += 1
        cx, cy = WX((r["x0"] + r["x1"]) / 2), WY((r["y0"] + r["y1"]) / 2)
        w, d = (r["x1"] - r["x0"]) * PX, (r["y1"] - r["y0"]) * PX
        spawn(cube, cx, cy, Z0 + H + 5, w, d, 10, "Structures_M2", f"П_{name}_Потолок", mat_grid)
        stats["ceil"] += 1


def union_intervals(intervals):
    out = []
    for lo, hi in sorted(intervals):
        if out and lo <= out[-1][1] + 0.6:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def place_walls():
    # полы всех комнат заподлицо: стены от нижней грани плиты (-5 см) до потолка.
    # Ни в коем случае не опускать ниже Z0 - 5 - под плитой объём этажа -3.
    wall_bottom = Z0 - 5
    wall_top = Z0 + H
    wall_h = wall_top - wall_bottom
    wall_cz = (wall_bottom + wall_top) / 2
    lines = {}
    for r in L["rooms"]:
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        for axis, fixed, lo, hi in [("h", y0, x0, x1), ("h", y1, x0, x1),
                                    ("v", x0, y0, y1), ("v", x1, y0, y1)]:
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
            zbase = Z0 + max(ROOMS[d["a"]]["dz"], ROOMS[d["b"]]["dz"])
            zlow = Z0 + min(ROOMS[d["a"]]["dz"], ROOMS[d["b"]]["dz"])
            new_segments = []
            placed = False
            for lo, hi in cur_segments:
                if lo - 0.6 <= p <= hi + 0.6 and not placed:
                    placed = True
                    if p - DOOR_HALF_PX - lo > 4:
                        new_segments.append((lo, p - DOOR_HALF_PX))
                    if hi - (p + DOOR_HALF_PX) > 4:
                        new_segments.append((p + DOOR_HALF_PX, hi))
                    if not d.get("open", False):
                        # наличники и перемычка только в закрытых дверях;
                        # проходы коридор/техзона остаются открытыми
                        for sgn in (-1, 1):
                            jp = p + sgn * DOOR_HALF_PX
                            jx, jy = (WX(jp), WY(fixed)) if axis == "h" else (WX(fixed), WY(jp))
                            jsx, jsy = (25, T * 100) if axis == "h" else (T * 100, 25)
                            spawn(cube, jx, jy, zbase + 110, jsx, jsy, 220,
                                  "Blockout_M2/Doors", f"П_Дверь_{d['a']}_{d['b']}_наличник")
                        cx, cy = (WX(p), WY(fixed)) if axis == "h" else (WX(fixed), WY(p))
                        lw = 2 * DOOR_HALF_PX * PX + 25
                        spawn(cube, cx, cy, zbase + 232, lw if axis == "h" else T * 100,
                              T * 100 if axis == "h" else lw, 25,
                              "Blockout_M2/Doors", f"П_Дверь_{d['a']}_{d['b']}_перемычка")
                    # ступени при перепаде высот: со стороны нижнего помещения
                    delta = zbase - zlow
                    if delta > 1:
                        n_steps = max(2, round(delta / 25))
                        rise = delta / n_steps
                        depth_px = 0.45 / L["scale_m_per_px"]
                        low_room = d["a"] if ROOMS[d["a"]]["dz"] < ROOMS[d["b"]]["dz"] else d["b"]
                        lr = ROOMS[low_room]
                        for i in range(n_steps):
                            hgt = delta - rise * i
                            if axis == "h":
                                inward = 1 if (lr["y0"] + lr["y1"]) / 2 > fixed else -1
                                py = fixed + inward * (i + 0.5) * depth_px
                                spawn(cube, WX(p), WY(py), zlow + hgt / 2,
                                      2 * DOOR_HALF_PX * PX, depth_px * PX, hgt,
                                      "Blockout_M2/Doors", "П_Дверь_ступень")
                            else:
                                inward = 1 if (lr["x0"] + lr["x1"]) / 2 > fixed else -1
                                px = fixed + inward * (i + 0.5) * depth_px
                                spawn(cube, WX(px), WY(p), zlow + hgt / 2,
                                      depth_px * PX, 2 * DOOR_HALF_PX * PX, hgt,
                                      "Blockout_M2/Doors", "П_Дверь_ступень")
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
            spawn(cube, cx, cy, wall_cz,
                  ln if axis == "h" else T * 100, T * 100 if axis == "h" else ln, wall_h,
                  "Structures_M2", "П_Стена")
            stats["wall"] += 1


def pipe_run(room, p0, p1, z, diameter):
    cx, cy = WX((p0[0] + p1[0]) / 2), WY((p0[1] + p1[1]) / 2)
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * PX
    horiz = abs(p1[1] - p0[1]) < 0.6
    # труба лежит ТОЛЬКО с pitch (ось Y) = 90; направление - yaw: 0 вдоль X, 90 вдоль Y.
    # rot здесь (pitch, yaw, roll) - см. AGENTS.md §11; дамп хранит (roll, pitch, yaw).
    rot = (90, 0, 0) if horiz else (90, 90, 0)
    spawn(cyl, cx, cy, Z(room) + z, diameter, diameter, ln / 100.0,
          f"System_M2/{room}", "П_Труба", rot=rot)
    stats["pipe"] += 1


def vertical_pipe(room, px, py, z_bottom, z_top, diameter):
    cx, cy = WX(px), WY(py)
    h = (z_top - z_bottom)
    spawn(cyl, cx, cy, z_bottom + h / 2, diameter, diameter, h / 100.0,
          f"System_M2/{room}", "П_Стояк")
    stats["pipe"] += 1


def wall_pipes(room, z_list=(60,), diameter=0.6, sides="nswe", offset=12):
    """Трубы вдоль внутренних стен комнаты по периметру (по системе)."""
    x0, y0, x1, y1 = rect(room)
    for z in z_list:
        if "n" in sides:
            pipe_run(room, (x0 + offset, y0 + offset), (x1 - offset, y0 + offset), z, diameter)
        if "s" in sides:
            pipe_run(room, (x0 + offset, y1 - offset), (x1 - offset, y1 - offset), z, diameter)
        if "w" in sides:
            pipe_run(room, (x0 + offset, y0 + offset), (x0 + offset, y1 - offset), z, diameter)
        if "e" in sides:
            pipe_run(room, (x1 - offset, y0 + offset), (x1 - offset, y1 - offset), z, diameter)


def cable_tray(room, side, z=270, width=0.45):
    """Кабельный лоток: длинный плоский бокс у стены + тонкие кабели."""
    x0, y0, x1, y1 = rect(room)
    f = f"System_M2/{room}"
    if side in ("n", "s"):
        y = y0 + 8 if side == "n" else y1 - 8
        cx, cy = WX((x0 + x1) / 2), WY(y)
        ln = (x1 - x0 - 24) * PX
        spawn(cube, cx, cy, Z(room) + z, ln, width * 100, 8, f, "П_Лоток")
        for i, dz in enumerate((-6, 0, 6)):
            spawn(cyl, cx, cy + (dz / 8.8), Z(room) + z + 12 + i * 2, 0.06, 0.06, ln / 100.0,
                  f, "П_Кабель", rot=(90, 0, 0))
    else:
        x = x0 + 8 if side == "w" else x1 - 8
        cx, cy = WX(x), WY((y0 + y1) / 2)
        ln = (y1 - y0 - 24) * PX
        spawn(cube, cx, cy, Z(room) + z, width * 100, ln, 8, f, "П_Лоток")
        for i, dz in enumerate((-6, 0, 6)):
            spawn(cyl, cx + (dz / 8.8), cy, Z(room) + z + 12 + i * 2, 0.06, 0.06, ln / 100.0,
                  f, "П_Кабель", rot=(90, 90, 0))
    stats["props"] += 1


def cabinet(room, fx, fy, w=60, d=50, h=200, rotz=0):
    x, y = frac(room, fx, fy)
    spawn(cube, x, y, Z(room) + h / 2, w, d, h,
          f"Details_M2/{room}", "П_Шкаф", rot=(0, rotz, 0))
    stats["props"] += 1


def pump_group(room, fx, fy, big=False):
    s = 1.4 if big else 1.0
    x, y = frac(room, fx, fy)
    f = f"System_M2/{room}"
    z = Z(room)
    spawn(cube, x, y, z + 10 * s, 120 * s, 90 * s, 20, f, "П_Насос_фундамент")
    spawn(cube, x, y, z + 45 * s, 80 * s, 60 * s, 70 * s, f, "П_Насос_корпус")
    spawn(cyl, x, y, z + 115 * s, 0.55 * s, 0.55 * s, 1.4 * s, f, "П_Насос_цилиндр")
    spawn(cyl, x - 160 * s, y, z + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "П_Насос_подача", rot=(90, 0, 0))
    spawn(cyl, x + 160 * s, y, z + 45 * s, 0.4 * s, 0.4 * s, 3.2 * s, f, "П_Насос_отвод", rot=(90, 0, 0))
    spawn(sph, x + 310 * s, y, z + 45 * s, 0.5 * s, 0.5 * s, 0.5 * s, f, "П_Задвижка")
    stats["pump"] += 1


def machine_group(room, fx, fy):
    """Компрессорный агрегат: блок + барабан сверху + отвод."""
    x, y = frac(room, fx, fy)
    f = f"System_M2/{room}"
    z = Z(room)
    spawn(cube, x, y, z + 60, 150, 120, 120, f, "П_Компрессор_корпус")
    spawn(cyl, x, y, z + 170, 1.2, 1.2, 1.6, f, "П_Компрессор_барабан")
    spawn(cyl, x + 140, y, z + 60, 0.4, 0.4, 2.4, f, "П_Компрессор_отвод", rot=(90, 0, 0))
    stats["props"] += 1


def place_water():
    for w in L["water"]:
        room = w["room"]
        zw = Z(room) + w["depth"] * 100
        cx, cy = WX((w["x0"] + w["x1"]) / 2), WY((w["y0"] + w["y1"]) / 2)
        sx, sy = (w["x1"] - w["x0"]) * PX, (w["y1"] - w["y0"]) * PX
        spawn(cube, cx, cy, zw, sx, sy, 8, "Details_M2/" + room, "П_Вода", mat_water)
        stats["water"] += 1


def stair_run(room, cx_px, y_start_px, direction, steps=12, rise=25, tread=0.45, width_m=4.0, label="Лестница"):
    """Марш вдоль оси Y: direction=-1 подъём на север, +1 на юг. От пола комнаты."""
    depth_px = tread / L["scale_m_per_px"]
    z = Z(room)
    for i in range(steps):
        py = y_start_px + direction * (i + 0.5) * depth_px
        h = rise * (i + 1)
        spawn(cube, WX(cx_px), WY(py), z + h / 2, width_m * 100, tread * 100, h,
              f"Blockout_M2/{room}", f"П_{label}_ступень")
        stats["stairs"] += 1
    end_py = y_start_px + direction * steps * depth_px
    plat_depth = 0.4 / L["scale_m_per_px"]
    plat_py = end_py + direction * plat_depth / 2
    top = rise * steps
    spawn(cube, WX(cx_px), WY(plat_py), z + top - 5, width_m * 100, plat_depth * PX, 10,
          f"Blockout_M2/{room}", f"П_{label}_площадка")
    return end_py, top


def railing_line(room, p0, p1, z_base, label="Перила"):
    """Стойки + два поручня вдоль отрезка (px). z_base в см от пола комнаты."""
    x0, y0, p1x, p1y = p0[0], p0[1], p1[0], p1[1]
    ln_px = math.hypot(p1x - x0, p1y - y0)
    n_posts = max(2, int(ln_px * PX / 90) + 1)
    horiz = abs(p1y - y0) < 0.6
    f = f"Details_M2/{room}"
    for i in range(n_posts):
        t = i / (n_posts - 1)
        px_, py_ = x0 + (p1x - x0) * t, y0 + (p1y - y0) * t
        spawn(cube, WX(px_), WY(py_), Z(room) + z_base + 55, 8, 8, 110, f, f"П_{label}_стойка")
    ln = ln_px * PX
    cx, cy = WX((x0 + p1x) / 2), WY((y0 + p1y) / 2)
    for zh in (55, 105):
        spawn(cube, cx, cy, Z(room) + z_base + zh,
              ln if horiz else 6, 6 if horiz else ln, 6, f, f"П_{label}_поручень")
    stats["rail"] += 1


def stair_side_rail(room, x_px, y_start, direction, steps=12, rise=25, tread=45, label="Лестница_ограждение"):
    """Стойки на ступенях + наклонный поручень вдоль бока марша (ось Y)."""
    depth_px = (tread / 100.0) / L["scale_m_per_px"]
    z = Z(room)
    f = f"Details_M2/{room}"
    for i in range(steps + 1):
        py = y_start + direction * i * depth_px
        zbase = rise * (min(i + 1, steps) if i < steps else steps)
        spawn(cube, WX(x_px), WY(py), z + zbase + 55, 8, 8, 110, f, f"П_{label}_стойка")
    mid_py = y_start + direction * (steps / 2) * depth_px
    mid_z = rise * (steps / 2) + 105
    seg_len = steps * math.hypot(tread, rise)
    pitch = math.degrees(math.atan2(rise, tread))
    spawn(cube, WX(x_px), WY(mid_py), z + mid_z, 6, seg_len, 6, f,
          f"П_{label}_поручень", rot=(0, 0, -pitch if direction < 0 else pitch))
    stats["rail"] += 1


def place_equipment():
    # --- R1 лестничная шахта (к -1): марш вверх + перила ---
    end_py, top = stair_run("Room_01", 425, 240, -1, label="Лестница_на_минус1")
    stair_side_rail("Room_01", 447, 240, -1, label="Лестница_ограждение")
    # грилья в полу шахты
    for gx, gy in [(380, 130), (560, 130)]:
        spawn(cyl, WX(gx), WY(gy), Z("Room_01") + 3, 1.0, 1.0, 0.06,
              "Details_M2/Room_01", "П_Грилья")
    # --- Lift_02: кабина + кнопочный пост ---
    spawn(cube, WX(656), WY(170), Z("Lift_02") + 125, 200, 200, 250,
          "Details_M2/Lift_02", "П_Лифт_кабина")
    spawn(cube, WX(624), WY(170), Z("Lift_02") + 120, 20, 30, 50,
          "Details_M2/Lift_02", "П_Лифт_пост")
    # --- R2 венткамера: 4 грильи 2x2 + воздуховоды у восточной стены ---
    for gy in (145, 215):
        for gx in (735, 815):
            spawn(cyl, WX(gx), WY(gy), Z("Room_02") + 3, 1.2, 1.2, 0.06,
                  "Details_M2/Room_02", "П_Грилья")
    for gy in (130, 220):
        spawn(cyl, WX(858), WY(gy), Z("Room_02") + 250, 1.0, 1.0, 5.0,
              "System_M2/Room_02", "П_Воздуховод")
    wall_pipes("Room_02", z_list=(320,), diameter=0.6, sides="ns")
    # --- R3 кабельная галерея: лотки по обеим длинным стенам + шкафы ---
    cable_tray("Room_03", "n", z=270)
    cable_tray("Room_03", "s", z=270)
    for fx, fy in [(0.26, 0.75), (0.66, 0.75), (0.85, 0.75)]:
        cabinet("Room_03", fx, fy)
    # --- R4 распределительная: шкафы у восточной стены + шинопровод ---
    for fy in (0.12, 0.30, 0.48, 0.66):
        cabinet("Room_04", 0.82, fy, w=50, d=60)
    x0, y0, x1, y1 = rect("Room_04")
    spawn(cube, WX((x0 + x1) / 2), WY(y0 + 10), Z("Room_04") + 250,
          (x1 - x0 - 30) * PX, 25, 25, "System_M2/Room_04", "П_Шинопровод")
    cable_tray("Room_04", "s", z=270)
    wall_pipes("Room_04", z_list=(320,), diameter=0.4, sides="e")
    # --- R5 ремонтная мастерская: верстаки + шкаф + ящики ---
    spawn(cube, WX(450), WY(385), Z("Room_05") + 45, 180, 80, 90,
          "Details_M2/Room_05", "П_Верстак")
    spawn(cube, WX(450), WY(385), Z("Room_05") + 95, 170, 70, 10,
          "Details_M2/Room_05", "П_Верстак_настил")
    spawn(cube, WX(335), WY(420), Z("Room_05") + 45, 80, 180, 90,
          "Details_M2/Room_05", "П_Верстак", rot=(0, 90, 0))
    cabinet("Room_05", 0.89, 0.40)
    for i in range(4):
        spawn(cube, WX(370 + 45 * i), WY(432), Z("Room_05") + 25, 50, 50, 50,
              "Details_M2/Room_05", "П_Ящик")
    wall_pipes("Room_05", z_list=(320,), diameter=0.4, sides="w")
    # --- R6 склад запчастей: два ряда стеллажей + ящики ---
    for row, ry in enumerate((485, 550)):
        for i in range(3):
            spawn(cube, WX(345 + 40 * i), WY(ry), Z("Room_06") + 75, 60, 180, 150,
                  "Details_M2/Room_06", "П_Стеллаж")
    for i, (bx, by) in enumerate([(330, 605), (400, 615), (470, 605), (505, 615), (340, 622), (440, 632)]):
        spawn(cube, WX(bx), WY(by), Z("Room_06") + 25, 60, 50, 50,
              "Details_M2/Room_06", "П_Ящик")
    wall_pipes("Room_06", z_list=(320,), diameter=0.5, sides="n")
    # --- R7 компрессорная: 2 агрегата + ресивер + обвязка + толстые магистрали ---
    machine_group("Room_07", 0.28, 0.32)
    machine_group("Room_07", 0.62, 0.55)
    x0, y0, x1, y1 = rect("Room_07")
    # горизонтальный ресивер вдоль северной стены
    spawn(cyl, WX((x0 + x1) / 2), WY(y0 + 55), Z("Room_07") + 100, 1.2, 1.2, 3.6,
          "System_M2/Room_07", "П_Ресивер", rot=(90, 0, 0))
    for ox in (735, 765):
        spawn(cube, WX(ox), WY(y0 + 55), Z("Room_07") + 30, 60, 120, 60,
              "System_M2/Room_07", "П_Ресивер_опора")
    # низкий коллектор у западной стены
    pipe_run("Room_07", (x0 + 12, y0 + 30), (x0 + 12, y1 - 30), 40, 0.4)
    wall_pipes("Room_07", z_list=(320,), diameter=0.8, sides="ne")
    wall_pipes("Room_07", z_list=(360,), diameter=0.6, sides="e")
    # --- R8 северный коридор труб: вертикальный маршрут ---
    wall_pipes("Room_08", z_list=(260,), diameter=1.0, sides="w")
    wall_pipes("Room_08", z_list=(320,), diameter=1.2, sides="e")
    wall_pipes("Room_08", z_list=(360,), diameter=0.6, sides="w")
    for gy in (360, 460, 540):
        spawn(cyl, WX(612), WY(gy), Z("Room_08") + 180, 0.5, 0.5, 0.5,
              f"System_M2/Room_08", "П_Вентиль")
    # --- Corr_08E восточный коридор труб ---
    wall_pipes("Corr_08E", z_list=(240,), diameter=0.8, sides="w")
    wall_pipes("Corr_08E", z_list=(300,), diameter=1.0, sides="e")
    for gy in (380, 480):
        spawn(cyl, WX(890), WY(gy), Z("Corr_08E") + 200, 0.5, 0.5, 0.5,
              "System_M2/Corr_08E", "П_Вентиль")
    # --- R8B южный коридор труб: главный коллекторный маршрут этажа ---
    wall_pipes("Room_08B", z_list=(230,), diameter=1.2, sides="n", offset=16)
    wall_pipes("Room_08B", z_list=(290,), diameter=1.0, sides="n", offset=16)
    wall_pipes("Room_08B", z_list=(350,), diameter=0.8, sides="n", offset=16)
    wall_pipes("Room_08B", z_list=(40,), diameter=0.5, sides="s", offset=16)
    for gx in (640, 780, 900):
        spawn(cyl, WX(gx), WY(648), Z("Room_08B") + 50, 0.5, 0.5, 0.5,
              "System_M2/Room_08B", "П_Вентиль")
        vertical_pipe("Room_08B", gx, 648, Z("Room_08B") + 40, Z("Room_08B") + 230, 0.25)
    cable_tray("Room_08B", "s", z=260, width=0.35)
    # --- R9 вентиляционный узел: вентилятор + шкафы + воздуховод ---
    spawn(cube, WX(980), WY(425), Z("Room_09") + 20, 150, 150, 40,
          "System_M2/Room_09", "П_Вентилятор_основание")
    spawn(cyl, WX(980), WY(425), Z("Room_09") + 110, 1.6, 1.6, 1.2,
          "System_M2/Room_09", "П_Вентилятор_барабан", rot=(90, 0, 0))
    pipe_run("Room_09", (980, 425), (980, 550), 110, 0.8)
    cabinet("Room_09", 0.78, 0.16, w=50, d=60)
    cabinet("Room_09", 0.78, 0.42, w=50, d=60)
    spawn(cyl, WX(1010), WY(520), Z("Room_09") + 3, 1.0, 1.0, 0.06,
          "Details_M2/Room_09", "П_Грилья")
    wall_pipes("Room_09", z_list=(320,), diameter=0.6, sides="w")
    # --- R13 грузовая шахта: рама + площадка + ворота ---
    x0, y0, x1, y1 = rect("Room_13")
    for cx_ in (x0 + 12, x1 - 12):
        for cy_ in (y0 + 12, y1 - 12):
            spawn(cube, WX(cx_), WY(cy_), Z("Room_13") + 150, 20, 20, 300,
                  "System_M2/Room_13", "П_Шахта_стойка")
    spawn(cube, WX((x0 + x1) / 2), WY((y0 + y1) / 2), Z("Room_13") + 10,
          (x1 - x0 - 24) * PX, (y1 - y0 - 24) * PX, 20, "System_M2/Room_13", "П_Шахта_платформа")
    # --- R14 тоннель: трубы вдоль стен + глухие ворота на востоке ---
    wall_pipes("Room_14", z_list=(260,), diameter=0.6, sides="n")
    wall_pipes("Room_14", z_list=(320,), diameter=0.8, sides="n")
    cable_tray("Room_14", "s", z=240, width=0.35)
    spawn(cube, WX(1148), WY(646), Z("Room_14") + 110, 20, 60, 220,
          "Blockout_M2/Room_14", "П_Ворота_стойка")
    spawn(cube, WX(1148), WY(680), Z("Room_14") + 110, 20, 60, 220,
          "Blockout_M2/Room_14", "П_Ворота_стойка")
    spawn(cube, WX(1148), WY(663), Z("Room_14") + 115, 15, 180, 230,
          "Blockout_M2/Room_14", "П_Ворота_полотно")
    # --- R10 склад химреагентов: баки + цилиндры + бочки на поддонах ---
    for gy in (692, 748, 804):
        spawn(cyl, WX(335), WY(gy), Z("Room_10") + 125, 1.2, 1.2, 2.5,
              "Details_M2/Room_10", "П_Бак_вертикальный")
    for gy in (715, 775):
        spawn(cyl, WX(375), WY(gy), Z("Room_10") + 110, 0.8, 0.8, 2.2,
              "Details_M2/Room_10", "П_Цилиндр_вертикальный")
    for gx in (418, 452, 486):
        spawn(cube, WX(gx), WY(742), Z("Room_10") + 8, 70, 200, 16,
              "Details_M2/Room_10", "П_Поддон")
        spawn(cyl, WX(gx), WY(742), Z("Room_10") + 55, 0.6, 0.6, 1.8,
              "Details_M2/Room_10", "П_Бочка_горизонтальная", rot=(90, 0, 0))
    for gy in (690, 745):
        spawn(cube, WX(520), WY(gy), Z("Room_10") + 30, 50, 50, 60,
              "Details_M2/Room_10", "П_Ящик_опасный")
    wall_pipes("Room_10", z_list=(320,), diameter=0.5, sides="n")
    # --- R10B нижняя часть склада: цистерна + щит + обвязка ---
    spawn(cyl, WX(440), WY(885), Z("Room_10B") + 150, 1.8, 1.8, 3.0,
          "Details_M2/Room_10B", "П_Цистерна")
    spawn(cube, WX(316), WY(872), Z("Room_10B") + 60, 60, 40, 120,
          "Details_M2/Room_10B", "П_Щит")
    vertical_pipe("Room_10B", 440, 872, Z("Room_10B") + 280, Z("Room_10B") + 320, 0.3)
    pipe_run("Room_10B", (440, 872), (440, 838), 300, 0.3)
    # --- R11 насосная дренажной системы: 3 насоса + сферический бак + коллектор ---
    pump_group("Room_11", 0.28, 0.42)
    pump_group("Room_11", 0.46, 0.42)
    pump_group("Room_11", 0.64, 0.42)
    sx_, sy_ = frac("Room_11", 0.84, 0.55)
    spawn(cyl, sx_, sy_, Z("Room_11") + 45, 0.4, 0.4, 0.9, "System_M2/Room_11", "П_Бак_стойка")
    spawn(sph, sx_, sy_, Z("Room_11") + 150, 1.5, 1.5, 1.5, "System_M2/Room_11", "П_Бак_сферический")
    x0, y0, x1, y1 = rect("Room_11")
    pipe_run("Room_11", (x0 + 20, y0 + 20), (x1 - 20, y0 + 20), 50, 0.5)
    for fx in (0.28, 0.46, 0.64):
        px_ = x0 + (x1 - x0) * fx
        vertical_pipe("Room_11", px_, y0 + 20, Z("Room_11") + 50, Z("Room_11") + 260, 0.35)
    # напорные стояки через южную стену в приёмок R15 (сброс под воду)
    for px_ in (600, 700, 780):
        vertical_pipe("Room_15", px_, 834, Z("Room_15") + 10, Z("Room_11") + 260, 0.35)
    wall_pipes("Room_11", z_list=(300,), diameter=0.6, sides="e")
    # --- R12 технический коридор: шкафы + лотки + вентили ---
    cabinet("Room_12", 0.88, 0.14, w=50, d=60)
    cabinet("Room_12", 0.88, 0.42, w=50, d=60)
    cabinet("Room_12", 0.88, 0.70, w=50, d=60)
    cable_tray("Room_12", "n", z=260, width=0.35)
    cable_tray("Room_12", "s", z=260, width=0.35)
    wall_pipes("Room_12", z_list=(320,), diameter=0.6, sides="w")
    for gy in (700, 800):
        spawn(cyl, WX(822), WY(gy), Z("Room_12") + 50, 0.5, 0.5, 0.5,
              "System_M2/Room_12", "П_Вентиль")
        vertical_pipe("Room_12", 822, gy, Z("Room_12") + 50, Z("Room_12") + 320, 0.25)
    spawn(cube, WX(870), WY(808), Z("Room_12") + 40, 80, 50, 80,
          "Details_M2/Room_12", "П_Ящик_инструментальный")
    # --- R15 очистной приёмок: шахта лестницы из -3 + сбросные трубы ---
    # лестница -3 приходит на z=900 (пикс. y ~998..1019); пол -2 на z=1020 с прорезью
    # (618..692, 925..1045). Достройка: косоур + 5 ступеней 900 -> 1020 к южному краю
    # прорези (там сход на пол). Ограждение: север/запад/восток, с юга - сход.
    spawn(cube, WX(652), WY(1022), 900, 74 * PX, 46 * PX, 10,
          "Blockout_M2/Room_15", "П_Лестница_косоур")
    depth_px = 0.45 / L["scale_m_per_px"]
    for i in range(5):
        top = 924 + 24 * i
        py = 1022 + (i + 0.5) * depth_px
        spawn(cube, WX(652), WY(py), 900 + (top - 900) / 2, 4.2 * 100, 0.45 * 100, top - 900,
              "Blockout_M2/Room_15", "П_Лестница_достройка_ступень")
        stats["stairs"] += 1
    railing_line("Room_15", (618, 925), (692, 925), 0, label="Шахта_ограждение")
    railing_line("Room_15", (618, 925), (618, 1045), 0, label="Шахта_ограждение")
    railing_line("Room_15", (692, 925), (692, 1045), 0, label="Шахта_ограждение")
    spawn(cube, WX(652), WY(1062), Z("Room_15") + 90, 20, 20, 180,
          "Details_M2/Room_15", "П_Спавн_метка")
    # --- R16 аварийный выход: лестница к промзоне + запорный клапан ---
    end_py, top = stair_run("Room_16", 897, 950, 1, label="Лестница_аварийная")
    stair_side_rail("Room_16", 875, 950, 1, label="Лестница_ограждение")
    stair_side_rail("Room_16", 919, 950, 1, label="Лестница_ограждение")
    spawn(sph, WX(1018), WY(945), Z("Room_16") + 120, 0.5, 0.5, 0.5,
          "System_M2/Room_16", "П_Запорный_клапан")
    vertical_pipe("Room_16", 1018, 945, Z("Room_16") + 120, Z("Room_16") + 200, 0.15)
    spawn(cube, WX(840), WY(862), Z("Room_16") + 45, 50, 30, 90,
          "Details_M2/Room_16", "П_Щит_аварийный")
    wall_pipes("Room_16", z_list=(320,), diameter=0.6, sides="e")


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    place_floors_ceilings()
    place_walls()
    place_water()
    place_equipment()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M2 blockout placed: {stats}")


main()
