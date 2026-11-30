# -*- coding: utf-8 -*-
import json, os, subprocess
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
script = open(os.path.join(WS, 'Scripts/probe_surface_mats_sandbox.py'), encoding='utf-8').read()
p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                   input=json.dumps({'script': script}), capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print(p.stdout)
if p.stderr:
    print(p.stderr)
if p.returncode:
    raise SystemExit(p.returncode)
d = json.load(open(os.path.join(WS, 'Saved/surface_mats_dump.json'), encoding='utf-8'))
from collections import Counter
zc = Counter(round(r['z'] / 100) * 100 for r in d['rows'])
print('actors by z:', dict(sorted(zc.items())))
for r in d['rows'][:25]:
    print(round(r['z']), r['label'], r['mats'])
print('--- matinfo ---')
for k, v in d['matinfo'].items():
    print(k, 'parent', v['parent'])
    for t in v['textures']:
        print('   ', t['name'], t['tex'])
