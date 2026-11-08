import unreal
import math

LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
BASIC = {"cube": "/Engine/BasicShapes/Cube", "cylinder": "/Engine/BasicShapes/Cylinder",
         "sphere": "/Engine/BasicShapes/Sphere", "plane": "/Engine/BasicShapes/Plane"}


def spawn(shape, loc, scale, rot=(0, 0, 0), name="Obj", folder="System"):
    asset = unreal.EditorAssetLibrary.load_asset(BASIC[shape])
    a = unreal.EditorLevelLibrary.spawn_actor_from_object(asset, unreal.Vector(*loc), unreal.Rotator(*rot))
    if a:
        a.set_actor_scale3d(unreal.Vector(*scale))
        a.set_actor_label(name)
        a.set_folder_path(folder)


def pipe(p1, p2, radius, name, folder):
    dx, dy, dz = (p2[i] - p1[i] for i in range(3))
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1:
        return
    mid = [(p1[i] + p2[i]) / 2 for i in range(3)]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, math.sqrt(dx * dx + dy * dy)))
    # Unreal Rotator: (Pitch, Yaw, Roll); цилиндр изначально направлен по Z.
    spawn("cylinder", mid, (radius * 2, radius * 2, length / 100), (pitch, yaw, 0), name, folder)


def pipe_run(points, radius, name, folder):
    """Трасса по точкам с шарнирными отводами на изгибах."""
    for i in range(len(points) - 1):
        pipe(points[i], points[i + 1], radius, f"{name}_участок_{i+1}", folder)
    for i, p in enumerate(points[1:-1], 1):
        spawn("sphere", p, (radius * 2.2, radius * 2.2, radius * 2.2), name=f"{name}_отвод_{i}", folder=folder)


def railing(points, z, name, folder):
    """Перила по ломаной: стойки через 150 см, две горизонтальные трубы."""
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        seg = math.hypot(x2 - x1, y2 - y1)
        n = max(1, round(seg / 150))
        for k in range(n + 1):
            t = k / n
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            spawn("cube", (x, y, z + 55), (0.06, 0.06, 1.1), name=f"{name}_стойка_{i}_{k}", folder=folder)
        pipe((x1, y1, z + 110), (x2, y2, z + 110), 0.035, f"{name}_верх_{i}", folder)
        pipe((x1, y1, z + 55), (x2, y2, z + 55), 0.025, f"{name}_середина_{i}", folder)


def crate_stack(x, y, z, nx, ny, nz, name, folder):
    for ix in range(nx):
        for iy in range(ny):
            for iz in range(nz):
                spawn("cube", (x + ix * 95, y + iy * 75, z + 35 + iz * 72), (0.9, 0.7, 0.7),
                      name=f"{name}_{ix}{iy}{iz}", folder=folder)


def barrels_row(x, y, z, count, name, folder, step=85):
    for i in range(count):
        spawn("cylinder", (x + i * step, y, z + 50), (0.7, 0.7, 1.0), name=f"{name}_{i}", folder=folder)


def pump(x, y, z, name, folder, radius=0.8, height=2.0):
    spawn("cylinder", (x, y, z + height * 50), (radius * 2, radius * 2, height), name=name, folder=folder)
    # фланец сверху
    spawn("cylinder", (x, y, z + height * 100 + 10), (radius * 1.2, radius * 1.2, 0.2),
          name=f"{name}_фланец", folder=folder)


# ---------- 0. Удалить случайную засыпку и прежнюю версию системы ----------
unreal.EditorLevelLibrary.load_level(LEVEL)
removed_density = 0
removed_system = 0
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    folder = str(a.get_folder_path())
    if folder.startswith("Density") or folder.startswith("System"):
        unreal.EditorLevelLibrary.destroy_actor(a)
        if folder.startswith("Density"):
            removed_density += 1
        else:
            removed_system += 1
unreal.log(f"Density removed: {removed_density}; old System removed: {removed_system}")

# ---------- 1. НАСОСНАЯ (R10): ряд насосов + коллектор + баки ----------
F = "System/Room_10"
z = -45
# коллектор Ø1.0 м за рядом насосов
pipe_run([(1800, 3100, 150), (3200, 3100, 150)], 0.5, "К10_Коллектор", F)
for i, px in enumerate((2000, 2500, 3000)):
    spawn("cube", (px, 3200, z + 15), (2.0, 1.6, 0.3), name=f"К10_Фундамент_{i}", folder=F)
    pump(px, 3200, z + 30, f"К10_Насос_{i}", F, radius=0.9, height=2.0)
    # стояк от коллектора к насосу
    pipe_run([(px, 3100, 150), (px, 3100, 60), (px, 3200, 60)], 0.3, f"К10_Подача_{i}", F)
    spawn("cube", (px, 3100, 120), (0.4, 0.4, 0.4), name=f"К10_Задвижка_{i}", folder=F)
# два горизонтальных бака у восточной стены
for i, py in enumerate((3000, 3700)):
    spawn("cylinder", (3400, py, z + 125), (2.5, 2.5, 5.0), (90, 0, 0), f"К10_Бак_{i}", F)
    pipe_run([(3400, py, z + 100), (3200, py, z + 100), (3200, 3100, 150)], 0.25, f"К10_Бак_обвязка_{i}", F)
# штабель ящиков в углу + ряд бочек
crate_stack(1600, 3850, z, 2, 2, 2, "К10_Ящики", F)
barrels_row(1650, 3750, z, 4, "К10_Бочки", F)

# ---------- 2. ЦЕНТРАЛЬНЫЙ ОТСТОЙНИК (R6): перила по окружности + радиальные трубы ----------
F = "System/Room_06"
cx, cy, z = 1860, 1625, -45
R = 950
# перила 16 сегментов с разрывами на 4 мостика (0/90/180/270 град)
for k in range(16):
    a1 = math.radians(k * 22.5)
    a2 = math.radians((k + 1) * 22.5)
    mid = (a1 + a2) / 2
    if min(abs(math.sin(mid)), abs(math.cos(mid))) < 0.2:
        continue  # разрыв у мостика
    railing([(cx + R * math.cos(a1), cy + R * math.sin(a1)),
             (cx + R * math.cos(a2), cy + R * math.sin(a2))], z, f"К06_Перила_{k}", F)
# центральный стояк
pipe_run([(cx, cy, -95), (cx, cy, 400)], 0.4, "К06_Стояк", F)
# 4 насоса по диагоналям + радиальные трубы к стояку
for k in range(4):
    ang = math.radians(45 + k * 90)
    px, py = cx + 600 * math.cos(ang), cy + 600 * math.sin(ang)
    pump(px, py, -95, f"К06_Насос_{k}", F)
    pipe_run([(px, py, 0), (px, py, 100), (cx, cy, 100)], 0.2, f"К06_Радиус_{k}", F)

# ---------- 3. РЕЗЕРВУАР СТОЧНЫХ ВОД (R3): перила по периметру + баки ----------
F = "System/Room_03"
z = 30
# Разрыв 3 м на южном входе (x~3335), чтобы перила не перекрывали проход.
railing([(2265, -265), (3185, -265)], z, "К03_Перила_юг_1", F)
railing([(3485, -265), (3865, -265), (3865, 635), (2265, 635), (2265, -265)], z, "К03_Перила", F)
for i, px in enumerate((2700, 3400)):
    spawn("cylinder", (px, 450, z + 120), (2.4, 2.4, 4.0), (90, 0, 0), f"К03_Бак_{i}", F)
    pipe_run([(px, 450, z + 80), (px, 450, z + 200), (3065, 185, z + 200)], 0.2, f"К03_Обвязка_{i}", F)

# ---------- 4. ФИЛЬТРАЦИОННАЯ (R4): три фильтра и общая обвязка ----------
F = "System/Room_04"
z = 55
pipe_run([(4240, 1300, 200), (4840, 1300, 200)], 0.3, "К04_Коллектор", F)
for i, px in enumerate((4240, 4540, 4840)):
    pump(px, 1495, z, f"К04_Фильтр_{i}", F, radius=1.0, height=3.0)
    pipe_run([(px, 1300, 200), (px, 1495, 200), (px, 1495, z + 120)], 0.2, f"К04_Подача_{i}", F)
    spawn("cube", (px, 1350, 200), (0.3, 0.3, 0.3), name=f"К04_Вентиль_{i}", folder=F)
crate_stack(4900, 1800, z, 2, 1, 2, "К04_Ящики", F)

# ---------- 5. РАСПРЕДЕЛИТЕЛЬНЫЙ УЗЕЛ (R5): стояки по углам ----------
F = "System/Room_05"
z = 55
for k, (px, py) in enumerate(((3365, 1685), (3765, 1685), (3365, 2085), (3765, 2085))):
    pipe_run([(px, py, z), (px, py, 300), (3565, 1885, 300)], 0.2, f"К05_Стояк_{k}", F)
    spawn("cube", (px, py, 150), (0.35, 0.35, 0.35), name=f"К05_Задвижка_{k}", folder=F)
barrels_row(3300, 2150, z, 3, "К05_Бочки", F)

# ---------- 6. ТОННЕЛЬ ОБСЛУЖИВАНИЯ (R7): перила вдоль канала + трассы ----------
F = "System/Room_07"
z = 30
railing([(3900, 2800), (3900, 4000)], z, "К07_Перила_З", F)
railing([(4450, 2800), (4450, 4000)], z, "К07_Перила_В", F)
pipe_run([(3850, 2800, 250), (3850, 4000, 250)], 0.25, "К07_Трасса_1", F)
pipe_run([(3850, 2800, 320), (3850, 4000, 320)], 0.15, "К07_Трасса_2", F)
crate_stack(4350, 3900, z, 1, 2, 2, "К07_Ящики", F)

# ---------- 7. ДРЕНАЖНЫЙ КАНАЛ (R8): перила + трасса ----------
F = "System/Room_08"
z = -5
railing([(4250, 4500), (4250, 5450)], z, "К08_Перила_З", F)
railing([(4680, 4500), (4680, 5450)], z, "К08_Перила_В", F)
pipe_run([(4700, 4500, 250), (4700, 5450, 250), (4700, 5450, 100)], 0.25, "К08_Трасса", F)

# ---------- 8. ЗАТОПЛЕННЫЙ КОРИДОР (R11): перила вдоль настила ----------
F = "System/Room_11"
z = -145
railing([(455, 5000), (455, 5600)], z, "К11_Перила", F)
pipe_run([(400, 5000, 200), (400, 5600, 200)], 0.2, "К11_Трасса", F)

# ---------- 9. БАССЕЙН ТЕХВОДЫ (R12): перила + обвязка насосов по углам ----------
F = "System/Room_12"
z = -45
# Разрыв 3 м на восточном входе (y~3790), остальные края защищены.
railing([(-500, 2900), (900, 2900), (900, 3640)], z, "К12_Перила_юг", F)
railing([(900, 3940), (900, 4700), (-500, 4700), (-500, 2900)], z, "К12_Перила_север", F)
for k, (px, py) in enumerate(((-405, 3290), (795, 4290), (-405, 4290), (795, 3290))):
    pump(px, py, z, f"К12_Насос_{k}", F, radius=0.7, height=1.6)
    pipe_run([(px, py, z + 80), (px, py, 200), (195, 3790, 200)], 0.2, f"К12_Обвязка_{k}", F)

# ---------- 10. КАМЕРА ОТСТОЯ (R1): перила вокруг цилиндра ----------
F = "System/Room_01"
cx, cy, z = 100, 2100, 0
for k in range(12):
    a1 = math.radians(k * 30 + 15)
    a2 = math.radians((k + 1) * 30 + 15)
    if k == 6:
        continue  # вход
    railing([(cx + 450 * math.cos(a1), cy + 450 * math.sin(a1)),
             (cx + 450 * math.cos(a2), cy + 450 * math.sin(a2))], z, f"К01_Перила_{k}", F)
pipe_run([(100, 2100, 300), (100, 1600, 300), (-300, 1600, 300), (-300, 1600, 0)], 0.25, "К01_Трасса", F)

# ---------- 11. КАБЕЛЬНАЯ ГАЛЕРЕЯ (R13): ряды ящиков + кабельный пучок ----------
F = "System/Room_13"
z = -45
crate_stack(-500, 2450, z, 3, 1, 2, "К13_Ящики", F)
for i, zz in enumerate((140, 160, 180)):
    pipe_run([(-600, 2750, zz), (600, 2750, zz)], 0.04, f"К13_Кабель_{i}", F)

# ---------- 12. СКЛАД СПИСАННОГО (R14): штабеля и ряды ----------
F = "System/Room_14"
z = -45
crate_stack(-500, 1350, z, 2, 2, 3, "К14_Штабель_1", F)
crate_stack(-500, 1900, z, 2, 1, 2, "К14_Штабель_2", F)
crate_stack(250, 1350, z, 1, 2, 2, "К14_Штабель_3", F)
barrels_row(-200, 1950, z, 4, "К14_Бочки", F)

# ---------- 13. ОБРУШИВШИЙСЯ КОРИДОР (R9): сломанные трубы у завала ----------
F = "System/Room_09"
pipe_run([(2400, 4700, 150), (2800, 4900, 120)], 0.3, "К09_Облом_трубы_1", F)
pipe_run([(3100, 5300, 80), (3400, 5500, 40)], 0.25, "К09_Облом_трубы_2", F)

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
unreal.log("Structured system placement done. Level saved.")
