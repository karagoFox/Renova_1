# -*- coding: utf-8 -*-
"""Обзорные кадры готовой трубной сети -3; отдельная папка для каждого кадра."""
import json
import os
import subprocess
import sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
L = json.load(open(os.path.join(WS, 'Scripts/layouts/floor_minus3_v3.json'), encoding='utf-8'))
LP = L['lift']['plan_px']; LW = L['lift']['world']; PX = L['scale_m_per_px'] * 100.0


def p2w(px, py):
    return ((px - LP[0]) * PX + LW[0], (py - LP[1]) * PX + LW[1])


SHOTS = {
    # Насосный зал: общий вид и вертикальный переход коллектора в магистраль.
    'R03': (600, 180, 880, -20, 135),
    'R03_joint': (620, 260, 850, 4, -120),
    'R06': (520, 465, 900, -18, 180),
    # Центральный резервуар и два низких подвода под высокой рамой.
    'R10': (701, 600, 1000, -55, 90),
    # Теплообменники, низкий коллектор и северная магистраль.
    'R12': (950, 710, 900, -6, -11),
    'R12_joint': (1130, 680, 900, 5, -40),
    # Восточные стены с крупными ярусами после смещения колен внутрь.
    'R09': (1090, 475, 900, -22, 0),
    'R16': (1010, 940, 1000, -22, 0),
}
only = set(sys.argv[1:])
for name, (px, py, z, pitch, yaw) in SHOTS.items():
    if only and name not in only:
        continue
    x, y = p2w(px, py)
    outdir = os.path.join(WS, 'Scripts/tmp_m3/shots_pipes', name)
    os.makedirs(outdir, exist_ok=True)
    args = {'captureTransform': {
                'location': {'x': x, 'y': y, 'z': z},
                'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0.0},
                'scale': {'x': 1, 'y': 1, 'z': 1}},
            'annotations': [], 'bShowUI': False}
    p = subprocess.run(['python', MCP, '--out', outdir, 'call',
                        'EditorToolset.EditorAppToolset', 'CaptureViewport', '-'],
                       input=json.dumps(args), capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    print(name, 'rc=', p.returncode, p.stdout[-500:], p.stderr[-300:], flush=True)
