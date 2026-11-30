# -*- coding: utf-8 -*-
# Раннер сетки освещения -4: батчи по 10 узлов + финальная сводка по зонам.
import json, os, subprocess, sys, glob

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
src = open(os.path.join(WS, 'Scripts/m4_grid_spawn_sandbox.py'), encoding='utf-8').read()

plan = json.load(open(os.path.join(WS, 'Saved/m4_grid_plan.json'), encoding='utf-8'))
total = len(plan['lamps'])

# чистим старые логи батчей
for f in glob.glob(os.path.join(WS, 'Saved/m4_spawn_log_*.json')):
    os.remove(f)

STEP = 10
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
    print('batch %d-%d: %s' % (start, end, out.strip()[-300:]))
    sys.stdout.flush()

# --- сводка по зонам ---
sectors = {}
placed = 0
skipped_all = []
for f in glob.glob(os.path.join(WS, 'Saved/m4_spawn_log_*.json')):
    d = json.load(open(f, encoding='utf-8'))
    placed += d['placed']
    skipped_here = [tuple(s) for s in d['skipped']]
    skipped_all += skipped_here
    for k, v in d['sectors'].items():
        sectors[k] = sectors.get(k, 0) + v

bb = plan['bbox']
print('=== СВОДКА ===')
print('Охваченная зона: X от %.0f до %.0f, Y от %.0f до %.0f' %
      (bb['x'][0], bb['x'][1], bb['y'][0], bb['y'][1]))
print('Всего узлов сетки: %d, поставлено: %d, пропущено: %d' % (total, placed, len(skipped_all)))
print('По зонам (сектор 1000x1000 см: фонарей):')
for k in sorted(sectors, key=lambda s: [int(v) for v in s.split(',')]):
    print('  сектор [%s]: %d' % (k, sectors[k]))
