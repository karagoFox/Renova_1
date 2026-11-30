# -*- coding: utf-8 -*-
"""Универсальная кластерная расстановка наростов в комнате -4.
Параметры комнаты — в ROOMS ниже; запуск: python scatter_growth_generic.py R11 [R12 ...]
Схема кластеров как в R8 (одобрено владелицей): углы + швы у стен + настенные кучи,
в куче размер убывает от центра к краям, вдавливание с растеканием."""
import json, subprocess, math, random, sys

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
S = "editor_toolset.toolsets.scene.SceneTools"
ASSETS = "editor_toolset.toolsets.asset.AssetTools"
LVL = "/Game/TFPMovement/Demo/Levels/L_Default_DevMap.L_Default_DevMap:PersistentLevel"

H = {"S": ("Growth_blob_S", 70), "M": ("Growth_blob_M", 168), "L": ("Growth_blob_L", 206),
     "W": ("Growth_wall_M", 53), "G": ("Growth_cluster", 186)}
MESH_DIR = "/Game/Growth/Meshes/UV/"

def mcp(batch):
    open("Scripts/_mcp_gen.json", "w").write(json.dumps(batch))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_gen.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    res = []
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try: res.append(json.loads(line))
            except Exception: res.append(None)
    return res

FIX_TEMPLATE = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    r = execute_tool(S + '.find_actors', json.dumps({'name': %r, 'tag': '', 'collision_channels': []}))
    cnt = 0
    for a in r['returnValue']:
        execute_tool(S + '.set_actor_folder', json.dumps({'actor': {'refPath': a['refPath']}, 'folder_path': %r}))
        cnt += 1
    return {'moved': cnt, 'folder': %r}
'''

def fix_folders(prefix, folder):
    """Перенос акторов по префиксу через внутренний execute_tool_script (надёжно)."""
    script = FIX_TEMPLATE % (prefix, folder, folder)
    open("Scripts/_mcp_fixf.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": script}}]))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_fixf.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return out.strip()[-200:]

def scatter_room(room, X0, X1, Y0, Y1, Z0, Z1, density=1.0, seed=44,
                 wall_clusters=True, clutch=False, clutch_count=6, dry_run=False,
                 zwin=None, clutch_xy=None, skip_south=False,
                 folder_name=None, name_prefix=None):
    """density: множитель числа кластеров; clutch: добавить кладку с икринками."""
    random.seed(seed)
    roomnum = room[1:]  # 'R11' -> '11'
    folder = folder_name or f"Growth/Room_{roomnum}/02_Patina"
    clutch_folder = None
    if folder_name:
        clutch_folder = folder_name.rsplit('/', 1)[0] + "/03_Clutch"
    else:
        clutch_folder = f"Growth/Room_{roomnum}/03_Clutch"
    prefix = name_prefix or f"К{roomnum}_Налёт_авто_"
    egg_prefix = f"К{roomnum}_Икринка_авто" if not name_prefix else name_prefix.replace("Налёт", "Икринка").rstrip("_")

    # --- удалить старые авто этой комнаты (по префиксу имени, независимо от папки) ---
    del_script = '''
def run():
    import json
    S = 'editor_toolset.toolsets.scene.SceneTools'
    total = 0
    for prefix in [%r, %r]:
        r = execute_tool(S + '.find_actors', json.dumps({'name': prefix, 'tag': '', 'collision_channels': []}))
        for a in r['returnValue']:
            execute_tool(S + '.remove_from_scene', json.dumps({'actor': {'refPath': a['refPath']}}))
            total += 1
    return {'deleted': total}
''' % (prefix, egg_prefix)
    open("Scripts/_mcp_del.json", "w").write(json.dumps(
        [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
          "tool": "execute_tool_script", "args": {"script": del_script}}]))
    out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_del.json"],
                         capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    print(f"{room}: delete old -> {out.strip()[-120:]}", flush=True)

    # --- план кластеров ---
    area = (X1-X0)*(Y1-Y0)/10000.0  # м2
    centers = [(X0+70, Y0+70, "floor"), (X1-70, Y0+70, "floor"),
               (X0+70, Y1-70, "floor"), (X1-70, Y1-70, "floor")]
    if skip_south:
        centers = [c for c in centers if c[1] > (Y0+Y1)/2]
    n_floor_clusters = max(len(centers), round((len(centers) + area/60.0) * density))
    # доп. кластеры вдоль пристенных швов
    extra = n_floor_clusters - len(centers)
    tries = 0
    while extra > 0 and tries < 100:
        tries += 1
        side = random.randrange(4)
        if skip_south and side == 2:
            continue
        if side == 0:   pt = (X0+60, random.uniform(Y0+300, Y1-300))
        elif side == 1: pt = (X1-60, random.uniform(Y0+300, Y1-300))
        elif side == 2: pt = (random.uniform(X0+300, X1-300), Y0+60)
        else:           pt = (random.uniform(X0+300, X1-300), Y1-60)
        if all(math.hypot(pt[0]-c[0], pt[1]-c[1]) > 420 for c in centers):
            centers.append((pt[0], pt[1], "floor"))
            extra -= 1
    if wall_clusters:
        centers.append((X0+2, (Y0+Y1)/2 - (Y1-Y0)*0.18, "wallX0"))
        centers.append((X1-2, (Y0+Y1)/2 + (Y1-Y0)*0.18, "wallX1"))

    def cluster_members(cx, cy, kind):
        members = []
        if kind == "floor":
            members.append((0, 0, "L", 0.32))
            for k in range(random.randint(2, 3)):
                ang = random.uniform(0, 6.28); r = random.uniform(130, 190)
                members.append((r*math.cos(ang), r*math.sin(ang), "M", 0.25))
            for k in range(random.randint(3, 5)):
                ang = random.uniform(0, 6.28); r = random.uniform(210, 300)
                members.append((r*math.cos(ang), r*math.sin(ang), "S", 0.18))
        else:
            members.append((0, 0, "W", 0.30))
            for k in range(random.randint(2, 3)):
                dy = random.uniform(-160, 160); dz = random.uniform(-40, 120)
                members.append((dy, dz, "S", 0.2))
        return members

    plan = []
    for cx, cy, kind in centers:
        for dx, dy, mkey, df in cluster_members(cx, cy, kind):
            if kind == "floor":
                px, py = cx+dx, cy+dy
                if not (X0+25 <= px <= X1-25 and Y0+25 <= py <= Y1-25):
                    continue
                plan.append({"kind": "floor", "x": px, "y": py, "mesh": mkey, "df": df})
            else:
                plan.append({"kind": kind, "dy": dx, "dz": dy, "cx": cx, "cy": cy, "mesh": mkey, "df": df})

    # --- кладка с икринками (у воды/в центре заражения) ---
    egg_plan = []
    if clutch:
        bx, by = clutch_xy if clutch_xy else ((X0+X1)/2, Y0+120)
        for i in range(clutch_count):
            ang = random.uniform(0, 6.28); r = random.uniform(20, 90)
            egg_plan.append({"x": bx + r*math.cos(ang), "y": by + r*math.sin(ang),
                             "egg": random.choice(["1_1", "1_2", "1_3"])})

    floor_pts = [p for p in plan if p["kind"] == "floor"] + egg_plan
    batch = [{"toolset": S, "tool": "trace_world", "args": {
        "start": {"x": p["x"], "y": p["y"], "z": Z1-10},
        "end": {"x": p["x"], "y": p["y"], "z": Z0-250}}} for p in floor_pts]
    res = mcp(batch) if floor_pts else []
    for p, r in zip(floor_pts, res):
        if r and r.get("returnValue") is not None:
            z = Z1-10 - r["returnValue"]
            if zwin is None or (zwin[0] <= z <= zwin[1]):
                p["z"] = z
    print(f"{room}: floor traced {sum(1 for p in floor_pts if 'z' in p)}/{len(floor_pts)}", flush=True)

    if dry_run:
        print(f"{room}: plan {len(plan)} blobs + {len(egg_plan)} eggs (dry run)", flush=True)
        return

    # --- спавн ---
    spawned = []
    idx = 0
    batch = []
    for p in plan:
        if p["kind"] == "floor" and "z" not in p:
            continue
        asset, hgt = H[p["mesh"]]
        df = p["df"] * random.uniform(0.9, 1.1)
        d = hgt*df
        s_t = 1 + 0.9*df
        s_n = 1 - 0.35*df
        yaw = random.uniform(0, 360)
        if p["kind"] == "floor":
            loc = {"x": p["x"], "y": p["y"], "z": p["z"]-d}
            rot = {"pitch": random.uniform(-6, 6), "yaw": yaw, "roll": random.uniform(-6, 6)}
            scale = {"x": s_t, "y": s_t, "z": s_n}
        else:
            west = p["kind"] == "wallX0"
            n = (1, 0, 0) if west else (-1, 0, 0)
            wx = X0+2 if west else X1-2
            wy = p["cy"] + p["dy"]
            wz = Z0 + 60 + p["dz"]
            pitch = 90.0 + random.uniform(-6, 6)
            yaw = math.degrees(math.atan2(n[1], n[0])) + random.uniform(-10, 10)
            if p["mesh"] == "W":
                roll = -90 + random.uniform(-15, 15)
                scale = {"x": s_t, "y": s_n, "z": s_t}
            else:
                roll = random.uniform(-8, 8)
                scale = {"x": s_t, "y": s_t, "z": s_n}
            rot = {"pitch": pitch, "yaw": yaw, "roll": roll}
            loc = {"x": wx - n[0]*d, "y": wy, "z": wz}
        name = f"{prefix}{idx:03d}"
        idx += 1
        batch.append({"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"{MESH_DIR}{asset}", "name": name,
            "xform": {"location": loc, "rotation": rot, "scale": scale}, "snap_to_ground": False}})
        spawned.append((name, folder))
        if len(batch) >= 30:
            mcp(batch); batch = []
    if batch:
        mcp(batch)
    # --- яйца ---
    for i, e in enumerate(egg_plan):
        if "z" not in e:
            continue
        diam = {"1_1": 107, "1_2": 43, "1_3": 70}[e["egg"]] * 0.375
        nm = f"{egg_prefix}_{i:02d}"
        batch = [{"toolset": S, "tool": "add_to_scene_from_asset", "args": {
            "asset_path": f"/Game/Growth/Meshes/{e['egg']}", "name": nm,
            "xform": {"location": {"x": e["x"], "y": e["y"], "z": e["z"]},
                      "rotation": {"pitch": 0, "yaw": random.uniform(0, 360), "roll": 0},
                      "scale": {"x": 0.375, "y": 0.375, "z": 0.375}}, "snap_to_ground": False}}]
        mcp(batch)
        spawned.append((nm, clutch_folder))
    print(f"{room}: spawned {len(spawned)}", flush=True)
    # раскладка по папкам через внутренний скрипт (прямые вызовы с кириллицей молча падают)
    print(fix_folders(prefix, folder), flush=True)
    if clutch:
        print(fix_folders(egg_prefix, clutch_folder), flush=True)
    mcp([{"toolset": ASSETS, "tool": "save_assets", "args": {"asset_paths": ["/Game/TFPMovement/Demo/Levels/L_Default_DevMap"]}}])
    print(f"{room}: DONE", flush=True)

if __name__ == "__main__":
    # комната: (X0,X1,Y0,Y1, Z0,Z1, zwin, clutch_xy)
    ROOMS = {
        'R11': (-280, 1880, 4470, 5670, -145, 505, (-60, 80), (800, 4700)),
        'R12': (-700, 1190, 2990, 4990, -45, 505, (-30, 100), (300, 3100)),
        'R01': (-1300, 780, 1420, 2670, 0, 505, (-20, 130), (-1100, 2500)),
        'R02': (-650, 2240, -390, 710, 0, 505, (20, 150), None),
        'R03': (2850, 4030, -410, 1030, 0, 505, (80, 150), None),
        'R04': (3860, 4990, 510, 2190, 0, 505, (80, 150), None),
        'R05': (3200, 4070, 1100, 2470, 0, 505, (80, 150), None),
        'R07': (3400, 4920, 3000, 4190, -45, 505, (-60, 200), None),
        'R09': (2400, 4600, 4150, 5100, -95, 505, (-100, 150), None),
        'R10': (1540, 3130, 2870, 4370, 0, 505, (-20, 80), None),
        'R13': (-980, 990, 2190, 2960, 0, 505, (-20, 150), None),
        'R14': (-1220, -320, 880, 2090, 0, 505, (40, 150), None),
    }
    args = sys.argv[1:]
    dry = '--dry' in args
    keys = [a for a in args if not a.startswith('--')]
    for key in keys:
        X0, X1, Y0, Y1, Z0, Z1, zw, cxy = ROOMS[key]
        water = key in ('R11', 'R12')
        dens = 1.3 if key == 'R12' else (0.6 if key == 'R11' else 1.0)
        # R1: спавн — южная стена чистая, кладка маленькая (3 икринки)
        is_r1 = key == 'R01'
        scatter_room(key, X0, X1, Y0, Y1, Z0, Z1,
                     density=dens,
                     seed=abs(hash(key)) % 10000,
                     clutch=water or is_r1,
                     clutch_count=(7 if water else (3 if is_r1 else 0)),
                     zwin=zw, clutch_xy=cxy, dry_run=dry,
                     skip_south=is_r1)
