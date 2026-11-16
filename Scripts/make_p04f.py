import json

script = '''import json

def call(tool, args):
    return execute_tool(tool, json.dumps(args))

def trace(p0, p1):
    r = call("editor_toolset.toolsets.scene.SceneTools.trace_world",
             {"start": {"x": p0[0], "y": p0[1], "z": p0[2]},
              "end": {"x": p1[0], "y": p1[1], "z": p1[2]}})
    return r["returnValue"]

def run():
    rots = [(-90,0,0),(-90,90,0),(-90,180,0),(-90,-90,0)]
    out = {}
    for i, rot in enumerate(rots):
        x = 1300 + i*133
        d = {}
        d["fromE"] = trace([x+90, -300, 300], [x-90, -300, 300])
        d["fromW"] = trace([x-90, -300, 300], [x+90, -300, 300])
        d["fromN"] = trace([x, -210, 300], [x, -390, 300])
        d["fromS"] = trace([x, -390, 300], [x, -210, 300])
        out[str(rot)] = d
    return out
'''

json.dump({"script": script}, open('Scripts/calib_p04f.args.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written')
