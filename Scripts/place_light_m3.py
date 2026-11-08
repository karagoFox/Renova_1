# Свет этажа -3: промышленные потолочные светильники по комнатам.
# Сухие комнаты - тёплый белый, мокрые/каналы - холодный зеленоватый,
# R16 (эпицентр заражения) - красные акценты. Идемпотентно: чистит Lighting_M3.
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

WET = {"Room_02T", "Room_02", "Room_07", "Room_10", "Corr_1015",
       "Room_05", "Room_09", "Room_16"}

counters = {}
n_lights = 0


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        f = str(actor.get_folder_path())
        if f.startswith("Lighting_M3"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M3 light cleanup: removed {removed}")


def light(room, x, y, z, color, intensity, radius, label="Н_Свет"):
    global n_lights
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PointLight, unreal.Vector(x, y, z))
    if not actor:
        unreal.log_error(f"Light spawn failed: {room}")
        return
    lc = actor.light_component
    lc.set_intensity(intensity)
    lc.set_light_color(unreal.LinearColor(color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 1.0))
    lc.set_attenuation_radius(radius)
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
    actor.set_folder_path(f"Lighting_M3/{room}")
    n_lights += 1


def main():
    unreal.EditorLevelLibrary.load_level(L["level"])
    cleanup()
    for name, r in ROOMS.items():
        w_m = (r["x1"] - r["x0"]) * PX / 100.0
        d_m = (r["y1"] - r["y0"]) * PX / 100.0
        nx = max(1, math.ceil(w_m / 9))
        ny = max(1, math.ceil(d_m / 9))
        color = (150, 220, 200) if name in WET else (255, 222, 178)
        intensity = 2200 if max(w_m, d_m) > 12 else 1500
        radius = max(w_m, d_m) * 100 * 0.85 + 350
        for i in range(nx):
            for j in range(ny):
                fx = (i + 0.5) / nx
                fy = (j + 0.5) / ny
                x = WX(r["x0"] + (r["x1"] - r["x0"]) * fx)
                y = WY(r["y0"] + (r["y1"] - r["y0"]) * fy)
                light(name, x, y, Z0 + 340, color, intensity, radius)
    # красные акценты эпицентра R16 (юго-восток, по референсу)
    r = ROOMS["Room_16"]
    for fx, fy in [(0.8, 0.8), (0.9, 0.55)]:
        x = WX(r["x0"] + (r["x1"] - r["x0"]) * fx)
        y = WY(r["y0"] + (r["y1"] - r["y0"]) * fy)
        light("Room_16", x, y, Z0 + 120, (255, 60, 35), 1600, 700, "Н_Свет_аварийный")
    # холодный акцент над бассейном R10
    r = ROOMS["Room_10"]
    x = WX((r["x0"] + r["x1"]) / 2)
    y = WY((r["y0"] + r["y1"]) / 2)
    light("Room_10", x, y, Z0 + 250, (90, 200, 220), 1400, 800, "Н_Свет_бассейн")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M3 lights placed: {n_lights}")


main()
