# -*- coding: utf-8 -*-
"""Визуальный пробник: 4 горизонтальных уголка (ротаторы дампа) scale 0.625,
заглушки-стабы на всех 4 горизонтальных торцах, снимок сверху."""
import json

SCRIPT = r'''
import json

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

P04 = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04"
P02 = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe02"

def spawn(asset, name, loc, rot, scale):
    r = call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",
             {"asset_path": asset, "name": name,
              "xform": {"location": {"x": loc[0], "y": loc[1], "z": loc[2]},
                        "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                        "scale": {"x": scale[0], "y": scale[1], "z": scale[2]}}})
    return r["returnValue"]

# полууголок: натив bbox 0.625: x/y полуоси 26.7(длинная, у W/E или N/S ротатора) и 12.4
# для scale 0.625: полуоси A=26.7, B=12.4
def run():
    for pat in ("CALIB_VP",):
        old = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
                   {"name": pat, "tag": "", "collision_channels": []})["returnValue"]
        for o in old:
            call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": o})
    rots = [(0,0,90),(0,-90,90),(0,90,-90),(0,180,90)]
    s25 = 25.0/49.6
    A, B = 26.7, 12.4   # полуоси bbox (длинная/короткая) на scale 0.625
    STUBL = 55.0        # длина стаба снаружи
    LN = 1407.3
    for i, rot in enumerate(rots):
        x, y, z = 9000 + i*400, -3000, 445
        spawn(P04, "CALIB_VP_E_%d" % i, [x, y, z], rot, (0.625,0.625,0.625))
        # стабы: торцы по X на +/-A, по Y на +/-A (длинная полуось по обеим осям - накроем все варианты)
        # вдоль X: rot (0,0,0), pivot=max; вдоль Y: rot (0,90,0)
        # E-торец (x+A): стаб снаружи, от (x+A+STUBL) до (x+A+1.5)
        spawn(P02, "CALIB_VP_S_%d_E" % i, [x+A+1.5+STUBL, y, z], (0,0,0), ((STUBL+3)/LN, s25, s25))
        spawn(P02, "CALIB_VP_S_%d_W" % i, [x-A-1.5, y, z], (0,0,0), ((STUBL+3)/LN, s25, s25))
        spawn(P02, "CALIB_VP_S_%d_N" % i, [x, y-A-1.5, z], (0,90,0), ((STUBL+3)/LN, s25, s25))
        spawn(P02, "CALIB_VP_S_%d_S" % i, [x, y+A+1.5+STUBL, z], (0,90,0), ((STUBL+3)/LN, s25, s25))
    call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_class",
         {"actor_type": {"refPath": "/Script/Engine.PointLight"}, "name": "CALIB_VP_L",
          "xform": {"location": {"x": 9600, "y": -3000, "z": 900},
                    "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
                    "scale": {"x": 1, "y": 1, "z": 1}}})
    # снимок строго сверху на середину ряда
    call("editor_toolset.toolsets.editor.EditorAppToolset.CaptureViewport",
         {"captureTransform": {"location": {"x": 9600, "y": -3000, "z": 445},
                             "rotation": {"pitch": -90, "yaw": 0, "roll": 0}},
          "resolution": {"x": 1600, "y": 700}, "fov": 60})
    return {"ok": True}
'''

json.dump({"script": SCRIPT}, open('Scripts/probe_vis.args.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written')
