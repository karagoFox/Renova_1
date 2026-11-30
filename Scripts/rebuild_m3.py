# -*- coding: utf-8 -*-
"""Floor -3 rebuild: full cleanup of placement folders, then reference-accurate layout.
Folders kept: Structures_M3, Blockout_M3 (architecture, stairs flight).
Deleted: Details_M3, System_M3, Growth_M3 (all actors from snapshot).
"""
import json, math, os, re, subprocess, sys

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
TMP = os.path.join(WS, "Scripts/tmp_m3")
LAYOUT = json.load(open(os.path.join(WS, "Scripts/layouts/floor_minus3_v3.json"), encoding="utf-8"))
LP = LAYOUT["lift"]["plan_px"]; LW = LAYOUT["lift"]["world"]
MPP = LAYOUT["scale_m_per_px"] * 100.0
ROOMS = {r["name"]: r for r in LAYOUT["rooms"]}

def p2w(px, py):
    return ((px - LP[0]) * MPP + LW[0], (py - LP[1]) * MPP + LW[1])

def run_batch(calls, tag):
    fn = os.path.join(TMP, "rb_%s.json" % tag)
    with open(fn, "w") as f:
        json.dump(calls, f)
    out = subprocess.run(["python", MCP, "batch", "@" + fn], capture_output=True, text=True)
    txt = (out.stdout or "") + (out.stderr or "")
    open(os.path.join(TMP, "rb_out_%s.txt" % tag), "w", encoding="utf-8").write(txt)
    return txt

def scn(tool, args):
    return {"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": tool, "args": args}

# ---------------- cleanup ----------------
def cleanup():
    snap = json.load(open(os.path.join(WS, "Saved/m3_snapshot_before_clean.json")))
    kill = [a for a in snap if a["folder"].split("/")[0] in ("Details_M3", "System_M3", "Growth_M3")]
    print("cleanup actors:", len(kill))
    calls = [scn("remove_from_scene", {"actor": {"refPath": a["ref"]}}) for a in kill]
    ok = 0
    for i in range(0, len(calls), 50):
        txt = run_batch(calls[i:i + 50], "clean_%d" % i)
        ok += txt.count(" ok")
    print("deleted:", ok)

# ---------------- placement plan ----------------
UT = "/Game/UndergroundTunnel/Meshes/Props/"
FAB_TANKS = "/Game/Fab/Tanks_with_pipes_-_industrial_equipment/tanks_with_pipes_industrial_equipment/StaticMeshes/tanks_with_pipes_industrial_equipment"
FAB_BOILER = "/Game/Fab/Factory_Boiler_and_metal_tanks/factory_boiler_and_metal_tanks/StaticMeshes/factory_boiler_and_metal_tanks"
LIQ = "/Game/Fab/Liquid_storage_models_pack/liquid_storage_models_pack/StaticMeshes/liquid_storage_models_pack"
FAB_FAN = "/Game/Fab/Fans_For_Metro/fans_for_metro/StaticMeshes/fans_for_metro"
FAB_FAN1 = FAB_FAN + "1"
COPPER = "/Game/Fab/Copper_Pipe_Section/copper_pipe_section/StaticMeshes/copper_pipe_section"
MY = "/Game/MY_Content/Floor_-3/Models/"
PUMP = MY + "SM_pump_unit"; FILT = MY + "SM_filter_column"; VALV = MY + "SM_valve_stand"
HEAT = MY + "SM_heat_exchanger"; COMP = MY + "SM_compressor_v2"
BLOB = "/Game/Growth/Meshes/UV/Growth_blob_"
EGG_S = "/Game/Growth/Meshes/Egg_Shell"; EGG_C = "/Game/Growth/Meshes/Egg_Core"
PIPE02 = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"

SP = []
def add(asset, name, room, px, py, yaw=0.0, scale=1.0, zoff=None):
    SP.append(dict(asset=asset, name=name, room=room, px=px, py=py, yaw=yaw, scale=scale, zoff=zoff))

def valves_ring(room, cx, cy, radius_px, n, start_deg=0):
    for k in range(n):
        a = math.radians(start_deg + 360.0 * k / n)
        px = cx + radius_px * math.cos(a)
        py = cy + radius_px * math.sin(a)
        yaw = math.degrees(a) + 180.0  # face pool center
        add(VALV, "H_KlapanR10_%02d" % (k + 1), room, px, py, yaw)

# R03 pump hall A: 3 pumps along west wall, valves east, copper north
add(PUMP, "H_Nasos_01", "Room_03", 385, 200, 90)
add(PUMP, "H_Nasos_02", "Room_03", 385, 265, 90)
add(PUMP, "H_Nasos_03", "Room_03", 385, 330, 90)
add(VALV, "H_Klapan_01", "Room_03", 595, 190, 0)
add(VALV, "H_Klapan_02", "Room_03", 595, 320, 0)
add(COPPER, "H_TrubaS_01", "Room_03", 500, 178, 0)
add(UT + "SM_ElectricalBox04a", "H_Shit_01", "Room_03", 335, 240, 90, 1.0, 160.0)
add(UT + "SM_GasCan01a", "H_Kanistra_01", "Room_03", 615, 340, 40)

# R04 pump hall B
add(PUMP, "H_Nasos_04", "Room_04", 775, 185, 90)
add(PUMP, "H_Nasos_05", "Room_04", 775, 280, 90)
add(VALV, "H_Klapan_03", "Room_04", 920, 330, 180)
add(FAB_FAN, "H_Vent_01", "Room_04", 955, 200, -90, 1.0, 260.0)
add(UT + "SM_ElectricalBox05c", "H_Shit_02", "Room_04", 735, 250, 90, 1.0, 160.0)

# R05 clean water reservoir: tanks at north edge, east side, pool center free
add(FAB_TANKS, "H_BakSistema_01", "Room_05", 1040, 130, 0)
add(LIQ + "1", "H_Bak_01", "Room_05", 1090, 300, 0)
add(UT + "SM_Oildrum01a", "H_Bochka_01", "Room_05", 990, 385, 0)
add(UT + "SM_Oildrum01b", "H_Bochka_02", "Room_05", 1008, 388, 30)

# R06 reagent reservoir (danger zone): boilers north, drums SW, center free
add(FAB_BOILER, "H_Boiler_01", "Room_06", 420, 425, 0)
add(FAB_BOILER, "H_Boiler_02", "Room_06", 480, 425, 0)
add(LIQ + "2", "H_Bak_02", "Room_06", 570, 435, 90)
add(UT + "SM_Oildrum01a", "H_Bochka_03", "Room_06", 395, 520, 0)
add(UT + "SM_Oildrum01a", "H_Bochka_04", "Room_06", 413, 522, 70)
add(UT + "SM_Oildrum01b", "H_Bochka_05", "Room_06", 404, 503, 0)
add(UT + "SM_WoodCrate01a", "H_Yashik_01", "Room_06", 368, 500, 0)

# R08 filtration 1: 4 columns along north wall
for i, fx in enumerate([828, 863, 898, 933]):
    add(FILT, "H_Filtr_%02d" % (i + 1), "Room_08", fx, 435, 0)
add(VALV, "H_Klapan_04", "Room_08", 830, 510, 180)

# R09 filtration 2: 5 columns along north edge
for i, fx in enumerate([1000, 1035, 1070, 1105, 1140]):
    add(FILT, "H_Filtr_%02d" % (i + 5), "Room_09", fx, 435, 0)
add(VALV, "H_Klapan_05", "Room_09", 1000, 515, 180)
add(VALV, "H_Klapan_06", "Room_09", 1120, 515, 180)

# R10 central node: 6 valves around circular pool, NO railings
valves_ring("Room_10", 701, 634.5, 62, 6, start_deg=30)
add(UT + "SM_ElectricalBox04a", "H_Shit_03", "Room_10", 618, 560, 90, 1.0, 160.0)

# R11 valve battery: two rows of 4
for i, vx in enumerate([380, 430, 480, 530]):
    add(VALV, "H_KlapanR11_%02d" % (i + 1), "Room_11", vx, 590, 0)
for i, vx in enumerate([380, 430, 480, 530]):
    add(VALV, "H_KlapanR11_%02d" % (i + 5), "Room_11", vx, 655, 180)

# R12 heat exchange: 4 VERTICAL vessels in a row (filter_column mesh, metal pipe material)
for i, hx in enumerate([1010, 1050, 1090, 1130]):
    add(FILT, "H_Teplo_%02d" % (i + 1), "Room_12", hx, 660, 0)
add(UT + "SM_ElectricalBox05c", "H_Shit_04", "Room_12", 1210, 690, -90, 1.0, 160.0)
add(UT + "SM_WoodPallet01c", "H_Pallet_02", "Room_12", 890, 770, 0)

# R13 compressor hall
add(COMP, "H_Kompressor_01", "Room_13", 420, 770, 0)
add(COMP, "H_Kompressor_02", "Room_13", 420, 830, 0)
add(FAB_FAN1, "H_Vent_02", "Room_13", 595, 790, -90, 1.0, 260.0)
add(UT + "SM_GasCan01a", "H_Kanistra_02", "Room_13", 520, 850, 0)
add(UT + "SM_Oildrum01a", "H_Bochka_06", "Room_13", 555, 845, 0)
add(UT + "SM_Dolly01a", "H_Telezhka_01", "Room_13", 370, 740, 20)

# R14 storage: shelves along south and north walls, crates, clear spawn approach
for i, sx in enumerate([320, 370, 420, 470]):
    add(UT + ("SM_MetalShelf01b" if i % 2 == 0 else "SM_MetalShelf02b"),
        "H_Stellazh_%02d" % (i + 1), "Room_14", sx, 1000, 0)
for i, sx in enumerate([320, 370, 420]):
    add(UT + ("SM_MetalShelf02b" if i % 2 == 0 else "SM_MetalShelf01b"),
        "H_Stellazh_%02d" % (i + 5), "Room_14", sx, 885, 180)
add(UT + "SM_WoodCrate01a", "H_Yashik_02", "Room_14", 500, 990, 10)
add(UT + "SM_WoodCrate02a", "H_Yashik_03", "Room_14", 522, 990, -15)
add(UT + "SM_WoodPallet01a", "H_Pallet_03", "Room_14", 545, 985, 0)
add(UT + "SM_Oildrum01b", "H_Bochka_07", "Room_14", 300, 950, 0)
add(UT + "SM_Tire01a", "H_Shina_01", "Room_14", 350, 940, 0)

# R15: sign only (stairs flight kept)
add(UT + "SM_Sign01a", "H_Znak_01", "Room_15", 700, 870, 180, 1.0, 150.0)

# R16 drain tunnel: debris SE, one drum
add(UT + "SM_DebrisPile02a", "H_Oblomki_01", "Room_16", 1100, 1000, 120)
add(UT + "SM_DebrisPile03a", "H_Oblomki_02", "Room_16", 1150, 950, 40)
add(UT + "SM_Oildrum01a", "H_Bochka_08", "Room_16", 900, 820, 0)

# ---------------- growth: corner clusters per reference (rust/eggs on walls) ----------------
# small clusters in room corners, away from doors; clutch near wet rooms only
GROW = []
def gadd(asset, name, room, px, py, scale, yaw=0.0):
    GROW.append(dict(asset=asset, name=name, room=room, px=px, py=py, yaw=yaw, scale=scale))

def corner_blobs(room, corners, n_each=2, seed=0):
    x0, y0 = ROOMS[room]["x0"], ROOMS[room]["y0"]
    x1, y1 = ROOMS[room]["x1"], ROOMS[room]["y1"]
    pts = {"nw": (x0 + 12, y0 + 12), "ne": (x1 - 12, y0 + 12),
           "sw": (x0 + 12, y1 - 12), "se": (x1 - 12, y1 - 12)}
    idx = 0
    for c in corners:
        bx, by = pts[c]
        for k in range(n_each):
            idx += 1
            ox = ((idx * 37 + seed * 11) % 14) - 7
            oy = ((idx * 53 + seed * 7) % 14) - 7
            sz = ["S", "M", "M", "L"][idx % 4]
            sc = 1.0 if sz == "S" else (0.9 if sz == "M" else 0.7)
            gadd(BLOB + sz, "K%s_Nalet_%02d" % (room.split("_")[1], idx), room,
                 bx + ox, by + oy, sc, yaw=(idx * 47) % 360)

for r in ["Room_03", "Room_04", "Room_05", "Room_06", "Room_08", "Room_09",
          "Room_10", "Room_11", "Room_12", "Room_13", "Room_14", "Room_16"]:
    corner_blobs(r, ["nw", "ne", "sw", "se"], n_each=1)

# clutches with eggs near wet rooms (R05, R09, R16) at pool shores
for room, cx, cy in [("Room_05", 980, 100), ("Room_09", 1190, 530), ("Room_16", 1180, 1030)]:
    gadd("/Game/Growth/Meshes/UV/Growth_cluster", "K%s_Kladka_01" % room.split("_")[1], room, cx, cy, 0.9)
    for k in range(5):
        a = math.radians(k * 72)
        ex = cx + 10 * math.cos(a); ey = cy + 10 * math.sin(a)
        gadd(EGG_S, "K%s_Ikrinka_%02d" % (room.split("_")[1], k + 1), room, ex, ey, 0.38)
        gadd(EGG_C, "K%s_Ikrinka_%02d_Core" % (room.split("_")[1], k + 1), room, ex, ey, 0.38)

ALL = SP + GROW

# ---------------- traces ----------------
def traces():
    calls = []
    for s in ALL:
        if s.get("zoff") is None:
            x, y = p2w(s["px"], s["py"])
            calls.append(scn("trace_world", {"start": {"x": x, "y": y, "z": 700.0},
                                             "end": {"x": x, "y": y, "z": 560.0}}))
    txt = run_batch(calls, "trace")
    dists = [None if m == "null" else float(m)
             for m in re.findall(r'"returnValue"\s*:\s*([0-9.]+|null)', txt)]
    zi = 0
    for s in ALL:
        if s.get("zoff") is None:
            dd = dists[zi] if zi < len(dists) else None
            zi += 1
            z = 605.0 if dd is None else 700.0 - dd
            if not (560.0 <= z <= 700.0):
                z = 605.0
            s["z"] = z
        else:
            s["z"] = 605.0 + s["zoff"]
    json.dump(ALL, open(os.path.join(TMP, "rb_spawns.json"), "w"), ensure_ascii=True, indent=1)
    print("trace points done:", zi)

# ---------------- spawn ----------------
def spawn():
    data = json.load(open(os.path.join(TMP, "rb_spawns.json")))
    calls = []
    for s in data:
        x, y = p2w(s["px"], s["py"])
        calls.append(scn("add_to_scene_from_asset", {
            "asset_path": s["asset"], "name": s["name"],
            "xform": {"location": {"x": x, "y": y, "z": s["z"]},
                      "rotation": {"pitch": 0.0, "yaw": float(s["yaw"]), "roll": 0.0},
                      "scale": {"x": s["scale"], "y": s["scale"], "z": s["scale"]}},
            "snap_to_ground": False}))
    refs = []
    CH = 40
    for i in range(0, len(calls), CH):
        txt = run_batch(calls[i:i + CH], "spawn_%d" % i)
        if "ERROR" in txt:
            print("ERR chunk", i, txt[:300])
        refs += re.findall(r'"refPath":"([^"]+)"', txt)
        print("chunk", i, "refs", len(refs))
    json.dump(refs, open(os.path.join(TMP, "rb_refs.json"), "w"))
    print("spawned:", len(refs), "of", len(calls))

def folders():
    refs = json.load(open(os.path.join(TMP, "rb_refs.json")))
    data = json.load(open(os.path.join(TMP, "rb_spawns.json")))
    calls = []
    for ref, s in zip(refs, data):
        top = "Growth_M3" if s["name"].startswith("K") else "Details_M3"
        stage = ""
        if top == "Growth_M3":
            stage = "/02_Patina" if "Nalet" in s["name"] else "/03_Clutch"
        calls.append(scn("set_actor_folder", {"actor": {"refPath": ref},
                                              "folder_path": top + "/" + s["room"] + stage}))
    CH = 40
    for i in range(0, len(calls), CH):
        run_batch(calls[i:i + CH], "fold_%d" % i)
    print("folders:", len(calls))

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("cleanup", "all"):
        cleanup()
    if mode in ("trace", "all"):
        traces()
    if mode in ("spawn", "all"):
        spawn()
    if mode in ("folders", "all"):
        folders()
