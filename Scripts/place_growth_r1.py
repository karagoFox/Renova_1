import unreal
import random
import math

LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
SPHERE = "/Engine/BasicShapes/Sphere"

MAT_SLIME = "/Game/WaterMaterials/Materials/M_PondScum"
MAT_RED = "/Game/MY_Content/Materials/M_Growth_Red"
MAT_YELLOW = "/Game/MY_Content/Materials/M_Growth_Yellow"
MAT_PALE = "/Game/MY_Content/Materials/M_Growth_Pale"

random.seed(20261102)

# Внутренние границы R1 (см) и высоты
FACE_W, FACE_E = -540.0, 610.0
FACE_S, FACE_N = 1505.0, 2325.0
Z_FLOOR, Z_CEIL = 0.0, 445.0
R = 50.0  # радиус базовой сферы (см)

# Зона перед дверью в R13 (проём x 302-522 на y=2340) - держим свободной
DOOR_CLEAR = (260.0, 560.0, 2230.0, 2340.0)  # xmin, xmax, ymin, ymax


def in_door_clear(x, y, margin=0.0):
    x0, x1, y0, y1 = DOOR_CLEAR
    return (x0 - margin) <= x <= (x1 + margin) and (y0 - margin) <= y <= (y1 + margin)


def load_mat(path, fallback=None):
    mat = unreal.EditorAssetLibrary.load_asset(path)
    if mat is None:
        unreal.log_error(f"Material not found: {path}")
        mat = fallback
    return mat


mesh_asset = unreal.EditorAssetLibrary.load_asset(SPHERE)
mat_slime = load_mat(MAT_SLIME)
mat_red = load_mat(MAT_RED)
mat_yellow = load_mat(MAT_YELLOW)
mat_pale = load_mat(MAT_PALE)

counters = {}
placed = {"slime": 0, "patina": 0, "clutch_mass": 0, "shell": 0, "egg": 0}


def spawn(x, y, z, sx, sy, sz, material, folder, prefix):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_object(
        mesh_asset, unreal.Vector(x, y, z), unreal.Rotator(0, 0, 0))
    if not actor:
        unreal.log_error(f"Spawn failed: {prefix} at {(x, y, z)}")
        return None
    actor.set_actor_scale3d(unreal.Vector(sx, sy, sz))
    n = counters.get(prefix, 0) + 1
    counters[prefix] = n
    actor.set_actor_label(f"{prefix}_{n:02d}")
    actor.set_folder_path(folder)
    if material:
        for c in actor.get_components_by_class(unreal.StaticMeshComponent):
            c.set_material(0, material)
    return actor


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    old_labels = {"К01_Нарост_1", "К01_Нарост_2", "К01_Яйца"}
    removed = 0
    for actor in sub.get_all_level_actors():
        label = actor.get_actor_label()
        folder = str(actor.get_folder_path())
        if label in old_labels or folder.startswith("Growth/Room_01"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"Growth cleanup: removed {removed} actors")


def place_slime():
    folder = "Growth/Room_01/01_Slime"
    puddles = [
        (-480, 1560, 3.2, 2.4, 0.06),
        (540, 1560, 2.6, 2.0, 0.05),
        (-470, 2260, 3.0, 2.2, 0.06),
        (580, 2245, 1.6, 1.3, 0.05),
        (-320, 1525, 2.2, 1.4, 0.05),
        (60, 1515, 2.8, 1.6, 0.06),
        (300, 1530, 2.0, 1.3, 0.05),
        (520, 1900, 1.8, 1.2, 0.05),
        (-530, 1900, 1.6, 1.2, 0.05),
        (170, 2300, 1.4, 1.1, 0.04),
    ]
    for x, y, sx, sy, sz in puddles:
        if in_door_clear(x, y, margin=80):
            unreal.log_error(f"Slime skipped (door zone): {(x, y)}")
            continue
        spawn(x, y, R * sz, sx, sy, sz, mat_slime, folder, "К01_Слизь")
        placed["slime"] += 1


def place_patina():
    folder = "Growth/Room_01/02_Patina"
    # Кластеры в углах и вдоль стен: (якорь на стене, нормаль в комнату, тангенс вдоль стены)
    clusters = [
        # NE угол: восточная стена севернее дверной зоны + северная стена правее проёма
        ((FACE_E, 2240), (-1, 0), (0, 1)),
        ((585, FACE_N), (0, -1), (1, 0)),
        # NW угол
        ((FACE_W, 2260), (1, 0), (0, 1)),
        ((FACE_W, 2180), (1, 0), (0, 1)),
        ((-480, FACE_N), (0, -1), (1, 0)),
        # SW угол
        ((FACE_W, 1560), (1, 0), (0, 1)),
        ((-460, FACE_S), (0, 1), (1, 0)),
        # SE угол
        ((FACE_E, 1580), (-1, 0), (0, 1)),
        ((560, FACE_S), (0, 1), (1, 0)),
        # середины стен
        ((100, FACE_S), (0, 1), (1, 0)),
        ((FACE_W, 2000), (1, 0), (0, 1)),
        ((FACE_E, 1800), (-1, 0), (0, 1)),
    ]
    for anchor, normal, tangent in clusters:
        ax, ay = anchor
        nx, ny = normal
        tx, ty = tangent
        # 3 нароста, врастающих в стену
        for _ in range(3):
            off_t = random.uniform(-110, 110)
            s_wall = random.uniform(0.35, 0.65)   # толщина из стены
            s_tan = random.uniform(0.5, 1.0)      # вдоль стены
            s_vert = random.uniform(0.6, 1.3)     # по вертикали
            x = ax + tx * off_t + nx * (R * s_wall * 0.45)
            y = ay + ty * off_t + ny * (R * s_wall * 0.45)
            z = random.uniform(40, 320)
            sx, sy = (s_wall, s_tan) if nx != 0 else (s_tan, s_wall)
            if in_door_clear(x, y, margin=40):
                continue
            spawn(x, y, z, sx, sy, s_vert, mat_red, folder, "К01_Налёт")
            placed["patina"] += 1
        # 2 комка у основания стены
        for _ in range(2):
            off_t = random.uniform(-120, 120)
            depth = random.uniform(40, 110)
            sx = random.uniform(0.45, 0.9)
            sz = random.uniform(0.3, 0.6)
            sy = random.uniform(0.45, 0.9)
            x = ax + tx * off_t + nx * depth
            y = ay + ty * off_t + ny * depth
            if in_door_clear(x, y, margin=40):
                continue
            spawn(x, y, R * sz * 0.7, sx, sy, sz, mat_red, folder, "К01_Налёт")
            placed["patina"] += 1
        # 1 нарост на стыке стены с потолком
        off_t = random.uniform(-80, 80)
        s_c = random.uniform(0.4, 0.7)
        x = ax + tx * off_t + nx * (R * s_c * 0.5)
        y = ay + ty * off_t + ny * (R * s_c * 0.5)
        z = Z_CEIL - R * s_c * 0.5
        sx, sy = (s_c, s_c * 1.2) if nx != 0 else (s_c * 1.2, s_c)
        spawn(x, y, z, sx, sy, s_c * 0.6, mat_red, folder, "К01_Налёт")
        placed["patina"] += 1


def place_clutch():
    folder = "Growth/Room_01/03_Clutch"
    # (x, y, кол-во икринок) - кладки почти пустые, как просил владелец
    clutches = [
        (-455, 2245, 2),
        (-455, 1585, 2),
        (545, 1585, 4),
        (580, 2225, 2),
        (150, 1560, 3),
    ]
    for cx, cy, egg_count in clutches:
        if in_door_clear(cx, cy, margin=80):
            unreal.log_error(f"Clutch skipped (door zone): {(cx, cy)}")
            continue
        # основная масса: 1-2 крупных комка
        lumps = 2 if egg_count >= 3 else 1
        mass_top = 0.0
        for i in range(lumps):
            sx = random.uniform(0.9, 1.25)
            sy = random.uniform(0.8, 1.1)
            sz = random.uniform(0.5, 0.7)
            x = cx + random.uniform(-45, 45)
            y = cy + random.uniform(-45, 45)
            z = R * sz * 0.8
            spawn(x, y, z, sx, sy, sz, mat_red, folder, "К01_Кладка")
            placed["clutch_mass"] += 1
            mass_top = max(mass_top, R * sz * 1.6)
        # пустые оболочки - визуально кладка опустошена
        for _ in range(random.randint(2, 3)):
            sx = random.uniform(0.3, 0.5)
            sy = random.uniform(0.3, 0.45)
            sz = random.uniform(0.16, 0.26)
            ang = random.uniform(0, 6.283)
            rad = random.uniform(30, 80)
            x = cx + rad * math.cos(ang)
            y = cy + rad * math.sin(ang)
            z = mass_top * random.uniform(0.55, 0.9)
            spawn(x, y, z, sx, sy, sz, mat_pale, folder, "К01_Пустая_оболочка")
            placed["shell"] += 1
        # икринки желтые, на вершине массы
        for _ in range(egg_count):
            s = random.uniform(0.16, 0.24)
            ang = random.uniform(0, 6.283)
            rad = random.uniform(0, 55)
            x = cx + rad * math.cos(ang)
            y = cy + rad * math.sin(ang)
            z = mass_top * random.uniform(0.7, 1.0) + R * s * 0.5
            spawn(x, y, z, s, s, s * 1.15, mat_yellow, folder, "К01_Икринка")
            placed["egg"] += 1


def main():
    unreal.EditorLevelLibrary.load_level(LEVEL)
    cleanup()
    place_slime()
    place_patina()
    place_clutch()
    level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    level_editor.save_current_level()
    unreal.log(f"Growth R1 placed: {placed}")


main()
