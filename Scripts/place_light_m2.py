# Свет этажа -2: промышленные потолочные светильники по комнатам.
# Сухие комнаты - тёплый белый, R15 (затопленный приёмок) - холодный бирюзовый.
# Эпицентр на -2 владелец не назначал - красных акцентов нет.
# Сетка 1 светильник на ~9x9 м, z = пол (1110) + 3.4 м = 1450 (потолок 1590).
# Интенсивность <= 20 (правило владельца): малые комнаты 12-15, большие 18-20.
# Идемпотентно: чистит только Lighting_M2.
import unreal
import json
import os
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, "layouts", "floor_minus2.json"), encoding="utf-8") as f:
    L = json.load(f)
Z0 = 1110  # ходовая поверхность -2 (верх плиты 1080..1110); L["z0"]=1020 устарело
PX = L["scale_m_per_px"] * 100.0
SP = L["spawn"]["plan_px"]
SW = L["spawn"]["world"]
WX = lambda px: (px - SP[0]) * PX + SW[0]
WY = lambda py: (py - SP[1]) * PX + SW[1]
ROOMS = {r["name"]: r for r in L["rooms"]}

WET = {"Room_15"}

counters = {}
n_lights = 0


def cleanup():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = 0
    for actor in sub.get_all_level_actors():
        if str(actor.get_folder_path()).startswith("Lighting_M2"):
            actor.destroy_actor()
            removed += 1
    unreal.log(f"M2 light cleanup: removed {removed}")


def light(room, x, y, z, color, intensity, radius, label="Н_Свет"):
    global n_lights
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
        unreal.PointLight, unreal.Vector(x, y, z))
    if not actor:
        unreal.log_error(f"Light spawn failed: {room}")
        return
    lc = actor.light_component
    lc.set_intensity(intensity)
    lc.set_light_color(unreal.LinearColor(color[0] / 255.0, color[1] / 255.0,
                                          color[2] / 255.0, 1.0))
    lc.set_attenuation_radius(radius)
    n = counters.get(label, 0) + 1
    counters[label] = n
    actor.set_actor_label(f"{label}_{n:02d}")
    actor.set_folder_path(f"Lighting_M2/{room}")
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
        intensity = 18 if max(w_m, d_m) > 12 else 14
        radius = max(w_m, d_m) * 100 * 0.85 + 350
        for i in range(nx):
            for j in range(ny):
                fx = (i + 0.5) / nx
                fy = (j + 0.5) / ny
                x = WX(r["x0"] + (r["x1"] - r["x0"]) * fx)
                y = WY(r["y0"] + (r["y1"] - r["y0"]) * fy)
                light(name, x, y, Z0 + 340, color, intensity, radius)
    # холодный акцент над водой R15 (очистной приёмок, затоплен)
    light("Room_15", WX(556), WY(975), Z0 + 250, (90, 200, 220), 15, 800, "Н_Свет_бассейн")
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    unreal.log(f"M2 lights placed: {n_lights}")


main()
