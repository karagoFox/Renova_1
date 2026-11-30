# -*- coding: utf-8 -*-
import json, os, subprocess, sys
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
src = open(os.path.join(WS, 'Scripts/m4_walls_scan_sandbox.py'), encoding='utf-8').read()

# сначала узнаём общее число акторов нулевым батчем? нет - просто батчим по 60
STEP = 60
start = 0
while True:
    end = start + STEP - 1
    script = src.replace('BATCH_START = 0', 'BATCH_START = %d' % start)\
                .replace('BATCH_END = 99999', 'BATCH_END = %d' % end)
    p = subprocess.run(['python', UE, 'call', 'ProgrammaticToolset', 'execute_tool_script', '-'],
                       input=json.dumps({'script': script}), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    out = (p.stdout or '') + (p.stderr or '')
    print('scan %d-%d: %s' % (start, end, out.strip()[:400]))
    sys.stdout.flush()
    try:
        rv = json.loads(p.stdout)['returnValue']
        meta = json.loads(rv)
        if start + STEP >= meta['total_refs']:
            break
    except Exception:
        break
    start += STEP
