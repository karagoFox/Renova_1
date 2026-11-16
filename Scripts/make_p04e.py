import json

script = '''import json

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

P04 = "/Game/MY_Content/Art/Models/PipesKit/modular_industrial_pipes_01_modular_industrial_pipes_01_pipe04"

def run():
    old = call("editor_toolset.toolsets.scene.SceneTools.find_actors",
               {"name": "CALIB_P04", "tag": "", "collision_channels": []})["returnValue"]
    for o in old:
        call("editor_toolset.toolsets.scene.SceneTools.remove_from_scene", {"actor": o})
    rots = [(-90,0,0),(-90,90,0),(-90,180,0),(-90,-90,0)]
    out = []
    for i, rot in enumerate(rots):
        r = call("editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_asset",
                 {"asset_path": P04, "name": "CALIB_P04_D%d" % i,
                  "xform": {"location": {"x": 1300+i*133, "y": -300, "z": 300},
                            "rotation": {"pitch": rot[0], "yaw": rot[1], "roll": rot[2]},
                            "scale": {"x": 1.0, "y": 1.0, "z": 1.0}}})
        ref = r["returnValue"]
        b = call("editor_toolset.toolsets.actor.ActorTools.get_actor_bounds", {"actor": ref})["returnValue"]
        xf = call("editor_toolset.toolsets.actor.ActorTools.get_actor_transform", {"actor": ref})["returnValue"]
        loc = xf["location"]
        sx = round(b["max"]["x"]-b["min"]["x"],1)
        sy = round(b["max"]["y"]-b["min"]["y"],1)
        sz = round(b["max"]["z"]-b["min"]["z"],1)
        cx = round((b["max"]["x"]+b["min"]["x"])/2-loc["x"],1)
        cy = round((b["max"]["y"]+b["min"]["y"])/2-loc["y"],1)
        cz = round((b["max"]["z"]+b["min"]["z"])/2-loc["z"],1)
        out.append({"rot": rot, "size": [sx,sy,sz], "coff": [cx,cy,cz]})
    return {"probes": out}
'''

json.dump({"script": script}, open('Scripts/calib_p04e.args.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written')
