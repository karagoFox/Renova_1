# -*- coding: utf-8 -*-
"""Контекст R9: все объекты комнаты вдоль трубных стен (y 5650..6000)."""
import json, subprocess

UE = r"E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py"
SCENE = "editor_toolset.toolsets.scene.SceneTools"
ACT = "editor_toolset.toolsets.actor.ActorTools"

def call(ts, tool, args):
    p = subprocess.run(["python", UE, "call", ts, tool, "-"],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    if p.returncode != 0:
        raise RuntimeError(f"{tool}: {p.stdout} {p.stderr}")
    return json.loads(p.stdout)

d = json.load(open('Scripts/level_dump_2026-11-13.json', encoding='utf-8'))
# сначала посмотрим, что вообще есть в Room_09 по дампу (свежее не снимали)
rows = []
for a in d:
    f = a.get('folder') or ''
    if 'Room_09' not in f:
        continue
    lab = a['label']
    L = a['loc']
    rows.append((lab, L, a.get('scale')))
print("всего в Room_09 по дампу:", len(rows))
# группировка по меткам-корням
import re
from collections import Counter
c = Counter()
for lab, L, s in rows:
    m = re.match(r'(К\d\d_\w+?)(_\d+)?$', lab)
    key = re.sub(r'_\d+$', '', lab)
    c[key] += 1
for k, n in sorted(c.items()):
    print(f"{n:4d}  {k}")
