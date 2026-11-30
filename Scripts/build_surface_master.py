# -*- coding: utf-8 -*-
import json, os, subprocess
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
script = open(os.path.join(WS, 'Scripts/build_surface_master_sandbox.py'), encoding='utf-8').read()
p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                   input=json.dumps({'script': script}), capture_output=True, text=True,
                   encoding='utf-8', errors='replace')
print(p.stdout)
if p.stderr:
    print(p.stderr)
raise SystemExit(p.returncode)
