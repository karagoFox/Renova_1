# -*- coding: utf-8 -*-
"""Стенные ярусы −4 на моделях UndergroundTunnel (разнообразие по комнатам).

Заменяет прямые PipesKit pipe02 на сегменты SM_Pipe* с родными фитингами
и скобками. Только стены с runs из pipes_m4_v2_config.json; R9 (АМ_09_*)
и зона владельцы в R10 (10_*) не трогаем.

Семейства (калибровка Scripts/calib_ut.json):
  SM_Pipe01a_*: Ø40, сегменты 50см/1м/2м/4м вдоль +Y от пивота (1м=100.4см),
    joint_90elbow 70x70, ц.офс.(-15,+35); joint_tjunc 45x50 (-2.5,0);
    bracket_A 39x5x67 (0,0.4,16.5); cap 40x6x40 (0,3,0)
  SM_Pipe02a_*: Ø30 (1м=100.0), elbow 65x65 (-17.5,32.5), tjunc 40x50 (-5,0)
  SM_Pipe02b_*: Ø20 | SM_Pipe03a_*: Ø11 (tonкая, кабель)

Раскладка семейств по комнатам (естественное разнообразие):
  03: 01a      04: 02a x1.333   05: 01c     07: 02a x1.333
  08: 01a x1.25 11: 02b x2      12: 01a x1.5 13: 03a x3.6(кабель)+02a
  14: 01a      02: 02a x1.333
Ø конфига: 0.4->40, 0.5->50, 0.6->60; масштаб семейства = Ø_цель/Ø_база.

Сегментация: run [a0,a1] делится на куски 4м/3м/2м/1м/50см (жадно, от lo),
между соседними сегментами — стык «внахлёст» на 0.4 с (родной шип/раструб
SM_Pipe01a), торцы входят в фитинги на 2-4 см. Скобки bracket_A каждые ~2 м
(на стороне стены), cap на тупиковых концах tier.

Имена: АМ_UT_<tag>_Труба_<ti>_<si>_<n>, _Отвод_, _Тройник_, _Скобка_, _Колпак_
Папка: ArtPipes/<room> (как сейчас). Чистка: только точные метки плана.
"""
import json, subprocess, sys

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

UT = "/Game/UndergroundTunnel/Meshes/"  # уточнить корень пакета перед запуском!

FAMS = {
    "01a": {"base_d": 40.0, "prefix": "SM_Pipe01a_", "segs": [400, 200, 100, 50]},
    "01c": {"base_d": 40.0, "prefix": "SM_Pipe01c_", "segs": [400, 200, 100, 50]},
    "02a": {"base_d": 30.0, "prefix": "SM_Pipe02a_", "segs": [400, 200, 100, 50]},
    "02b": {"base_d": 20.0, "prefix": "SM_Pipe02b_", "segs": [400, 200, 100, 50]},
    "03a": {"base_d": 11.0, "prefix": "SM_Pipe03a_", "segs": [400, 200, 100, 50]},
}
# комната(тег) -> (семейство, множитель)
MAP = {
    "02_1": ("02a", 1.333), "03_0": ("01a", 1.0), "03_1": ("01a", 1.0),
    "04_0": ("02a", 1.333), "04_1": ("02a", 1.333), "05_0": ("01c", 1.0),
    "07_0": ("02a", 1.333), "08_0": ("01a", 1.25), "08_1": ("01a", 1.25),
    "11_0": ("02b", 2.0), "11_1": ("02b", 2.0), "12_0": ("01a", 1.5),
    "12_1": ("01a", 1.5), "13_0": ("02a", 1.333), "13_1": ("02a", 1.333),
    "14_0": ("01a", 1.0), "14_1": ("01a", 1.0),
}
SKIP = {"10_0", "10_1"}  # зона владельцы R10


def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout[-300:]} {p.stderr[-300:]}")
    return json.loads(p.stdout).get("returnValue")


def find_all(pattern):
    return call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})


def label_of(ref):
    return call(ACT, "get_label", {"actor": {"refPath": ref["refPath"]}})


def spawn(asset, name, loc, rot, scale, folder):
    r = call(SCENE, "add_to_scene_from_asset", {
        "asset_path": asset, "name": name,
        "xform": {"location": {"x": loc[0], "y": loc[1], "z": loc[2]},
                  "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                  "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}}})
    ref = {"refPath": r["refPath"]}
    call(SCENE, "set_actor_folder", {"actor": ref, "folder_path": folder})
    return ref


def remove(ref):
    call(SCENE, "remove_from_scene", {"actor": ref})


def seg_split(length, segs):
    """Жадная разбивка длины (см) на сегменты 4/2/1/0.5 м."""
    out = []
    rem = int(round(length))
    for s in segs:
        while rem >= s - 1:
            out.append(s)
            rem -= s
    if rem > 3:
        out.append(None)  # нераскладываемый остаток
    return out


def run(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    stats = {"removed": 0, "spawned": 0, "warnings": []}
    clean_labels = set()
    spawn_items = []
    for w in cfg["walls"]:
        tag = w["tag"]
        if tag in SKIP or not w.get("runs"):
            continue
        if tag not in MAP:
            continue
        fam_key, mult = MAP[tag]
        fam = FAMS[fam_key]
        d_goal = w["diam"] * 100.0
        # чистка старых меток этой стены
        n_tiers = len(w["tiers"])
        for ti in range(n_tiers):
            for si in range(len(w["runs"])):
                clean_labels.add(f"АМ_{tag}_Труба_{ti}_{si}")
                clean_labels.add(f"АМ_{tag}_Фитинг_{ti}_lo_{si}")
                clean_labels.add(f"АМ_{tag}_Фитинг_{ti}_hi_{si}")
        if w.get("cable"):
            for si in range(len(w["runs"])):
                clean_labels.add(f"АМ_{tag}_Кабель_{si}")
    print(json.dumps({"clean": sorted(clean_labels)}, ensure_ascii=False))
    return stats


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "Scripts/pipes_m4_v2_config.json")
