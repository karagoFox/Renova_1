# -*- coding: utf-8 -*-
import json, os, subprocess, sys
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
src = open(os.path.join(WS, 'Scripts/m4_light_spawn_sandbox.py'), encoding='utf-8').read()

# батчи по 8 фонарей, чтобы уложиться в транспортный таймаут
plan = json.load(open(os.path.join(WS, 'Saved/m4_light_plan.json'), encoding='utf-8'))
total = len(plan['lamps'])
STEP = 6
all_logs = []
for start in range(1, total + 1, STEP):
    end = min(start + STEP - 1, total)
    script = src.replace('BATCH_START = 0', 'BATCH_START = %d' % start)\
                .replace('BATCH_END = 999', 'BATCH_END = %d' % end)
    for attempt in (1, 2):
        p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                           input=json.dumps({'script': script}), capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        out = (p.stdout or '') + (p.stderr or '')
        if 'timed out' not in out and p.returncode == 0:
            break
        print('batch %d-%d attempt %d failed, retrying' % (start, end, attempt))
    print('batch %d-%d: %s' % (start, end, out.strip()[:600]))
    all_logs.append(out)
    sys.stdout.flush()
