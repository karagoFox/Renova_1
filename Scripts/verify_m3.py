# -*- coding: utf-8 -*-
"""Verify floor -3 vs reference: top-down scheme + viewport captures of R03/R10/R12."""
import json, os, subprocess

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"
TMP = os.path.join(WS, "Scripts/tmp_m3")
L = json.load(open(os.path.join(WS, "Scripts/layouts/floor_minus3_v3.json"), encoding="utf-8"))
LP = L["lift"]["plan_px"]; LW = L["lift"]["world"]; MPP = L["scale_m_per_px"] * 100.0

def p2w(px, py):
    return ((px - LP[0]) * MPP + LW[0], (py - LP[1]) * MPP + LW[1])

# --- scheme ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sp = json.load(open(os.path.join(TMP, "rb_spawns.json")))
fig, ax = plt.subplots(figsize=(13, 12))
for r in L["rooms"]:
    ax.add_patch(plt.Rectangle((r["x0"], r["y0"]), r["x1"] - r["x0"], r["y1"] - r["y0"],
                               fill=False, ec="gray", lw=1))
    ax.text((r["x0"] + r["x1"]) / 2, (r["y0"] + r["y1"]) / 2,
            r["name"].replace("Room_", "R").replace("Corr_", "C"),
            ha="center", va="center", fontsize=7, color="gray")
for s in sp:
    col = "tab:purple" if s["name"].startswith("K") else "tab:red"
    ax.plot(s["px"], s["py"], "o", ms=3, color=col)
ax.set_xlim(280, 1240); ax.set_ylim(1080, 0); ax.set_aspect("equal")
ax.set_title("Floor -3 final placement (red=equipment, purple=growth)")
fig.savefig(os.path.join(TMP, "scheme_final.png"), dpi=110)
print("scheme saved")

# --- viewport captures ---
def cap(name, px, py, z, pitch, yaw):
    x, y = p2w(px, py)
    calls = [
        {"toolset": "EditorToolset.EditorAppToolset", "tool": "SetCameraTransform",
         "args": {"transform": {"location": {"x": x, "y": y, "z": z},
                                "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0.0}}}},
        {"toolset": "EditorToolset.EditorAppToolset", "tool": "CaptureViewport",
         "args": {"captureTransform": {"location": {"x": x, "y": y, "z": z},
                                       "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0.0}},
                  "annotations": [], "bShowUI": False}},
    ]
    fn = os.path.join(TMP, "cap_%s.json" % name)
    with open(fn, "w") as f:
        json.dump(calls, f)
    out = subprocess.run(["python", MCP, "--out", os.path.join(TMP, "shots"), "batch", "@" + fn],
                         capture_output=True, text=True)
    print(name, out.stdout[-200:], out.stderr[-200:])

# R03 pump hall: view from NE toward pumps (west wall)
cap("R03", 600, 180, 900, -25, 135)
# R10 central node: top-ish view of pool + valves
cap("R10", 701, 560, 950, -55, 90)
# R12 heat exchangers row
cap("R12", 950, 740, 900, -20, 45)
