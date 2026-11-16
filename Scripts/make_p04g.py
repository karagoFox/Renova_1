import json

script = '''import json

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

def run():
    old = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
               {"name": "CALIB_P04", "tag": "", "collision_channels": []})["returnValue"]
    for o in old:
        call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": o})
    old = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
               {"name": "CALIB_MK", "tag": "", "collision_channels": []})["returnValue"]
    for o in old:
        call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": o})
    rots = [(-90,0,0),(-90,90,0),(-90,180,0),(-90,-90,0)]
    LM = 70.0/1407.3   # marker length 70 cm
    s25 = 25.0/49.6
    for i, rot in enumerate(rots):
        x = 1300 + i*133
        spawn(P04, "CALIB_P04_D%d" % i, [x, -300, 300], rot, (1.0,1.0,1.0))
        # markers: +X, -X, +Y, -Y at arm height z=300, ends 15 cm from center
        spawn(P02, "CALIB_MK_%d_E" % i, [x+85, -300, 300], (0,0,0), (LM, s25, s25))
        spawn(P02, "CALIB_MK_%d_W" % i, [x-15, -300, 300], (0,0,0), (LM, s25, s25))
        spawn(P02, "CALIB_MK_%d_N" % i, [x, -215, 300], (0,90,0), (LM, s25, s25))
        spawn(P02, "CALIB_MK_%d_S" % i, [x, -385, 300], (0,90,0), (LM, s25, s25))
    call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_class",
         {"actor_type": {"refPath": "/Script/Engine.PointLight"}, "name": "CALIB_P04_L4",
          "xform": {"location": {"x": 1500, "y": -300, "z": 480},
                    "rotation": {"pitch": 0, "yaw": 0, "roll": 0},
                    "scale": {"x": 1, "y": 1, "z": 1}}})
    return {"ok": True}
'''

json.dump({"script": script}, open('Scripts/calib_p04g.args.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written')
