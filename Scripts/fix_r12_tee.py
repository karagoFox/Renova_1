# -*- coding: utf-8 -*-
import json
import os
import subprocess

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
src = open(os.path.join(WS, 'Scripts/fix_r12_tee_sandbox.py'), encoding='utf-8').read()
p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                   input=json.dumps({'script': src}), capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print(p.stdout)
print(p.stderr)
raise SystemExit(p.returncode)
