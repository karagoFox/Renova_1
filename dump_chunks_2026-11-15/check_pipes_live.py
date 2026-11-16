# -*- coding: utf-8 -*-
"""Живая проверка труб −4: bounds труб против LevelBorder/дверей/шахты (в редакторе)."""
import json
import sys

sys.path.insert(0, r"E:\Kimi-projects\daimon-share\daimon\skills\pipe-models-placement\scripts")
import pipes_place as P

SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = __import__("subprocess").run(
        [sys.executable, P.UE, "call", ts, tool, "-"],
        input=json.dumps(args), capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)["returnValue"]

def find_all(pattern):
    return call(SCENE, "find_actors", {"name": pattern, "tag": "", "collision_channels": []})

def label_of(ref):
    return call(ACT, "get_label", {"actor": ref})

def bounds_of(ref):
    b = call(ACT, "get_actor_bounds", {"actor": ref})
    return {k: [b["min"][k], b["max"][k]] for k in ("x", "y", "z")}

def main():
    out = []
    pipes = [r for r in find_all("АМ_") if "Труба" in label_of(r)]
    borders = [r for r in find_all("LevelBorder") if label_of(r).startswith("LevelBorder")]
    doors = [r for r in find_all("Дверь") if label_of(r).startswith("Дверь")]
    shafts = [r for r in find_all("К02_Шахта")]

    bb = {}
    refs = {}
    for group in (pipes, borders, doors, shafts):
        for r in group:
            lb = label_of(r)
            bb[r["refPath"]] = bounds_of(r)
            refs[r["refPath"]] = lb

    bB = {r["refPath"]: bounds_of(r) for r in borders}
    dB = {r["refPath"]: (bounds_of(r), refs.get(r["refPath"])) for r in doors}
    sB = [(bounds_of(r), refs.get(r["refPath"])) for r in shafts]

    def ov(a, b, m=0.0):
        return all(a[k][0] - m < b[k][1] and b[k][0] < a[k][1] + m for k in ("x", "y", "z"))

    for p in pipes:
        lb = refs[p["refPath"]]
        b = bb[p["refPath"]]
        # длина и ось трассы по bounds
        exts = {k: b[k][1] - b[k][0] for k in ("x", "y", "z")}
        # стены: не host
        for wb, wl in ((bB[k], refs[k]) for k in bB):
            if not ov(b, wb):
                continue
            # host: стена параллельна трассе и её ось в пределах ±60 см от линии трубы
            host = False
            if exts["x"] > exts["y"] * 3:  # трасса вдоль X
                w_ext = wb["y"][1] - wb["y"][0]
                if (wb["x"][1] - wb["x"][0]) > (wb["y"][1] - wb["y"][0]) * 3 and \
                   abs((wb["y"][0] + wb["y"][1]) / 2 - (b["y"][0] + b["y"][1]) / 2) < 60:
                    host = True
            elif exts["y"] > exts["x"] * 3:
                if (wb["y"][1] - wb["y"][0]) > (wb["x"][1] - wb["x"][0]) * 3 and \
                   abs((wb["x"][0] + wb["x"][1]) / 2 - (b["x"][0] + b["x"][1]) / 2) < 60:
                    host = True
            if not host:
                out.append(f"{lb}: СКВОЗЬ стену {wl} (труба {b['x'][0]:.0f}..{b['x'][1]:.0f} x {b['y'][0]:.0f}..{b['y'][1]:.0f} z {b['z'][0]:.0f}..{b['z'][1]:.0f}; стена {wb['x'][0]:.0f}..{wb['x'][1]:.0f} x {wb['y'][0]:.0f}..{wb['y'][1]:.0f})")
        # двери: +1.4 м
        for db, dl in dB.values():
            if ov(b, db, 140):
                out.append(f"{lb}: в зоне 1.4 м от двери {dl}")
        # шахта: footprint +1 м
        for sb, sl in sB:
            if b["x"][0] < sb["x"][1] + 100 and b["x"][1] > sb["x"][0] - 100 and \
               b["y"][0] < sb["y"][1] + 100 and b["y"][1] > sb["y"][0] - 100:
                out.append(f"{lb}: в footprint шахты+1м ({sl})")
    print(f"проверено труб: {len(pipes)}, стен: {len(borders)}, дверей: {len(doors)}")
    for line in out:
        print(" " + line)
    if not out:
        print(" нарушений не найдено")

if __name__ == "__main__":
    main()
