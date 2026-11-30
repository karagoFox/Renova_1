# -*- coding: utf-8 -*-
"""Отправляет аудит сети -3 в редактор и печатает только сводку."""
import json
import os
import subprocess

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
script = open(os.path.join(WS, 'Scripts/audit_pipes_m3_sandbox.py'), encoding='utf-8').read()
plans = []
for filename in ('pipes_m3_ref_plan.json', 'pipes_m3_trunk_plan.json'):
    plans.extend(json.load(open(os.path.join(WS, 'Scripts/tmp_m3', filename), encoding='utf-8')))
expected = ['Трасса_' + rt['name'] + '_d' + str(rt['diameter']) for rt in plans]
script = script.replace('__EXPECTED__', json.dumps(expected, ensure_ascii=False))
p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                   input=json.dumps({'script': script}), capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print(p.stdout)
if p.stderr:
    print(p.stderr)
if p.returncode:
    raise SystemExit(p.returncode)
