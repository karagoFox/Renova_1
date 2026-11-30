# -*- coding: utf-8 -*-
"""Place finished equipment models on floor -3 according to layout.
Pass 1: cleanup old H_-prefixed equipment actors.
Pass 2: trace floor Z for each spawn point.
Pass 3: spawn actors, then assign folders.
Usage: python Scripts/place_equipment_m3.py [cleanup|trace|spawn|folders|all]
"""
import json, math, os, subprocess, sys, re

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
LAYOUT = json.load(open(os.path.join(WS, "Scripts/layouts/floor_minus3_v3.json"), encoding="utf-8"))
TMP = os.path.join(WS, "Scripts/tmp_m3")
os.makedirs(TMP, exist_ok=True)

LIFT_PX = LAYOUT["lift"]["plan_px"]; LIFT_W = LAYOUT["lift"]["world"]
MPP = LAYOUT["scale_m_per_px"] * 100.0  # cm per px
Z0 = LAYOUT["z0"]
ROOMS = {r["name"]: r for r in LAYOUT["rooms"]}

def p2w(px, py):
    return ((px - LIFT_PX[0]) * MPP + LIFT_W[0], (py - LIFT_PX[1]) * MPP + LIFT_W[1])

def floor_z(room):
    return Z0 + ROOMS[room]["dz"]

UT = "/Game/UndergroundTunnel/Meshes/Props/"
FAB_TANKS = "/Game/Fab/Tanks_with_pipes_-_industrial_equipment/tanks_with_pipes_industrial_equipment/StaticMeshes/tanks_with_pipes_industrial_equipment"
FAB_BOILER = "/Game/Fab/Factory_Boiler_and_metal_tanks/factory_boiler_and_metal_tanks/StaticMeshes/factory_boiler_and_metal_tanks"
FAB_LIQUID = "/Game/Fab/Liquid_storage_models_pack/liquid_storage_models_pack/StaticMeshes/liquid_storage_models_pack"
FAB_LIQUID1 = FAB_LIQUID + "1"
FAB_LIQUID2 = FAB_LIQUID + "2"
FAB_LIQUID3 = FAB_LIQUID + "3"
FAB_FAN = "/Game/Fab/Fans_For_Metro/fans_for_metro/StaticMeshes/fans_for_metro"
FAB_FAN1 = FAB_FAN + "1"
FAB_COPPER = "/Game/Fab/Copper_Pipe_Section/copper_pipe_section/StaticMeshes/copper_pipe_section"
MY = "/Game/MY_Content/Floor_-3/Models/"
SM_PUMP = MY + "SM_pump_unit"
SM_FILTER = MY + "SM_filter_column"
SM_VALVE = MY + "SM_valve_stand"
SM_HEAT = MY + "SM_heat_exchanger"
SM_COMPR = MY + "SM_compressor"

# spawn entry: (asset, name, room, px, py, yaw_deg, scale, z_mode)
# z_mode: 'floor' -> trace; float offset -> room floor + offset (wall mounted)
SP = []
def add(asset, name, room, px, py, yaw=0.0, scale=1.0, z_mode="floor"):
    SP.append(dict(asset=asset, name=name, room=room, px=px, py=py, yaw=yaw, scale=scale, z_mode=z_mode))

# ---------------- Room_03 pump hall A (329..645, 140..393) ----------------
add(SM_PUMP, "H_Nasos_01", "Room_03", 385, 200, 90)
add(SM_PUMP, "H_Nasos_02", "Room_03", 385, 265, 90)
add(SM_PUMP, "H_Nasos_03", "Room_03", 385, 330, 90)
add(SM_VALVE, "H_Klapan_01", "Room_03", 595, 190, 0)
add(SM_VALVE, "H_Klapan_02", "Room_03", 595, 320, 0)
add(FAB_COPPER, "H_TrubaS_01", "Room_03", 500, 160, 0)
add(UT + "SM_ElectricalBox04a", "H_Shit_01", "Room_03", 335, 240, 90, 1.0, 160.0)
add(UT + "SM_WoodPallet01a", "H_Pallet_01", "Room_03", 620, 360, 15)
add(UT + "SM_GasCan01a", "H_Kanistra_01", "Room_03", 615, 340, 40)

# ---------------- Room_04 pump hall B (729..967, 126..364) ----------------
add(SM_PUMP, "H_Nasos_04", "Room_04", 775, 185, 90)
add(SM_PUMP, "H_Nasos_05", "Room_04", 775, 280, 90)
add(SM_VALVE, "H_Klapan_03", "Room_04", 920, 330, 180)
add(FAB_FAN, "H_Vent_01", "Room_04", 955, 200, -90, 1.0, 260.0)
add(UT + "SM_ElectricalBox05c", "H_Shit_02", "Room_04", 735, 250, 90, 1.0, 160.0)
add(UT + "SM_Bucket01a", "H_Vedro_01", "Room_04", 900, 160, 0)

# ---------------- Room_05 water reservoir (967..1122, 84..407) dz=-100 ----------------
add(FAB_TANKS, "H_BakSistema_01", "Room_05", 1040, 150, 0)
add(FAB_LIQUID, "H_Bak_01", "Room_05", 1085, 300, 0)
add(FAB_LIQUID2, "H_Bak_02", "Room_05", 1000, 340, 90)
add(UT + "SM_Oildrum01a", "H_Bochka_01", "Room_05", 990, 380, 0)
add(UT + "SM_Oildrum01b", "H_Bochka_02", "Room_05", 1008, 385, 30)

# ---------------- Room_06 reagent tanks (364..610, 393..547) ----------------
add(FAB_BOILER, "H_Boiler_01", "Room_06", 420, 430, 0)
add(FAB_BOILER, "H_Boiler_02", "Room_06", 470, 430, 0)
add(FAB_LIQUID1, "H_Bak_03", "Room_06", 560, 440, 90)
add(UT + "SM_Oildrum01a", "H_Bochka_03", "Room_06", 400, 520, 0)
add(UT + "SM_Oildrum01a", "H_Bochka_04", "Room_06", 418, 522, 70)
add(UT + "SM_Oildrum01b", "H_Bochka_05", "Room_06", 409, 505, 0)
add(UT + "SM_Oildrum01b", "H_Bochka_06", "Room_06", 590, 520, 10)
add(UT + "SM_WoodCrate01a", "H_Yashik_01", "Room_06", 370, 500, 0)

# ---------------- Room_08 filtration 1 (799..967, 407..547) ----------------
for i, fx in enumerate([828, 863, 898, 933]):
    add(SM_FILTER, "H_Filtr_%02d" % (i + 1), "Room_08", fx, 435, 0)
add(SM_VALVE, "H_Klapan_04", "Room_08", 830, 510, 180)
add(UT + "SM_Pipe04a_500cm", "H_TrubaS_02", "Room_08", 880, 415, 0)

# ---------------- Room_09 filtration 2 (967..1226, 407..547) dz=-80 ----------------
for i, fx in enumerate([1000, 1035, 1070, 1105, 1140]):
    add(SM_FILTER, "H_Filtr_%02d" % (i + 5), "Room_09", fx, 435, 0)
add(SM_VALVE, "H_Klapan_05", "Room_09", 1000, 515, 180)
add(SM_VALVE, "H_Klapan_06", "Room_09", 1120, 515, 180)
add(UT + "SM_Pipe04a_500cm", "H_TrubaS_03", "Room_09", 1070, 415, 0)

# ---------------- Room_10 central node (610..792, 547..722) dz=-60 ----------------
add(SM_VALVE, "H_Klapan_07", "Room_10", 660, 610, 0)
add(SM_VALVE, "H_Klapan_08", "Room_10", 740, 610, 0)
add(SM_VALVE, "H_Klapan_09", "Room_10", 700, 580, 90)
add(FAB_COPPER, "H_TrubaS_04", "Room_10", 700, 680, 90)
add(UT + "SM_ElectricalBox04a", "H_Shit_03", "Room_10", 618, 560, 90, 1.0, 100.0)

# ---------------- Room_11 valve battery (336..610, 547..715) ----------------
for i, vx in enumerate([380, 430, 480, 530, 580]):
    add(SM_VALVE, "H_Klapan_%02d" % (i + 10), "Room_11", vx, 590, 0)
add(SM_VALVE, "H_Klapan_15", "Room_11", 420, 660, 180)
add(SM_VALVE, "H_Klapan_16", "Room_11", 520, 660, 180)
add(UT + "SM_Pipe04a_500cm", "H_TrubaS_05", "Room_11", 470, 555, 0)
add(UT + "SM_Pipe04b_200cm", "H_TrubaS_06", "Room_11", 360, 630, 90)

# ---------------- Room_12 heat exchange (869..1220, 575..799) ----------------
add(SM_HEAT, "H_Teplo_01", "Room_12", 960, 640, 0)
add(SM_HEAT, "H_Teplo_02", "Room_12", 960, 700, 0)
add(SM_HEAT, "H_Teplo_03", "Room_12", 960, 760, 0)
add(UT + "SM_ElectricalBox05c", "H_Shit_04", "Room_12", 1210, 690, -90, 1.0, 160.0)
add(UT + "SM_WoodPallet01c", "H_Pallet_02", "Room_12", 890, 770, 0)
add(UT + "SM_Paintcan01a", "H_Banka_01", "Room_12", 895, 755, 0)

# ---------------- Room_13 compressor hall (350..603, 715..869) ----------------
add(SM_COMPR, "H_Kompressor_01", "Room_13", 420, 770, 0)
add(SM_COMPR, "H_Kompressor_02", "Room_13", 420, 830, 0)
add(FAB_FAN1, "H_Vent_02", "Room_13", 595, 790, -90, 1.0, 260.0)
add(UT + "SM_GasCan01a", "H_Kanistra_02", "Room_13", 520, 850, 0)
add(UT + "SM_Oildrum01a", "H_Bochka_07", "Room_13", 555, 845, 0)
add(UT + "SM_Dolly01a", "H_Telezhka_01", "Room_13", 370, 740, 20)

# ---------------- Room_14 storage / spawn (294..617, 869..1016) ----------------
# keep clear radius ~45 px around spawn (640,905) -> actually outside room east edge; keep corridor x>560 clear
for i, sx in enumerate([320, 370, 420, 470]):
    add(UT + ("SM_MetalShelf01b" if i % 2 == 0 else "SM_MetalShelf02b"),
        "H_Stellazh_%02d" % (i + 1), "Room_14", sx, 1000, 0)
for i, sx in enumerate([320, 370, 420]):
    add(UT + ("SM_MetalShelf02b" if i % 2 == 0 else "SM_MetalShelf01b"),
        "H_Stellazh_%02d" % (i + 5), "Room_14", sx, 885, 180)
add(UT + "SM_WoodCrate01a", "H_Yashik_02", "Room_14", 500, 990, 10)
add(UT + "SM_WoodCrate02a", "H_Yashik_03", "Room_14", 522, 990, -15)
add(UT + "SM_WoodCrate01a", "H_Yashik_04", "Room_14", 511, 975, 45)
add(UT + "SM_WoodPallet01a", "H_Pallet_03", "Room_14", 545, 985, 0)
add(UT + "SM_Oildrum01b", "H_Bochka_08", "Room_14", 300, 950, 0)
add(UT + "Sm_Cinderblock01a", "H_Blok_01", "Room_14", 480, 905, 30)
add(UT + "SM_Tire01a", "H_Shina_01", "Room_14", 350, 940, 0)

# ---------------- Room_15 transition (673..764, 841..1058) ----------------
add(UT + "SM_Sign01a", "H_Znak_01", "Room_15", 700, 870, 180, 1.0, 150.0)
add(UT + "SM_Oildrum01a", "H_Bochka_09", "Room_15", 690, 1030, 0)

# ---------------- Room_16 drain tunnel (869..1199, 799..1065) dz=-80 ----------------
add(UT + "SM_DebrisPile02a", "H_Oblomki_01", "Room_16", 950, 880, 0)
add(UT + "SM_DebrisPile03a", "H_Oblomki_02", "Room_16", 1100, 1000, 120)
add(UT + "SM_Oildrum01a", "H_Bochka_10", "Room_16", 900, 820, 0)
add(UT + "SM_WoodBoard01a", "H_Doska_01", "Room_16", 1050, 900, 70)

# ---------------- corridors: fans + signs ----------------
add(FAB_FAN, "H_Vent_03", "Corr_09", 800, 415, 0, 1.0, 260.0) if "Corr_09" in ROOMS else None
add(UT + "SM_Sign01a", "H_Znak_02", "Corr_1015", 660, 845, 180, 1.0, 150.0) if "Corr_1015" in ROOMS else None

def run_batch(calls, tag):
    fn = os.path.join(TMP, "batch_%s.json" % tag)
    with open(fn, "w") as f:
        json.dump(calls, f)  # ascii-escaped
    out = subprocess.run(["python", MCP, "batch", "@" + fn], capture_output=True, text=True)
    txt = (out.stdout or "") + (out.stderr or "")
    open(os.path.join(TMP, "out_%s.txt" % tag), "w", encoding="utf-8").write(txt)
    return txt

def scn(tool, args):
    return {"toolset": "editor_toolset.toolsets.scene.SceneTools", "tool": tool, "args": args}

# ---------- pass 1: cleanup ----------
def cleanup():
    prefixes = sorted(set(re.match(r"(H_[A-Za-z]+)", s["name"]).group(1) for s in SP))
    calls = [scn("find_actors", {"name": p, "tag": "", "collision_channels": []}) for p in prefixes]
    txt = run_batch(calls, "find")
    refs = set(re.findall(r'"refPath"\s*:\s*"([^"]+)"', txt))
    print("found to delete:", len(refs))
    if refs:
        calls = [scn("remove_from_scene", {"actor": {"refPath": r}}) for r in sorted(refs)]
        txt = run_batch(calls, "del")
        print(txt.count(" ok"), "deleted")

# NOTE: actor names use latin H_ prefix to avoid encoding issues in MCP JSON files.

# ---------- pass 2: traces ----------
def traces():
    calls = []
    for s in SP:
        if s["z_mode"] == "floor":
            x, y = p2w(s["px"], s["py"])
            calls.append(scn("trace_world", {"start": {"x": x, "y": y, "z": 1050.0},
                                             "end": {"x": x, "y": y, "z": 400.0}}))
    txt = run_batch(calls, "trace")
    dists = []
    for line in txt.splitlines():
        m = re.search(r'"returnValue"\s*:\s*([0-9.]+|null)', line)
        if m:
            dists.append(None if m.group(1) == "null" else float(m.group(1)))
    zi = 0
    ok, skip = 0, 0
    for s in SP:
        if s["z_mode"] == "floor":
            d = dists[zi] if zi < len(dists) else None
            zi += 1
            fz = floor_z(s["room"])
            if d is None:
                z = fz
                s["z_src"] = "fallback"
                skip += 1
            else:
                z = 1050.0 - d
                if abs(z - fz) > 80:
                    z = fz
                    s["z_src"] = "clamped"
                    skip += 1
                else:
                    s["z_src"] = "trace"
                    ok += 1
            s["z"] = z
        else:
            s["z"] = floor_z(s["room"]) + s["z_mode"]
            s["z_src"] = "wall"
    json.dump(SP, open(os.path.join(TMP, "spawns.json"), "w"), ensure_ascii=True, indent=1)
    print("traces ok:%d fallback:%d wall:%d" % (ok, skip, sum(1 for s in SP if s['z_src'] == 'wall')))

# ---------- pass 3: spawn ----------
def spawn():
    data = json.load(open(os.path.join(TMP, "spawns.json")))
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
        for m in re.finditer(r'"refPath"\s*:\s*"([^"]+)"', txt):
            refs.append(m.group(1))
        print("chunk", i, "refs so far", len(refs))
    json.dump(refs, open(os.path.join(TMP, "refs.json"), "w"))
    print("spawned refs:", len(refs), "of", len(calls))

# ---------- pass 4: folders ----------
def folders():
    refs = json.load(open(os.path.join(TMP, "refs.json")))
    data = json.load(open(os.path.join(TMP, "spawns.json")))
    calls = []
    for ref, s in zip(refs, data):
        calls.append(scn("set_actor_folder", {"actor": {"refPath": ref},
                                              "folder_path": "Details_M3/" + s["room"]}))
    CH = 40
    for i in range(0, len(calls), CH):
        run_batch(calls[i:i + CH], "fold_%d" % i)
    print("folders assigned:", len(calls))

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
