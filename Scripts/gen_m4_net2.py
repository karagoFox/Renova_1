# -*- coding: utf-8 -*-
"""Генератор v2 единой трубной сети −4 (Renova), стиль владельца 16.11.2026.

Принцип «фитинг в фитинг»:
- углы — ТОЛЬКО фитинг pipe04 (горизонт: pitch=0; вертикал: pitch=±90);
- поворот подбирается эмпирически по bounds: отверстия должны смотреть
  в заданных направлениях (угол < 40°);
- при anchor отверстие сдвигается точно на конец чужой трубы;
- прямые (pipe02) спавнятся МЕЖДУ центрами отверстий фитингов, торцы
  входят в патрубки на 1 см с каждой стороны;
- спуски: верхний elbow_v (отверстие вниз) + вертикальная стойка + нижний
  elbow_v (отверстие вверх) + хвост по потолку зоны.

План: JSON {folder, clean_query, clean[], spawn[{kind: elbow|elbow_v|pipe|vpipe}]}
Запуск: python gen_m4_net2.py Scripts/m4_network_plan.json
"""
import json, subprocess, sys, math

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

PIPE_L0, PIPE_D0 = 1407.3, 49.6
CAND_ROTS = [(0, y, r) for y in (0, 90, -90, 180) for r in (0, 90, -90, 180)]
CAND_ROTS_V = [(p, y, r) for p in (90, -90) for y in (0, 90, -90, 180) for r in (0, 90, -90, 180)]

KIT = "/Game/MY_Content/Art/Models/PipesKit/"
A = {
    "pipe":  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02",
    "elbow": KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04",
}


def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout[-400:]} {p.stderr[-400:]}")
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


def bbox_of(ref):
    b = call(ACT, "get_actor_bounds", {"actor": ref})
    return {k: (b["min"][k], b["max"][k]) for k in ("x", "y", "z")}


def size_center(bb):
    size = {k: bb[k][1] - bb[k][0] for k in bb}
    ctr = {k: (bb[k][0] + bb[k][1]) / 2 for k in bb}
    return size, ctr


def openings_of(bb, d_cm):
    """Центры открытых торцевых граней bbox."""
    size, ctr = size_center(bb)
    d = d_cm / 2.0 + 1.0
    out = []
    for ax in ("x", "y", "z"):
        for sgn, tag in ((-1, "min"), (1, "max")):
            if size[ax] < d * 1.2:
                continue
            c = {k: ctr[k] for k in ctr}
            c[ax] = bb[ax][0] if sgn < 0 else bb[ax][1]
            out.append({"ax": ax, "sgn": sgn, "c": (c["x"], c["y"], c["z"])})
    return out


def ang(a, b):
    la = math.hypot(a[0], a[1]); lb = math.hypot(b[0], b[1])
    if la < 1e-6 or lb < 1e-6:
        return 180.0
    d = (a[0] * b[0] + a[1] * b[1]) / (la * lb)
    return math.degrees(math.acos(max(-1.0, min(1.0, d))))


def fitting_score(item, bb, ops, pt, z):
    """Проверяет отверстия против требований; возвращает (ok, score)."""
    s = item["s"]
    horiz_reqs = []
    vert_req = None
    if item["kind"] == "elbow":
        horiz_reqs = [tuple(d) for d in item["open"]]
    else:  # elbow_v
        horiz_reqs = [tuple(item["open_h"])]
        vert_req = item["open_v"]  # 'down' | 'up'
    if len(ops) < len(horiz_reqs) + (1 if vert_req else 0):
        return False, 999
    score = 0.0
    used = set()
    for req in horiz_reqs:
        best_a, best_j = 999, -1
        for j, o in enumerate(ops):
            if j in used or o["ax"] == "z":
                continue
            v = (o["c"][0] - pt[0], o["c"][1] - pt[1])
            a = ang(v, req)
            if a < best_a:
                best_a, best_j = a, j
        if best_a > 40.0 or best_j < 0:
            return False, 999
        used.add(best_j)
        score += best_a
    if vert_req:
        best_a, best_j = 999, -1
        for j, o in enumerate(ops):
            if j in used or o["ax"] != "z":
                continue
            dz = o["c"][2] - z
            ok_dir = dz < -20 * s if vert_req == "down" else dz > 20 * s
            if ok_dir:
                horiz_dist = math.hypot(o["c"][0] - pt[0], o["c"][1] - pt[1])
                if horiz_dist < 30 * s:
                    a = abs(abs(dz) - 40 * s)
                    if a < best_a:
                        best_a, best_j = a, j
        if best_j < 0:
            return False, 999
        used.add(best_j)
        score += best_a
    return True, score


def spawn_fitting(item, folder):
    pt, z, s = item["pt"], item["z"], item["s"]
    d_eff = 40.0 * s
    cands = CAND_ROTS_V if item["kind"] == "elbow_v" else CAND_ROTS
    best = None  # (score, rot, ref, bb, ops)
    for rot in cands:
        ref = spawn(A["elbow"], item["name"], (pt[0], pt[1], z), rot, (s, s, s), folder)
        bb = bbox_of(ref)
        ops = openings_of(bb, d_eff)
        ok, score = fitting_score(item, bb, ops, pt, z)
        if ok and (best is None or score < best[0]):
            if best is not None:
                remove(best[2])
            best = (score, rot, ref, bb, ops)
        else:
            remove(ref)
    if best is None:
        raise RuntimeError(f"{item['name']}: нет rot под направления")
    score, rot, ref, bb, ops = best
    # anchor: сдвинуть отверстие i на точку anchor[i]
    anchors = item.get("anchor")
    if anchors:
        reqs = [tuple(d) for d in item["open"]]
        for req, anch in zip(reqs, anchors):
            oj = None
            for o in ops:
                if o["ax"] == "z":
                    continue
                v = (o["c"][0] - pt[0], o["c"][1] - pt[1])
                if ang(v, req) < 40.0:
                    oj = o
                    break
            if oj is None:
                raise RuntimeError(f"{item['name']}: anchor без отверстия")
            shift = (anch[0] - oj["c"][0], anch[1] - oj["c"][1])
            remove(ref)
            ref = spawn(A["elbow"], item["name"],
                        (pt[0] + shift[0], pt[1] + shift[1], z), rot, (s, s, s), folder)
            bb = bbox_of(ref)
            ops = openings_of(bb, d_eff)
            pt = (pt[0] + shift[0], pt[1] + shift[1])
    return {"ref": ref, "bb": bb, "ops": ops, "pt": pt, "z": z, "s": s,
            "kind": item["kind"], "open": item.get("open"), "open_h": item.get("open_h")}


def opening_for(fit, req_dir):
    """Отверстие фитинга, смотрящее в направлении req_dir."""
    best, best_a = None, 999
    for o in fit["ops"]:
        v = (o["c"][0] - fit["pt"][0], o["c"][1] - fit["pt"][1])
        a = ang(v, req_dir)
        if a < best_a:
            best_a, best = a, o
    if best_a > 40:
        raise RuntimeError(f"{fit['kind']}: нет отверстия под {req_dir} (угол {best_a:.0f})")
    return best["c"]


def vert_opening(fit, want):
    for o in fit["ops"]:
        if o["ax"] != "z":
            continue
        dz = o["c"][2] - fit["z"]
        if want == "down" and dz < -20 * fit["s"]:
            return o["c"]
        if want == "up" and dz > 20 * fit["s"]:
            return o["c"]
    raise RuntimeError(f"{fit['kind']}: нет верт. отверстия ({want})")


def spawn_pipe_exact(name, Pa, Pb, d_cm, folder):
    dx, dy = Pb[0] - Pa[0], Pb[1] - Pa[1]
    L = math.hypot(dx, dy)
    if L < 141.0:
        raise RuntimeError(f"{name}: кусок {L:.0f} см < 141 (0.1 нативной длины)")
    axis = "X" if abs(dx) >= abs(dy) else "Y"
    s_len = round(L / PIPE_L0, 3)
    s_d = round(d_cm / PIPE_D0, 3)
    if axis == "X":
        yaw = 0
        piv = (max(Pa[0], Pb[0]), Pa[1], Pa[2])
    else:
        # калибровка: pivot в max-конце, yaw=+90 всегда (труба занимает y<=pivot)
        yaw = 90
        piv = (Pa[0], max(Pa[1], Pb[1]), Pa[2])
    return spawn(A["pipe"], name, piv, (0, yaw, 0), (s_len, s_d, s_d), folder)


def run_plan(plan_path):
    plan = json.load(open(plan_path, encoding="utf-8"))
    folder = plan["folder"]
    stats = {"removed": 0, "spawned": 0, "errors": []}
    # 1. чистка
    labels = set(plan.get("clean", []))
    if labels:
        for ref in find_all(plan.get("clean_query", "АМ_Сеть")):
            try:
                lb = label_of(ref)
            except Exception:
                continue
            if lb in labels:
                remove(ref)
                stats["removed"] += 1
    # 2. фитинги
    fits = {}
    for item in [s for s in plan["spawn"] if s["kind"] in ("elbow", "elbow_v")]:
        try:
            fits[item["name"]] = spawn_fitting(item, folder)
            stats["spawned"] += 1
            print(f"OK fitting {item['name']}", flush=True)
        except Exception as e:
            stats["errors"].append(f"{item['name']}: {e}")
    # 3. трубы и стойки
    def get_fit(name):
        if name in fits:
            return fits[name]
        refs = find_all(name)
        if not refs:
            raise RuntimeError(f"фитинг {name} не найден в сцене")
        bb = bbox_of(refs[0])
        size, ctr = size_center(bb)
        loc = call(ACT, "get_actor_transform", {"actor": refs[0]})["location"]
        # s из bbox: pipe04 z-высота 81.4 при s=1
        s = round(size["z"] / 81.4, 2)
        op = openings_of(bb, 40.0 * s)
        fits[name] = {"ref": refs[0], "bb": bb, "ops": op,
                      "pt": (loc["x"], loc["y"]), "z": loc["z"], "s": s,
                      "kind": "elbow_v", "open": None, "open_h": None}
        return fits[name]

    for item in [s for s in plan["spawn"] if s["kind"] in ("pipe", "vpipe")]:
        try:
            if item["kind"] == "pipe":
                d = item["d_cm"]
                a, b = item["a"], item["b"]
                Oa = opening_for(get_fit(a["fit"]), tuple(a["dir"])) if isinstance(a, dict) else (a[0], a[1], item.get("z"))
                Ob = opening_for(get_fit(b["fit"]), tuple(b["dir"])) if isinstance(b, dict) else (b[0], b[1], item.get("z"))
                z = Oa[2]
                ux, uy = Ob[0] - Oa[0], Ob[1] - Oa[1]
                m = math.hypot(ux, uy)
                if m < 1:
                    raise RuntimeError("нулевая длина сегмента")
                ux, uy = ux / m, uy / m
                a_is_fit = isinstance(a, dict)
                b_is_fit = isinstance(b, dict)
                Pa = (Oa[0] - ux * (1.0 if a_is_fit else 0.0),
                      Oa[1] - uy * (1.0 if a_is_fit else 0.0), z)
                Pb = (Ob[0] + ux * (1.0 if b_is_fit else 0.0),
                      Ob[1] + uy * (1.0 if b_is_fit else 0.0), z)
                spawn_pipe_exact(item["name"], Pa, Pb, d, folder)
            else:  # vpipe
                d = item["d_cm"]
                ftop, fbot = get_fit(item["from"]), get_fit(item["to"])
                Ov = vert_opening(ftop, "down")
                Ou = vert_opening(fbot, "up")
                z_top = Ov[2] + 1.0
                z_bot = Ou[2] - 1.0
                Lc = z_top - z_bot
                if Lc < 141.0:
                    raise RuntimeError(f"{item['name']}: стойка {Lc:.0f} см < 141")
                s_len = round(Lc / PIPE_L0, 3)
                s_d = round(d / PIPE_D0, 3)
                spawn(A["pipe"], item["name"], (Ov[0], Ov[1], z_top), (90, 0, 0),
                      (s_len, s_d, s_d), folder)
            stats["spawned"] += 1
            print(f"OK {item['kind']} {item['name']}", flush=True)
        except Exception as e:
            stats["errors"].append(f"{item['name']}: {e}")
    return stats


if __name__ == "__main__":
    stats = run_plan(sys.argv[1] if len(sys.argv) > 1 else "Scripts/m4_network_plan.json")
    print(json.dumps(stats, ensure_ascii=False, indent=1))
