# -*- coding: utf-8 -*-
"""Генератор единой трубной сети −4 (Renova): потолочные маршруты на PipesKit
в правилах владельца (см. навык pipe-models-placement, r10_user_edits_analysis).

Стили владельцы (16.11.2026):
- ярусы: MAG 471 (Ø40), MID 445 (Ø25), LOW 415 (Ø40 насосные маршруты);
- углы — ТОЛЬКО фитинг pipe04 (pitch=0 горизонт, ±90 вертикал), подбор rot
  эмпирический по открытым торцам через get_actor_bounds (самопроверка);
- пересечения — pipe07 (крест), сбор — pipe06 (тройник), дуги — pipe03;
- торцы труб входят в патрубки 0.5–2 см (ENTRY); куски <0.1 длины не ставить;
- спуски толстые (s_diam 1.0–1.6), до целевой зоны, имя зоны в метке.

Запуск: python gen_m4_network.py plan.json   (план — см. m4_network_plan.json)
Идемпотентен: чистит ТОЛЬКО метки из своего плана (protect-список не трогает).
"""
import json, subprocess, sys, itertools, math

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

PIPE_L0, PIPE_D0 = 1407.3, 49.6
ENTRY = 4.0                       # суммарный запас на вход в 2 фитинга, см
CAND_ROTS = [(p, y, r) for p in (0,) for y in (0, 90, -90, 180) for r in (0, 90, -90, 180)]
CAND_ROTS_V = [(p, y, r) for p in (90, -90) for y in (0, 90, -90, 180) for r in (0, 90, -90, 180)]

KIT = "/Game/MY_Content/Art/Models/PipesKit/"
A = {
    "pipe":  KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02",
    "elbow": KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04",
    "tee":   KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe06",
    "cross": KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe07",
    "sweep": KIT + "modular_industrial_pipes_01_modular_industrial_pipes_01_pipe03",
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


# ---------- геометрия ----------
def seg_dir(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) >= abs(dy):
        return ("X", 1 if dx > 0 else -1)
    return ("Y", 1 if dy > 0 else -1)


def yaw_for(axis, sgn):
    return 0 if axis == "X" else (90 if sgn > 0 else -90)


def spawn_pipe(name, a, b, z, d_cm, folder):
    axis, sgn = seg_dir(a, b)
    L = abs(b[0] - a[0]) if axis == "X" else abs(b[1] - a[1])
    Lc = max(L - ENTRY, 30.0)                      # короче 30 см не ставим
    s_len = round(Lc / PIPE_L0, 3)
    s_d = round(d_cm / PIPE_D0, 3)
    rot = (0, yaw_for(axis, sgn), 0)
    # pivot в max-конце оси (из conventions pipe02)
    if axis == "X":
        piv = (max(a[0], b[0]), a[1], z)
    else:
        piv = (a[0], max(a[1], b[1]), z)
    return spawn(A["pipe"], name, piv, rot, (s_len, s_d, s_d), folder)


def openings_of(bb, d_cm):
    """Центры открытых торцевых граней bbox (грани, не соседние с перпендикулярными)."""
    size, ctr = size_center(bb)
    d = d_cm / 2.0 + 1.0
    out = []
    for ax in ("x", "y", "z"):
        others = [k for k in ("x", "y", "z") if k != ax]
        for sgn, tag in ((-1, "min"), (1, "max")):
            if size[ax] < d * 1.2:
                continue
            c = {k: ctr[k] for k in ctr}
            c[ax] = bb[ax][0] if sgn < 0 else bb[ax][1]
            out.append((ax, sgn, (c["x"], c["y"], c["z"])))
    return out


def try_rot(kind, target, s, d_cm, folder, name, vertical=False):
    """Спавн фитинга в target, эмпирический подбор rot: открытые торцы должны
    смотреть вдоль ±осей (не по диагонали) и не дублироваться."""
    cands = CAND_ROTS_V if vertical else CAND_ROTS
    for rot in cands:
        ref = spawn(A[kind], name, target, rot, (s, s, s), folder)
        bb = bbox_of(ref)
        ops = openings_of(bb, d_cm * s)
        axes = {(ax, sgn) for ax, sgn, _ in ops}
        ok = len(ops) >= 2 and len({ax for ax, _, _ in ops}) >= 2
        # горизонтальный угол: оба отверстия горизонтальны; вертикальный: одно вертикальное
        if ok and not vertical:
            ok = any(ax != "z" for ax, _, _ in ops) and not any(ax == "z" for ax, sgn, _ in ops if True)
            horiz = [(ax, sgn, c) for ax, sgn, c in ops if ax in ("x", "y")]
            ok = len(horiz) >= 2 and len({(ax, sgn) for ax, sgn, _ in horiz}) >= 2
        if ok and vertical:
            ok = any(ax == "z" for ax, _, _ in ops) and any(ax in ("x", "y") for ax, _, _ in ops)
        if ok:
            return ref, bb
        remove(ref)
    raise RuntimeError(f"no rot for {name} at {target}")


def elbow_between(name, p_from, p_to, z, d_cm, folder):
    """Уголок pipe04 в точке p_to: одно отверстие принимает трубу из p_from,
    другое уходит в сторону (p_to->p_from перпендикуляр)."""
    axis_in, sgn_in = seg_dir(p_from, p_to)
    # целевое направление выхода — перпендикуляр; конкретный знак не важен для
    # подбора rot (выбираем rot, у которого есть отверстия по обеим осям);
    # важно, чтобы отверстие по axis_in смотрело НАЗАД (к p_from) — проверяем dot.
    s = round(d_cm / 40.0, 3)
    ref, bb = try_rot("elbow", (p_to[0], p_to[1], z), s, d_cm, folder, name)
    # проверка: есть ли открытый торец, центр которого ближе к p_from, чем к противоположной стороне
    size, ctr = size_center(bb)
    ops = openings_of(bb, d_cm * s)
    good = False
    for ax, sgn, c in ops:
        v = (c[0] - p_to[0], c[1] - p_to[1])
        # направление от точки излома к торцу должно быть противоположно направлению трассы входа
        d_axis = 0
        if axis_in == "X":
            d_axis = -sgn_in
            if ax == "x" and (c[0] - p_to[0]) * d_axis > 0:
                good = True
        else:
            d_axis = -sgn_in
            if ax == "y" and (c[1] - p_to[1]) * d_axis > 0:
                good = True
    if not good:
        # пробуем зеркальные варианты ещё раз с фильтром
        remove(ref)
        for rot in CAND_ROTS:
            ref = spawn(A["elbow"], name, (p_to[0], p_to[1], z), rot, (s, s, s), folder)
            bb = bbox_of(ref)
            ops = openings_of(bb, d_cm * s)
            for ax, sgn, c in ops:
                if axis_in == "X" and ax == "x" and (c[0] - p_to[0]) * (-sgn_in) > 0:
                    if any(ay in ("x", "y") and ay != ax for ay, _, _ in ops):
                        return ref, bb
                if axis_in == "Y" and ax == "y" and (c[1] - p_to[1]) * (-sgn_in) > 0:
                    if any(ay in ("x", "y") and ay != ax for ay, _, _ in ops):
                        return ref, bb
            remove(ref)
        raise RuntimeError(f"elbow {name}: no opening toward source")
    return ref, bb


def v_elbow(name, p_from, p_to, z_h, d_cm, folder, down=True):
    """Вертикальный угол: горизонтальная труба из p_from, вертикальный выход."""
    s = round(d_cm / 40.0, 3)
    ref, bb = try_rot("elbow", (p_to[0], p_to[1], z_h), s, d_cm, folder, name, vertical=True)
    return ref


def drop(name, xy, z0, z1, d_cm, folder):
    """Вертикальный участок pipe02 (pivot в верхнем конце, см. conventions)."""
    L = abs(z1 - z0)
    Lc = max(L - ENTRY, 30.0)
    s_len = round(Lc / PIPE_L0, 3)
    s_d = round(d_cm / PIPE_D0, 3)
    piv = (xy[0], xy[1], max(z0, z1))
    return spawn(A["pipe"], name, piv, (90, 0, 0), (s_len, s_d, s_d), folder)


def stub_to(name, target, axis, sgn, L, d_cm, folder):
    """Короткая горизонтальная труба от фитинга в направлении axis*sgn на длину L
    (заглушка маршрута у стены/проёма)."""
    s_len = round(max(L - ENTRY, 20.0) / PIPE_L0, 3)
    s_d = round(d_cm / PIPE_D0, 3)
    rot = (0, yaw_for(axis, sgn), 0)
    if axis == "X":
        piv = (target[0] + sgn * L / 2, target[1], target[2])
        piv = (piv[0] + (L / 2 if sgn > 0 else -L / 2) * 0, piv[1], piv[2])
        # pivot в max-конце: при sgn>0 max=target+L, при sgn<0 max=target
        piv = (target[0] + (L if sgn > 0 else 0), target[1], target[2])
    else:
        piv = (target[0], target[1] + (L if sgn > 0 else 0), target[2])
    return spawn(A["pipe"], name, piv, rot, (s_len, s_d, s_d), folder)


# ---------- исполнение плана ----------
def clean_labels(labels, folder_hint):
    refs = find_all(folder_hint[:12])
    n = 0
    for ref in refs:
        try:
            lb = label_of(ref)
        except Exception:
            continue
        if lb in labels:
            remove(ref)
            n += 1
    return n


def run_plan(plan_path):
    plan = json.load(open(plan_path, encoding="utf-8"))
    folder = plan["folder"]
    stats = {"removed": 0, "spawned": 0, "errors": []}
    # 1. чистка своих старых меток маршрутов (protect не входит в метки плана)
    labels = set()
    for r in plan["routes"]:
        labels.update(r.get("clean", []))
    if labels:
        stats["removed"] = clean_labels(labels, plan.get("clean_query", "АМ_Сеть"))
    # 2. маршруты
    for r in plan["routes"]:
        try:
            spawn_route(r, folder, stats)
        except Exception as e:
            stats["errors"].append(f"{r['name']}: {e}")
    return stats


def spawn_route(r, folder, stats):
    z = r["z"]
    d = r["d_cm"]
    nm = r["name"]
    pts = [tuple(p) for p in r["points"]]
    if r.get("vertical_drop"):
        # спуск: угол в верхней точке + вертикальная труба вниз
        (x0, y0), (x1, y1) = pts[0], pts[1]
        zbot = r["z_bottom"]
        v_elbow(f"АМ_Сеть_{nm}_Отвод", (x0, y0), (x1, y1), z, d, folder, down=True)
        stats["spawned"] += 1
        drop(f"АМ_Сеть_{nm}_Спуск", (x1, y1), z, zbot, d, folder)
        stats["spawned"] += 1
        # приёмный угол внизу, если задан поворот в сторону
        if r.get("elbow_bottom"):
            p_out = r["elbow_bottom"]
            elbow_between(f"АМ_Сеть_{nm}_ИзломНиз", (x1, y1), p_out, zbot, d, folder)
            stats["spawned"] += 1
        return
    # горизонтальный маршрут из отрезков
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        if a[0] != b[0] and a[1] != b[1]:
            raise RuntimeError(f"{nm}: диагональный сегмент {a}->{b}")
        if i > 0:
            elbow_between(f"АМ_Сеть_{nm}_Излом_{i}", pts[i - 1], pts[i], z, d, folder)
            stats["spawned"] += 1
        spawn_pipe(f"АМ_Сеть_{nm}_Труба_{i}", a, b, z, d, folder)
        stats["spawned"] += 1
    # концевые углы (не в точках стыка с чужими узлами)
    for t in r.get("end_elbows", []):
        idx, outward = t["at"], tuple(t["out"])
        src = pts[idx - 1] if idx > 0 else pts[1]
        elbow_between(f"АМ_Сеть_{nm}_Отвод_{idx}", src, pts[idx], z, d, folder)
        stats["spawned"] += 1
    # заглушки-continuation
    for st in r.get("stubs", []):
        p = tuple(st["at"])
        stub_to(f"АМ_Сеть_{nm}_Хвост", p, st["axis"], st["sgn"], st["len"], d, folder)
        stats["spawned"] += 1


if __name__ == "__main__":
    stats = run_plan(sys.argv[1] if len(sys.argv) > 1 else "Scripts/m4_network_plan.json")
    print(json.dumps(stats, ensure_ascii=False, indent=1))
