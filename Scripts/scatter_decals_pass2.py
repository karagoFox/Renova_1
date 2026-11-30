# -*- coding: utf-8 -*-
"""Декали -4, проход 2: убрать MI_Decal_RustStain01a, добавить Megascans-разнообразие.
- Всем моим декалям (кроме R10) назначаются новые материалы: потолок — потёки, пол — мусор/камни/обломки.
- Добавляются стенные потёки (Megascans Leakage) и доп. пятна на пол. R10 не трогаем."""
import json, subprocess, random

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"

def mcp(batch):
    open("Scripts/_mcp_dec2.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec2.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

MS = "/Game/Fab/Megascans/Decals"
CEIL_MS = [f"{MS}/Industrial_Decal_Leak_18_skkvdgfc/Medium/skkvdgfc_tier_2/Materials/MI_skkvdgfc",
           f"{MS}/Leakage_tdfedjwc/Medium/tdfedjwc_tier_2/Materials/MI_tdfedjwc",
           f"{MS}/Tileable_Leakage_tc1fdi2c/Medium/tc1fdi2c_tier_2/Materials/MI_tc1fdi2c"]
WALL_MS = CEIL_MS + [f"{MS}/Rusty_Metal_Utility_Cover_uirlehpn/Medium/uirlehpn_tier_2/Materials/MI_uirlehpn",
                     f"{MS}/Ventilation_Flap_ukgpcapcw/Medium/ukgpcapcw_tier_2/Materials/MI_ukgpcapcw"]
FLOOR_MS = ["/Game/UndergroundTunnel/Materials/MI_Decal_Debris01a",
            f"{MS}/Garbage_Pile_shnmezh/Medium/shnmezh_tier_2/Materials/MI_shnmezh",
            f"{MS}/Small_Garbage_Pile_shnnqwh/Medium/shnnqwh_tier_2/Materials/MI_shnnqwh",
            f"{MS}/Clay_Rocks_shxmlan/Medium/shxmlan_tier_2/Materials/MI_shxmlan",
            f"{MS}/Tile_Rubble_Patches_shqjdzh/Medium/shqjdzh_tier_2/Materials/MI_shqjdzh"]

ROOMS = {
    "R01": (-1300, 780, 1420, 2670),  "R02": (-650, 2240, -390, 710),
    "R03": (2850, 4030, -410, 1030),  "R04": (3860, 4990, 510, 2190),
    "R05": (3200, 4070, 1100, 2470),  "R06": (1150, 3000, 1000, 2480),
    "R07": (3400, 4920, 3000, 4190),  "R08": (4045, 4850, 2495, 5995),
    "R09": (2400, 4600, 4150, 5100),  "R11": (-280, 1880, 4470, 5670),
    "R12": (-700, 1190, 2990, 4990),  "R13": (-980, 990, 2190, 2960),
    "R14": (-1220, -320, 880, 2090),
}
DECAL_CLS = "/Script/Engine.DecalActor"
random.seed(31337)

# 1) переназначить материалы существующим декалям (кроме R10)
REMAT = '''
def run():
    import json, random
    random.seed(555)
    S = 'editor_toolset.toolsets.scene.SceneTools'
    AC = 'editor_toolset.toolsets.actor.ActorTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    ceil_ms = %r
    floor_ms = %r
    done = 0
    for n in ['01','02','03','04','05','06','07','08','09','11','12','13','14']:
        for suf, pool in [('_Потолок_', ceil_ms), ('_Пятно_', floor_ms)]:
            try:
                r = execute_tool(S + '.find_actors', json.dumps({'name': 'К'+n+suf, 'tag': '', 'collision_channels': []}))
                for a in r['returnValue']:
                    c = execute_tool(AC + '.get_components', json.dumps({'actor': {'refPath': a['refPath']}}))
                    for comp in c['returnValue']:
                        cp = comp['refPath']
                        if 'DecalComponent' in cp:
                            m = random.choice(pool)
                            execute_tool(O + '.set_properties', json.dumps({'instance': {'refPath': cp},
                                'values': json.dumps({'decalMaterial': m + '.' + m.split('/')[-1]})}))
                            done += 1
            except Exception:
                pass
    return {'remat': done}
''' % (CEIL_MS, FLOOR_MS)
open("Scripts/_mcp_remat.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": REMAT}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_remat.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print("remat:", out.strip().splitlines()[-1][:150], flush=True)

FIX_TEMPLATE = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for pref in %r:
        try:
            r = execute_tool(S + '.find_actors', json.dumps({'name': pref, 'tag': '', 'collision_channels': []}))
            for a in r['returnValue']:
                execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': %r}))
                total += 1
        except Exception:
            pass
    return {'moved': total}
'''
def fix_folders(prefixes, folder):
    script = FIX_TEMPLATE % (prefixes, folder)
    open("Scripts/_mcp_dec2_fix.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": script}}]))
    subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec2_fix.json"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")

DECALMAT_TEMPLATE = '''
def run():
    import json
    AC = 'editor_toolset.toolsets.actor.ActorTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    pairs = %r
    done = 0
    for ref, mat in pairs:
        try:
            c = execute_tool(AC + '.get_components', json.dumps({'actor': {'refPath': ref}}))
            for comp in c['returnValue']:
                cp = comp['refPath']
                if 'DecalComponent' in cp:
                    execute_tool(O + '.set_properties', json.dumps({'instance': {'refPath': cp},
                        'values': json.dumps({'decalMaterial': mat + '.' + mat.split('/')[-1]})}))
                    done += 1
        except Exception:
            pass
    return {'mat_done': done}
'''
def set_decal_mats(pairs):
    for i in range(0, len(pairs), 20):
        script = DECALMAT_TEMPLATE % (pairs[i:i+20],)
        open("Scripts/_mcp_dec2_mat.json", "w").write(json.dumps(
            [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
              "tool": "execute_tool_script", "args": {"script": script}}]))
        subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_dec2_mat.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")

# 2) досыпка: стенные потёки + доп. пятна на полу
mat_jobs = []
for room, (X0, X1, Y0, Y1) in ROOMS.items():
    n = room[1:]
    w, h = X1 - X0, Y1 - Y0
    area = w * h / 10000.0
    n_wall = max(2, round((2 * (w + h) / 100.0) / 10))
    n_extra = max(1, round(area / 100))
    # стены
    spots = []
    step = 900
    x = X0 + 350
    while x < X1 - 350:
        spots.append((x, Y0 + 5, 90)); spots.append((x, Y1 - 5, -90))
        x += step + random.uniform(-200, 200)
    y = Y0 + 350
    while y < Y1 - 350:
        spots.append((X0 + 5, y, 0)); spots.append((X1 - 5, y, 180))
        y += step + random.uniform(-200, 200)
    random.shuffle(spots)
    for i, (wx, wy, yaw) in enumerate(spots[:n_wall]):
        nm = f"К{n}_Стена_{i:02d}"
        s = random.uniform(1.5, 3.0)
        r = mcp([{"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": "add_to_scene_from_class", "args": {
            "actor_type": {"refPath": DECAL_CLS}, "name": nm,
            "xform": {"location": {"x": wx, "y": wy, "z": random.uniform(120, 320)},
                      "rotation": {"pitch": 0, "yaw": yaw, "roll": random.uniform(-6, 6)},
                      "scale": {"x": 1.0, "y": s, "z": s}}}}])
        if r and r[0] and r[0].get("returnValue"):
            mat_jobs.append((r[0]["returnValue"]["refPath"], random.choice(WALL_MS)))
    # доп. пятна на полу (кучи мусора, камни, обломки плитки)
    pts = [{"x": random.uniform(X0 + 100, X1 - 100), "y": random.uniform(Y0 + 100, Y1 - 100)}
           for _ in range(n_extra)]
    res = mcp([{"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": 480},
        "end": {"x": p["x"], "y": p["y"], "z": -300}}} for p in pts])
    for i, (p, r0) in enumerate(zip(pts, res)):
        if not r0 or r0.get("returnValue") is None:
            continue
        z = 480 - r0["returnValue"]
        if not (-90 <= z <= 160):
            continue
        nm = f"К{n}_Пятно2_{i:02d}"
        s = random.uniform(1.2, 2.5)
        r = mcp([{"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": "add_to_scene_from_class", "args": {
            "actor_type": {"refPath": DECAL_CLS}, "name": nm,
            "xform": {"location": {"x": p["x"], "y": p["y"], "z": z + 2},
                      "rotation": {"pitch": -90, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": 1.0, "y": s, "z": s}}}}])
        if r and r[0] and r[0].get("returnValue"):
            mat_jobs.append((r[0]["returnValue"]["refPath"], random.choice(FLOOR_MS)))
    print(f"{room}: стены {n_wall}, доп.пятна {n_extra}", flush=True)
    fix_folders([f"К{n}_Стена_", f"К{n}_Пятно2_"], f"Decals/Room_{n}")

print(f"new decal mats: {len(mat_jobs)}", flush=True)
set_decal_mats(mat_jobs)
mcp([{"toolset": "editor_toolset.toolsets.asset.AssetTools", "tool": "save_assets",
      "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
print("saved", flush=True)
