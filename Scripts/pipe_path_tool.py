# -*- coding: utf-8 -*-
"""Инструмент «трасса по сплайну» (Renova, -4 этаж). Запуск ИЗ КОНСОЛИ КИМИ.

Синтаксис:
  python Scripts/pipe_path_tool.py make <Имя> [x y z [x2 y2 z2 ...]]
      создать актор Трасса_<Имя> со сплайном; точки (мировые, см) —
      начальный маршрут. Без точек — 2 точки по X от (1000,2602,470).
  python Scripts/pipe_path_tool.py gen <Имя[_dNN]>
      сгенерировать трубы по точкам сплайна (Ø из суффикса _dNN, умолч. 40).
      Curve-точки сплайна (тип Curve в деталях точки) -> дуга pipe03.
  python Scripts/pipe_path_tool.py clean <Имя>
      удалить только сгенерированное (АМ_Путь_<Имя>_*).

Во вьюпорте владелец двигает/добавляет точки сплайна актора Трасса_*
(выделить актор -> точки сплайна), потом просит «перегенерируй <Имя>».
Перегенерация идемпотентна: чистит только свой префикс.
"""
import json
import re
import subprocess
import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))
UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
TEMPLATE = os.path.join(BASE, "path_sandbox_template.py")


def sandbox(job):
    src = open(TEMPLATE, encoding="utf-8").read()
    if "__JOB__" not in src:
        raise RuntimeError("шаблон без __JOB__")
    script = src.replace("__JOB__", json.dumps(job, ensure_ascii=False))
    p = subprocess.run(["python", UE, "call", "ProgrammaticToolset",
                        "execute_tool_script", "-"],
                       input=json.dumps({"script": script}),
                       capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError("transport: " + p.stdout[-600:] + p.stderr[-300:])
    outer = json.loads(p.stdout)
    rv = outer.get("returnValue")
    if isinstance(rv, str):
        rv = json.loads(rv)
    return rv


def parse_name(raw):
    m = re.search(r"_d(\d+)$", raw)
    if m:
        return raw[:m.start()], float(m.group(1))
    return raw, 40.0


def main():
    if len(sys.argv) < 2 or (len(sys.argv) < 3 and sys.argv[1] != "list"):
        print(__doc__)
        return
    mode = sys.argv[1]
    raw = sys.argv[2] if len(sys.argv) > 2 else ""
    short, d = parse_name(raw)
    if mode == "make":
        vals = [float(v) for v in sys.argv[3:]]
        pts = [vals[i:i + 3] for i in range(0, len(vals), 3)] if len(vals) >= 3 else None
        job = {"mode": "make", "name": raw}
        if pts:
            job["points"] = pts
    elif mode == "setpts":
        vals = [float(v) for v in sys.argv[3:]]
        pts = [vals[i:i + 3] for i in range(0, len(vals), 3)]
        if len(pts) < 2:
            raise RuntimeError("setpts нужно минимум 2 точки (x y z ...)")
        job = {"mode": "setpts", "name": raw, "points": pts}
    elif mode == "gen":
        job = {"mode": "gen", "name": raw, "short": short, "d": d}
    elif mode == "clean":
        job = {"mode": "clean", "short": short}
    elif mode == "list":
        job = {"mode": "list"}
    else:
        print(__doc__)
        return
    res = sandbox(job)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
