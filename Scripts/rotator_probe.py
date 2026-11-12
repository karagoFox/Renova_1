# РЕШАЮЩИЙ ТЕСТ семантики unreal.Rotator: спавним 3 цилиндра с известными
# позиционными аргументами и читаем поворот обратно. Удаляем за собой.
import unreal

cyl = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cylinder")
base_x, base_y = -50000.0, -50000.0  # подальше от уровня
probes = [(90, 0, 0), (0, 90, 0), (0, 0, 90)]
actors = []
for i, rot in enumerate(probes):
    a = unreal.EditorLevelLibrary.spawn_actor_from_object(
        cyl, unreal.Vector(base_x + i * 500, base_y, 0), unreal.Rotator(*rot))
    a.set_actor_scale3d(unreal.Vector(1, 1, 4))
    r = a.get_actor_rotation()
    unreal.log(f"PROBE rot_in={rot} -> pitch={r.pitch} yaw={r.yaw} roll={r.roll}")
    actors.append(a)

for a in actors:
    a.destroy_actor()
unreal.log("PROBE done")
