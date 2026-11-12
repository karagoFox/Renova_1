# ЗАМЕНА объектов (Details/System/лестницы) этажа -2 после ручной правки владельца
# 11.11.2026 (см. place_floor_minus2.py - тот НЕ запускать, это его безопасный аналог).
# Ходовая поверхность = 1110 (верх плиты `Потолок_-4_этаж2`, грани 1080..1110).
# Структуры (Structures_M2: стены, потолки, крышка шахты) НЕ трогаем.
# Room_15: существующие объекты (шахта, ограждение, спавн-метка) НЕ трогаем;
# добавляем только воду (3 части вокруг шахты) и ограждение бассейна по схеме
# "15. Очистной приёмок (затоплен)" - метки П_Вода_/П_Бассейн_, чистятся cleanup'ом.
# Не ставим: грилья и воду (владелец удалила, 11.11), старый косоур R15 (obsolete).
# Cleanup удаляет: Details_M2/* кроме Room_15, System_M2/* кроме Room_15,
# Blockout_M2: только метки П_Лестница_* (марши ставим заново; наличники, ворота
# и прочее в Blockout_M2 сохраняются).
# Заражение НЕ ставим (указание владельца, 08.11.2026).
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

Z0 = 1110  # ходовая поверхность после правки владельца 11.11 (верх плиты 1080..1110).
           # L["z0"] = 1020 устарело - не использовать.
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
    """Удаляет только заменяемые объекты: Details/System M2 (кроме Room_15)
    и старые лестницы в Blockout_M2. Структуры и шахту не трогает."""
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        f = str(actor.get_folder_path())
        lab = actor.get_actor_label()
        kill = False
        if (f.startswith("Details_M2/") or f.startswith("System_M2/")) \
                and not f.endswith("/Room_15"):
            kill = True
        # собственные добавления в Room_15 (вода, ограждение бассейна) - чистим для повторного прогона
        if lab.startswith(("П_Вода_", "П_Бассейн_")):
            kill = True
        if f.startswith("Blockout_M2/") and lab.startswith("П_Лестница_"):
            kill = True
        if kill:
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M2 objects cleanup: removed {removed}")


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
    # ============ R1 лестничная шахта (23.8x13.9) ============
    # два марша с площадкой (высота -1 ~5 м), трубы вдоль западной стены
    stair_run("Room_01", 400, 240, -1, steps=10, label="Лестница_на_минус1")
    stair_run("Room_01", 520, 190, -1, steps=10, label="Лестница_на_минус1")
    stair_side_rail("Room_01", 378, 240, -1, steps=10, label="Лестница_ограждение")
    stair_side_rail("Room_01", 542, 190, -1, steps=10, label="Лестница_ограждение")
    pipe_run("Room_01", (352, 120), (352, 235), 140, 0.8)
    pipe_run("Room_01", (352, 120), (410, 120), 260, 0.6)
    vertical_pipe("Room_01", 410, 120, Z("Room_01") + 140, Z("Room_01") + 260, 0.6)
    wall_pipes("Room_01", z_list=(320,), diameter=0.4, sides="w")
    cable_tray("Room_01", "e", z=270, width=0.3)

    # ============ Lift_02: кабина + пост + шахтные трубы ============
    spawn(cube, WX(656), WY(170), Z("Lift_02") + 125, 200, 200, 250,
          "Details_M2/Lift_02", "П_Лифт_кабина")
    spawn(cube, WX(628), WY(170), Z("Lift_02") + 120, 20, 30, 50,
          "Details_M2/Lift_02", "П_Лифт_пост")
    vertical_pipe("Lift_02", 622, 100, Z("Lift_02") + 20, Z("Lift_02") + 360, 0.25)
    vertical_pipe("Lift_02", 622, 230, Z("Lift_02") + 20, Z("Lift_02") + 360, 0.2)

    # ============ R2 венткамера: 4 крупных вентилятора 2x2 у восточной стены ============
    for gx in (795, 845):
        for gy in (150, 208):
            spawn(cyl, WX(gx), WY(gy), Z("Room_02") + 40, 1.6, 1.6, 0.8,
                  "System_M2/Room_02", "П_Вентилятор")
            vertical_pipe("Room_02", gx, gy, Z("Room_02") + 80, Z("Room_02") + 420, 1.0)
    pipe_run("Room_02", (795, 150), (845, 150), 180, 0.5)
    pipe_run("Room_02", (795, 208), (845, 208), 180, 0.5)
    wall_pipes("Room_02", z_list=(300,), diameter=0.4, sides="w")
    spawn(cube, WX(716), WY(142), Z("Room_02") + 100, 50, 60, 200,
          "Details_M2/Room_02", "П_Шкаф")

    # ============ R3 кабельная галерея (63.8x7.7): лотки + шкафы + кабель-стояки ============
    cable_tray("Room_03", "n", z=270)
    cable_tray("Room_03", "s", z=270)
    # шкафы между дверными проёмами южной стены (двери x=460,580,760,915,1005)
    for cx_ in (500, 660, 840, 960):
        spawn(cube, WX(cx_), WY(330), Z("Room_03") + 100, 50, 50, 200,
              "Details_M2/Room_03", "П_Шкаф")
    # низкая трасса у северной стены сегментами между дверей (448,520,655,760,890)
    for (a, b) in ((350, 440), (458, 510), (530, 645), (670, 750), (770, 880), (900, 1055)):
        pipe_run("Room_03", (a, 262), (b, 262), 60, 0.3)
    # кабель-стояки от южного лотка к шкафам
    for cx_ in (520, 760, 915):
        vertical_pipe("Room_03", cx_, 333, Z("Room_03") + 60, Z("Room_03") + 270, 0.08)
    for cx_ in (430, 700):
        spawn(cyl, WX(cx_), WY(320), Z("Room_03") + 30, 0.5, 0.5, 0.5,
              "System_M2/Room_03", "П_Вентиль")
    for cx_ in (505, 665, 845):
        spawn(cube, WX(cx_), WY(300), Z("Room_03") + 25, 50, 50, 50,
              "Details_M2/Room_03", "П_Ящик")

    # ============ R4 распределительная подстанция (12.7x13.9) ============
    for gy in (120, 148, 176, 204, 232):
        spawn(cube, WX(992), WY(gy), Z("Room_04") + 105, 45, 24, 210,
              "Details_M2/Room_04", "П_Шкаф")
    for gy in (130, 170, 210):
        spawn(cube, WX(884), WY(gy), Z("Room_04") + 90, 60, 30, 180,
              "Details_M2/Room_04", "П_Панель")
    x0, y0, x1, y1 = rect("Room_04")
    spawn(cube, WX((x0 + x1) / 2), WY(y0 + 10), Z("Room_04") + 250,
          (x1 - x0 - 30) * PX, 25, 25, "System_M2/Room_04", "П_Шинопровод")
    spawn(sph, WX(905), WY(225), Z("Room_04") + 120, 0.5, 0.5, 0.5,
          "System_M2/Room_04", "П_Запорный_клапан")
    vertical_pipe("Room_04", 905, 225, Z("Room_04") + 120, Z("Room_04") + 300, 0.2)
    wall_pipes("Room_04", z_list=(310,), diameter=0.4, sides="s")
    cable_tray("Room_04", "s", z=270)

    # ============ R5 ремонтная мастерская (21.4x10.7) ============
    for cx_ in (340, 420, 500):
        spawn(cube, WX(cx_), WY(362), Z("Room_05") + 45, 170, 80, 90,
              "Details_M2/Room_05", "П_Верстак")
        spawn(cube, WX(cx_), WY(362), Z("Room_05") + 95, 160, 70, 10,
              "Details_M2/Room_05", "П_Верстак_настил")
    spawn(cube, WX(430), WY(415), Z("Room_05") + 45, 80, 180, 90,
          "Details_M2/Room_05", "П_Верстак", rot=(0, 90, 0))
    spawn(cube, WX(320), WY(420), Z("Room_05") + 100, 40, 60, 200,
          "Details_M2/Room_05", "П_Шкаф")
    spawn(cube, WX(512), WY(418), Z("Room_05") + 100, 40, 60, 200,
          "Details_M2/Room_05", "П_Шкаф")
    for i in range(5):
        spawn(cube, WX(340 + 40 * i), WY(445), Z("Room_05") + 25, 50, 50, 50,
              "Details_M2/Room_05", "П_Ящик")
    for cx_ in (360, 440):
        spawn(cube, WX(cx_), WY(452), Z("Room_05") + 75, 60, 40, 150,
              "Details_M2/Room_05", "П_Стеллаж")
    wall_pipes("Room_05", z_list=(300,), diameter=0.4, sides="w")

    # ============ R6 склад запчастей (20.8x16.5) ============
    for ry in (485, 545):
        for i in range(4):
            spawn(cube, WX(335 + 55 * i), WY(ry), Z("Room_06") + 75, 60, 180, 150,
                  "Details_M2/Room_06", "П_Стеллаж")
    # центральный остров паллет с ящиками
    for py in (590, 625):
        for i in range(4):
            spawn(cube, WX(360 + 45 * i), WY(py), Z("Room_06") + 25, 50, 50, 50,
                  "Details_M2/Room_06", "П_Ящик")
    for bx, by in [(520, 600), (520, 640), (340, 632), (395, 640)]:
        spawn(cyl, WX(bx), WY(by), Z("Room_06") + 45, 0.8, 0.8, 0.9,
              "Details_M2/Room_06", "П_Бочка")
    spawn(cube, WX(530), WY(500), Z("Room_06") + 100, 40, 60, 200,
          "Details_M2/Room_06", "П_Шкаф")
    pipe_run("Room_06", (318, 470), (318, 640), 150, 0.5)
    wall_pipes("Room_06", z_list=(220, 290), diameter=0.4, sides="w")
    cable_tray("Room_06", "w", z=250, width=0.3)

    # ============ R7 компрессорная станция (23.3x21.4) ============
    # западный ряд крупных агрегатов
    machine_group("Room_07", 0.14, 0.22)
    machine_group("Room_07", 0.14, 0.50)
    machine_group("Room_07", 0.14, 0.78)
    # центральные ряды
    machine_group("Room_07", 0.44, 0.28)
    machine_group("Room_07", 0.44, 0.52)
    pump_group("Room_07", 0.62, 0.34)
    pump_group("Room_07", 0.62, 0.58)
    # восточная трубная стойка + коллектор
    for gy in (390, 455, 520):
        vertical_pipe("Room_07", 862, gy, Z("Room_07") + 40, Z("Room_07") + 360, 0.6)
    pipe_run("Room_07", (862, 380), (862, 540), 80, 0.8)
    # ресивер горизонтальный вдоль северной стены
    spawn(cyl, WX(760), WY(360), Z("Room_07") + 100, 1.2, 1.2, 3.6,
          "System_M2/Room_07", "П_Ресивер", rot=(90, 0, 0))
    # верхние ярусы
    wall_pipes("Room_07", z_list=(260,), diameter=0.8, sides="n")
    wall_pipes("Room_07", z_list=(320,), diameter=0.6, sides="ne")
    for fx, fy in [(0.30, 0.36), (0.55, 0.72), (0.78, 0.40)]:
        vx, vy = frac("Room_07", fx, fy)
        spawn(cyl, vx, vy, Z("Room_07") + 40, 0.5, 0.5, 0.5,
              "System_M2/Room_07", "П_Вентиль")

    # ============ R8 коридор технических труб (6.2x21.4): ярусы обеих стен ============
    for z, d in ((240, 1.0), (300, 0.8), (360, 0.5)):
        wall_pipes("Room_08", z_list=(z,), diameter=d, sides="w")
        wall_pipes("Room_08", z_list=(z,), diameter=d, sides="e")
    # нижний ярус сегментами (двери y=341,430,460,584)
    for (a, b) in ((350, 415), (476, 575)):
        pipe_run("Room_08", (556, a), (556, b), 120, 0.8)
        pipe_run("Room_08", (610, a), (610, b), 120, 0.6)
    for gy in (385, 465, 545):
        vertical_pipe("Room_08", 556, gy, Z("Room_08") + 120, Z("Room_08") + 300, 0.3)
        vertical_pipe("Room_08", 610, gy, Z("Room_08") + 120, Z("Room_08") + 300, 0.3)
        spawn(cyl, WX(583), WY(gy), Z("Room_08") + 150, 0.5, 0.5, 0.5,
              "System_M2/Room_08", "П_Вентиль")
    cable_tray("Room_08", "w", z=200, width=0.3)

    # ============ Corr_08E (5.9x21.4): ярусы обеих стен ============
    for z, d in ((240, 0.8), (300, 0.6), (360, 0.4)):
        wall_pipes("Corr_08E", z_list=(z,), diameter=d, sides="w")
        wall_pipes("Corr_08E", z_list=(z,), diameter=d, sides="e")
    for (a, b) in ((350, 440), (480, 575)):
        pipe_run("Corr_08E", (891, a), (891, b), 120, 0.6)
        pipe_run("Corr_08E", (942, a), (942, b), 120, 0.5)
    for gy in (395, 505):
        vertical_pipe("Corr_08E", 891, gy, Z("Corr_08E") + 120, Z("Corr_08E") + 300, 0.25)
        vertical_pipe("Corr_08E", 942, gy, Z("Corr_08E") + 120, Z("Corr_08E") + 300, 0.25)
    for gy in (430, 520):
        spawn(cyl, WX(916), WY(gy), Z("Corr_08E") + 180, 0.5, 0.5, 0.5,
              "System_M2/Corr_08E", "П_Вентиль")

    # ============ R8B главный коллекторный коридор (35.4x6.3) ============
    wall_pipes("Room_08B", z_list=(200,), diameter=1.2, sides="n", offset=16)
    wall_pipes("Room_08B", z_list=(280,), diameter=1.0, sides="n", offset=16)
    # низкий ярус сегментами (двери севера x=583,750,910)
    for (a, b) in ((560, 730), (770, 890), (930, 945)):
        pipe_run("Room_08B", (a, 600), (b, 600), 120, 0.8)
    # южный низкий коллектор сегментами (двери юга x=675,880)
    for (a, b) in ((560, 660), (690, 865), (895, 940)):
        pipe_run("Room_08B", (a, 648), (b, 648), 40, 0.5)
    for gx in (640, 780, 900):
        spawn(cyl, WX(gx), WY(648), Z("Room_08B") + 50, 0.5, 0.5, 0.5,
              "System_M2/Room_08B", "П_Вентиль")
        vertical_pipe("Room_08B", gx, 648, Z("Room_08B") + 40, Z("Room_08B") + 200, 0.25)
        vertical_pipe("Room_08B", gx, 600, Z("Room_08B") + 120, Z("Room_08B") + 280, 0.25)
    cable_tray("Room_08B", "s", z=260, width=0.35)

    # ============ R9 вентиляционный узел (10.1x19.7) ============
    spawn(cube, WX(990), WY(425), Z("Room_09") + 20, 150, 150, 40,
          "System_M2/Room_09", "П_Вентилятор_основание")
    spawn(cyl, WX(990), WY(425), Z("Room_09") + 110, 1.6, 1.6, 1.2,
          "System_M2/Room_09", "П_Вентилятор_барабан", rot=(90, 0, 0))
    for gy in (390, 465):
        vertical_pipe("Room_09", 1005, gy, Z("Room_09") + 80, Z("Room_09") + 420, 1.0)
    pipe_run("Room_09", (1005, 390), (1005, 465), 140, 0.5)
    # восточная трубная стойка
    for gy in (380, 440, 500):
        vertical_pipe("Room_09", 1052, gy, Z("Room_09") + 40, Z("Room_09") + 340, 0.5)
    pipe_run("Room_09", (1052, 370), (1052, 520), 100, 0.6)
    spawn(cube, WX(962), WY(390), Z("Room_09") + 100, 50, 60, 200,
          "Details_M2/Room_09", "П_Шкаф")
    spawn(cube, WX(962), WY(486), Z("Room_09") + 100, 50, 60, 200,
          "Details_M2/Room_09", "П_Шкаф")
    wall_pipes("Room_09", z_list=(240,), diameter=0.4, sides="w")

    # ============ R13 грузовая шахта: рама + платформа + высокие трубы ============
    x0, y0, x1, y1 = rect("Room_13")
    for cx_ in (x0 + 12, x1 - 12):
        for cy_ in (y0 + 12, y1 - 12):
            spawn(cube, WX(cx_), WY(cy_), Z("Room_13") + 150, 20, 20, 300,
                  "System_M2/Room_13", "П_Шахта_стойка")
    spawn(cube, WX((x0 + x1) / 2), WY((y0 + y1) / 2), Z("Room_13") + 10,
          (x1 - x0 - 24) * PX, (y1 - y0 - 24) * PX, 20, "System_M2/Room_13", "П_Шахта_платформа")
    wall_pipes("Room_13", z_list=(280,), diameter=0.3, sides="w")

    # ============ R14 тоннель к жилому корпусу (11.9x8.1) ============
    wall_pipes("Room_14", z_list=(160,), diameter=0.8, sides="n")
    wall_pipes("Room_14", z_list=(240,), diameter=0.6, sides="s")
    cable_tray("Room_14", "n", z=300, width=0.3)
    spawn(cyl, WX(1090), WY(625), Z("Room_14") + 150, 0.5, 0.5, 0.5,
          "System_M2/Room_14", "П_Вентиль")
    vertical_pipe("Room_14", 1090, 625, Z("Room_14") + 150, Z("Room_14") + 300, 0.2)
    spawn(cube, WX(1050), WY(675), Z("Room_14") + 25, 50, 50, 50,
          "Details_M2/Room_14", "П_Ящик")
    spawn(cube, WX(1105), WY(670), Z("Room_14") + 40, 60, 50, 80,
          "Details_M2/Room_14", "П_Ящик")

    # ============ R10 склад химреагентов (22.3x15.8) ============
    # западные ряды горизонтальных бочек на поддонах
    for gy in (685, 725, 765, 805):
        spawn(cube, WX(320), WY(gy), Z("Room_10") + 8, 70, 200, 16,
              "Details_M2/Room_10", "П_Поддон")
        spawn(cyl, WX(320), WY(gy), Z("Room_10") + 55, 0.6, 0.6, 1.8,
              "Details_M2/Room_10", "П_Бочка_горизонтальная", rot=(90, 0, 0))
    # вертикальные баки и цилиндры
    for gy in (690, 742, 794):
        spawn(cyl, WX(378), WY(gy), Z("Room_10") + 125, 1.2, 1.2, 2.5,
              "Details_M2/Room_10", "П_Бак_вертикальный")
    for gy in (716, 768):
        spawn(cyl, WX(420), WY(gy), Z("Room_10") + 110, 0.8, 0.8, 2.2,
              "Details_M2/Room_10", "П_Цилиндр_вертикальный")
    # восточный пучок труб
    for gy in (680, 720, 760, 800):
        vertical_pipe("Room_10", 532, gy, Z("Room_10") + 40, Z("Room_10") + 320, 0.5)
    pipe_run("Room_10", (532, 670), (532, 810), 60, 0.6)
    # центр: стеллажи + опасные ящики
    for gy in (700, 762):
        spawn(cube, WX(465), WY(gy), Z("Room_10") + 75, 60, 180, 150,
              "Details_M2/Room_10", "П_Стеллаж")
    for i, gy in enumerate((795, 815)):
        spawn(cube, WX(440 + 50 * i), WY(gy), Z("Room_10") + 30, 50, 50, 60,
              "Details_M2/Room_10", "П_Ящик_опасный")
    wall_pipes("Room_10", z_list=(300,), diameter=0.4, sides="n")

    # ============ R10B: цистерна + щит + бочки + ящики ============
    spawn(cyl, WX(440), WY(885), Z("Room_10B") + 150, 1.8, 1.8, 3.0,
          "Details_M2/Room_10B", "П_Цистерна")
    spawn(cube, WX(316), WY(872), Z("Room_10B") + 60, 60, 40, 120,
          "Details_M2/Room_10B", "П_Щит")
    for bx, by in [(350, 930), (395, 940)]:
        spawn(cyl, WX(bx), WY(by), Z("Room_10B") + 45, 0.8, 0.8, 0.9,
              "Details_M2/Room_10B", "П_Бочка")
    for bx, by in [(330, 950), (370, 955), (410, 950)]:
        spawn(cube, WX(bx), WY(by), Z("Room_10B") + 25, 50, 50, 50,
              "Details_M2/Room_10B", "П_Ящик")
    vertical_pipe("Room_10B", 440, 872, Z("Room_10B") + 280, Z("Room_10B") + 320, 0.3)
    pipe_run("Room_10B", (440, 872), (440, 838), 300, 0.3)

    # ============ R11 насосная дренажной системы (23.2x15.3) ============
    # первый ряд: 4 насоса, подача с севера, отвод на южный коллектор
    for gx in (588, 648, 708, 768):
        spawn(cube, WX(gx), WY(700), Z("Room_11") + 10, 120, 90, 20,
              "System_M2/Room_11", "П_Насос_фундамент")
        spawn(cube, WX(gx), WY(700), Z("Room_11") + 45, 80, 60, 70,
              "System_M2/Room_11", "П_Насос_корпус")
        spawn(cyl, WX(gx), WY(700), Z("Room_11") + 115, 0.55, 0.55, 1.4,
              "System_M2/Room_11", "П_Насос_цилиндр")
        spawn(cyl, WX(gx), WY(668), Z("Room_11") + 45, 0.35, 0.35, 2.4,
              "System_M2/Room_11", "П_Насос_подача", rot=(90, 90, 0))
        spawn(cyl, WX(gx), WY(732), Z("Room_11") + 45, 0.35, 0.35, 2.4,
              "System_M2/Room_11", "П_Насос_отвод", rot=(90, 90, 0))
    # второй ряд поменьше
    for gx in (620, 680):
        spawn(cube, WX(gx), WY(762), Z("Room_11") + 8, 100, 80, 16,
              "System_M2/Room_11", "П_Насос_фундамент")
        spawn(cube, WX(gx), WY(762), Z("Room_11") + 40, 70, 55, 64,
              "System_M2/Room_11", "П_Насос_корпус")
    # сферический бак + коллектор
    sx_, sy_ = frac("Room_11", 0.86, 0.55)
    spawn(cyl, sx_, sy_, Z("Room_11") + 45, 0.4, 0.4, 0.9, "System_M2/Room_11", "П_Бак_стойка")
    spawn(sph, sx_, sy_, Z("Room_11") + 150, 1.5, 1.5, 1.5, "System_M2/Room_11", "П_Бак_сферический")
    x0, y0, x1, y1 = rect("Room_11")
    pipe_run("Room_11", (570, 735), (790, 735), 50, 0.6)
    for gx in (588, 648, 708, 768):
        vertical_pipe("Room_11", gx, 735, Z("Room_11") + 50, Z("Room_11") + 260, 0.3)
        spawn(cyl, WX(gx), WY(735), Z("Room_11") + 80, 0.4, 0.4, 0.4,
              "System_M2/Room_11", "П_Вентиль")
    wall_pipes("Room_11", z_list=(280,), diameter=0.6, sides="e")

    # ============ R12 технический коридор (18.7x16.2) ============
    for gy in (690, 740, 790):
        spawn(cube, WX(1005), WY(gy), Z("Room_12") + 100, 50, 60, 200,
              "Details_M2/Room_12", "П_Шкаф")
    spawn(cube, WX(1005), WY(835), Z("Room_12") + 90, 50, 30, 180,
          "Details_M2/Room_12", "П_Панель")
    cable_tray("Room_12", "n", z=260, width=0.35)
    cable_tray("Room_12", "s", z=260, width=0.35)
    # ярусы сегментами (северные двери x=880 и x=985, западная y=740, южная x=950)
    for z, d in ((140, 0.6), (220, 0.5)):
        pipe_run("Room_12", (820, 664), (868, 664), z, d)
        pipe_run("Room_12", (892, 664), (977, 664), z, d)
        pipe_run("Room_12", (820, 830), (930, 830), z, d)
        pipe_run("Room_12", (820, 664), (820, 725), z, d)
        pipe_run("Room_12", (820, 758), (820, 830), z, d)
        pipe_run("Room_12", (1018, 664), (1018, 830), z, d)
    for gy in (690, 770, 815):
        vertical_pipe("Room_12", 1018, gy, Z("Room_12") + 140, Z("Room_12") + 300, 0.25)
    for gy in (700, 790):
        spawn(cyl, WX(1018), WY(gy), Z("Room_12") + 160, 0.5, 0.5, 0.5,
              "System_M2/Room_12", "П_Вентиль")
    spawn(cube, WX(870), WY(808), Z("Room_12") + 40, 80, 50, 80,
          "Details_M2/Room_12", "П_Ящик_инструментальный")

    # ============ R15 очистной приёмок: вода + перила бассейна ============
    # (существующие объекты Room_15 не тронуты; вода трёх частей вокруг шахты
    # (618..692, 925..1045) и ограждение бассейна - по схеме "затоплен";
    # удаляются cleanup'ом по меткам П_Вода_/П_Бассейн_)
    for (wx0, wy0, wx1, wy1) in ((500, 885, 612, 1065), (698, 885, 780, 1065),
                                 (612, 1048, 698, 1065)):
        spawn(cube, WX((wx0 + wx1) / 2), WY((wy0 + wy1) / 2), Z("Room_15") + 25,
              (wx1 - wx0) * PX, (wy1 - wy0) * PX, 8,
              "Details_M2/Room_15", "П_Вода", mat_water)
    railing_line("Room_15", (500, 880), (640, 880), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (690, 880), (780, 880), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (500, 880), (500, 1060), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (780, 880), (780, 1060), 0, label="Бассейн_ограждение")
    railing_line("Room_15", (500, 1060), (780, 1060), 0, label="Бассейн_ограждение")
    stats["water"] += 3
    stats["rail"] += 5

    # ============ R16 аварийный выход к промзоне (20.1x18.9) ============
    end_py, top = stair_run("Room_16", 960, 955, 1, label="Лестница_аварийная")
    stair_side_rail("Room_16", 938, 955, 1, label="Лестница_ограждение")
    stair_side_rail("Room_16", 982, 955, 1, label="Лестница_ограждение")
    spawn(sph, WX(1018), WY(905), Z("Room_16") + 120, 0.5, 0.5, 0.5,
          "System_M2/Room_16", "П_Запорный_клапан")
    vertical_pipe("Room_16", 1018, 905, Z("Room_16") + 120, Z("Room_16") + 200, 0.15)
    spawn(cube, WX(840), WY(870), Z("Room_16") + 45, 50, 30, 90,
          "Details_M2/Room_16", "П_Щит_аварийный")
    spawn(cube, WX(880), WY(900), Z("Room_16") + 25, 50, 50, 50,
          "Details_M2/Room_16", "П_Ящик")
    spawn(cyl, WX(850), WY(990), Z("Room_16") + 45, 0.8, 0.8, 0.9,
          "Details_M2/Room_16", "П_Бочка")
    wall_pipes("Room_16", z_list=(240,), diameter=0.5, sides="e")


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    place_equipment()
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M2 objects placed: {stats}")


main()
