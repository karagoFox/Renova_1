# -*- coding: utf-8 -*-
"""
Освещение этажа -4 (заброшенный завод): светильники + споты + питающие кабели.
Запуск: в редакторе UE5 (Python Console / cmd), уровень L_Default_DevMap открыт.
Идемпотентно: чистит папку Generated_Level4_Lights_And_Wires.

Логика:
 1. Скан сеткой 300 см: трасса вниз (пол) и вверх (потолок) - без хардкода комнат.
 2. Потолочные лампы по индустриальной сетке 550 см, настенные в узких местах.
 3. Акценты над дверями/лестницами. Защита 350 см от существующего света.
 4. Состояния 65% рабочие / 20% аварийные / 15% разбитые (только меш).
 5. Тени у ~35%, VolumetricScattering 0.3, inverse square falloff.
"""
import unreal, math, random, json, os

# ---------- параметры ----------
LEVEL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap"
ROOT = "Generated_Level4_Lights_And_Wires"
X0, X1, Y0, Y1 = -1200.0, 5100.0, -400.0, 6050.0
STEP = 300.0
Z_TOP, Z_BOT, UP_DIST = 350.0, -400.0, 1200.0
GRID, SNAP, MIN_LAMP, PROTECT = 550.0, 170.0, 450.0, 350.0
MIN_HEIGHT = 250.0

MESH_CEIL = "/Game/UndergroundTunnel/Meshes/Props/SM_Light01a.SM_Light01a"
MESH_WALL = "/Game/UndergroundTunnel/Meshes/Props/SM_Light02b.SM_Light02b"
WIRE = "/Game/UndergroundTunnel/Meshes/Props/SM_ElectricalWire01a_Straight_100.SM_ElectricalWire01a_Straight_100"
PLAN_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m4_light_plan.json")

random.seed(404)
EAL = unreal.EditorLevelLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
counters = {}


def trace(x, y, z0, z1):
    hit = EAL.line_trace_single(
        unreal.Vector(x, y, z0), unreal.Vector(x, y, z1),
        True, [], unreal.Array(unreal.Actor), [])
    return hit


def cleanup():
    removed = 0
    for actor in EAS.get_all_level_actors():
        if str(actor.get_folder_path()).startswith(ROOT):
            actor.destroy_actor()
            removed += 1
    unreal.log("M4 lights cleanup: %d" % removed)


def scan():
    pts = []
    x = X0
    while x <= X1:
        y = Y0
        while y <= Y1:
            hit = trace(x, y, Z_TOP, Z_BOT)
            if hit and hit.impact_point:
                fz = hit.impact_point.z
                hit2 = trace(x, y, fz + 50, fz + 50 + UP_DIST)
                if hit2 and hit2.impact_point:
                    pts.append({"x": x, "y": y, "floor": fz, "ceil": hit2.impact_point.z})
            y += STEP
        x += STEP
    unreal.log("M4 scan points: %d" % len(pts))
    return pts


def existing_lights():
    res = []
    for actor in EAS.get_all_level_actors():
        if isinstance(actor, unreal.Light):
            loc = actor.get_actor_location()
            if loc.z < 400:
                res.append((loc.x, loc.y, loc.z))
    return res


def plan(pts, lights, poi):
    nodes = {}
    for p in pts:
        gx, gy = round(p["x"] / GRID) * GRID, round(p["y"] / GRID) * GRID
        d = math.hypot(p["x"] - gx, p["y"] - gy)
        if d <= SNAP and ((gx, gy) not in nodes or d < nodes[(gx, gy)][0]):
            nodes[(gx, gy)] = (d, p)
    cands = [v[1] for v in nodes.values()]
    cands = [p for p in cands
             if all(math.hypot(p["x"] - lx, p["y"] - ly) >= PROTECT or abs(p["ceil"] - lz) > 700
                    for lx, ly, lz in lights)]
    cands = [p for p in cands if p["ceil"] - p["floor"] >= MIN_HEIGHT]

    def dens(p):
        return sum(1 for q in pts
                   if abs(q["x"] - p["x"]) <= 600 and abs(q["y"] - p["y"]) <= 600
                   and math.hypot(q["x"] - p["x"], q["y"] - p["y"]) <= 600)
    cands.sort(key=lambda p: -dens(p))
    chosen = []
    for p in cands:
        if all(math.hypot(p["x"] - q["x"], p["y"] - q["y"]) >= MIN_LAMP for q in chosen):
            chosen.append(p)
    lamps = []
    for p in chosen:
        lamps.append({"x": p["x"], "y": p["y"], "floor": p["floor"], "ceil": p["ceil"],
                      "kind": "wall" if dens(p) < 12 else "ceil"})
    for d in poi:  # акценты над дверями/лестницами
        best = None
        for p in pts:
            dist = math.hypot(p["x"] - d[0], p["y"] - d[1])
            if dist <= 320 and (best is None or dist < best[0]):
                best = (dist, p)
        if best and all(math.hypot(best[1]["x"] - q["x"], best[1]["y"] - q["y"]) >= 250
                        for q in lamps):
            lamps.append({"x": best[1]["x"], "y": best[1]["y"], "floor": best[1]["floor"],
                          "ceil": best[1]["ceil"], "kind": "accent"})
    for L in lamps:
        r = random.random()
        if L["kind"] == "accent":
            L["state"] = "emergency" if r < 0.6 else ("working" if r < 0.85 else "broken")
        else:
            L["state"] = "working" if r < 0.65 else ("emergency" if r < 0.85 else "broken")
        L["tilt"] = round(random.uniform(3, 8), 1) if random.random() < 0.15 else 0.0
        L["yaw"] = random.choice([0, 90, 180, 270])
        L["shadow"] = random.random() < 0.35
    return lamps


def poi_points():
    res = []
    for actor in EAS.get_all_level_actors():
        name = actor.get_actor_label().lower()
        if any(k in name for k in ("bp_door", "stairs", "лестн")):
            loc = actor.get_actor_location()
            if loc.z < 400:
                res.append((loc.x, loc.y, loc.z))
    return res


def spawn(asset_path, x, y, z, pitch=0.0, yaw=0.0, roll=0.0, s=1.0, sx=None, label="", folder=""):
    asset = unreal.load_asset(asset_path)
    actor = EAL.spawn_actor_from_object(
        asset, unreal.Vector(x, y, z),
        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
    if not actor:
        return None
    actor.set_actor_scale3d(unreal.Vector(sx or s, s, s))
    if label:
        actor.set_actor_label(label)
    actor.set_folder_path("%s/%s" % (ROOT, folder))
    return actor


def nearest_wall(x, y, z):
    best = None
    for yaw, dx, dy in ((0, 1, 0), (90, 0, 1), (180, -1, 0), (270, 0, -1)):
        hit = trace(x, y, z, x + dx * 650, y + dy * 650, z)
        if hit and hit.impact_point:
            d = math.hypot(hit.impact_point.x - x, hit.impact_point.y - y)
            if 35 < d < 620 and (best is None or d < best[0]):
                best = (d, yaw, dx, dy)
    return best


def place(L, n):
    kind, state = L["kind"], L["state"]
    x, y, ceil = L["x"], L["y"], L["ceil"]
    if kind == "ceil":
        mz, spot_z = ceil - 30.0, ceil - 45.0
        spawn(MESH_CEIL, x, y, mz, pitch=L["tilt"], yaw=L["yaw"], s=2.5,
              label="Л4_Светильник_%03d" % n, folder="Lamps")
    else:
        w = nearest_wall(x, y, ceil - 90.0)
        if w:
            d, yaw, dx, dy = w
            x, y = x + dx * (d - 12.0), y + dy * (d - 12.0)
            face_yaw = (yaw + 180) % 360
        else:
            face_yaw = L["yaw"]
        mz, spot_z = ceil - 95.0, ceil - 110.0
        spawn(MESH_WALL, x, y, mz, pitch=L["tilt"], yaw=face_yaw, s=2.0,
              label="Л4_Бра_%03d" % n, folder="Lamps")
    if state != "broken":
        light = EAL.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, spot_z),
                                           unreal.Rotator(pitch=-90.0 + L["tilt"]))
        if light:
            lc = light.light_component
            if state == "working":
                lc.set_intensity(12.0)
                lc.set_attenuation_radius(750.0)
                lc.set_editor_property("temperature", 3400.0)
            else:
                lc.set_intensity(3.5)
                lc.set_attenuation_radius(500.0)
                lc.set_editor_property("temperature", 6000.0 if n % 2 == 0 else 2200.0)
            lc.set_editor_property("bUseTemperature".lower() if False else "bUseTemperature", True)
            lc.set_editor_property("bUseInverseSquaredFalloff", True)
            lc.set_editor_property("OuterConeAngle".lower() if False else "OuterConeAngle", 70.0)
            lc.set_editor_property("InnerConeAngle", 50.0)
            lc.set_editor_property("CastShadows".lower() if False else "CastShadows",
                                   bool(L["shadow"]) and state == "working")
            lc.set_editor_property("VolumetricScatteringIntensity", 0.3)
            light.set_actor_label("Л4_Свет_%03d" % n)
            light.set_folder_path("%s/Lights" % ROOT)
    w = nearest_wall(x, y, spot_z + 20.0)
    if w:
        d, yaw, dx, dy = w
        spawn(WIRE, x, y, spot_z + 20.0, yaw=yaw, sx=d / 100.0,
              label="Л4_Кабель_%03d" % n, folder="Wires")


def main():
    EAL.load_level(LEVEL)
    cleanup()
    pts = scan()
    lamps = plan(pts, existing_lights(), poi_points())
    unreal.log("M4 lamps planned: %d" % len(lamps))
    for i, L in enumerate(lamps, 1):
        place(L, i)
    EAL.save_current_level()
    unreal.log("M4 lights done: %d" % len(lamps))


main()
