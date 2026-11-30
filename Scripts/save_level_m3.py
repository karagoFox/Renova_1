# -*- coding: utf-8 -*-
"""Сохраняет только текущий уровень после проверки сети -3."""
import json
import subprocess

UE = r'E:\Kimi-projects\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\unreal-engine\skills\unreal-mcp\scripts\ue-mcp.py'
LEVEL = '/Game/TFPMovement/Demo/Levels/L_Default_DevMap'
p = subprocess.run(['python', UE, 'call', 'editor_toolset.toolsets.asset.AssetTools',
                    'save_assets', '-'],
                   input=json.dumps({'asset_paths': [LEVEL]}), capture_output=True,
                   text=True, encoding='utf-8', errors='replace')
print(p.stdout)
print(p.stderr)
raise SystemExit(p.returncode)
