import json, math
SCN='editor_toolset.toolsets.scene.SceneTools.'
ACT='editor_toolset.toolsets.actor.ActorTools.'
def run():
    def call(prefix, tool, args):
        res = execute_tool(prefix+tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))
    def trace(a,b,c,d,e,f):
        return call(SCN,'trace_world',{'start':{'x':a,'y':b,'z':c},'end':{'x':d,'y':e,'z':f}})
    actors = call(SCN,'get_actors_in_folder',{'folder_path':'Generated_Level4_Lights_And_Wires/Lamps'})
    bad=[]
    for a in actors:
        rp=a['refPath']
        t=call(ACT,'get_actor_transform',{'actor':{'refPath':rp}})
        l=t['location']; r=t['rotation']
        rad=math.radians(r['yaw'])
        nx,ny=math.cos(rad),math.sin(rad)
        # назад в стену
        back=trace(l['x'],l['y'],l['z'],l['x']-nx*20.0,l['y']-ny*20.0,l['z'])
        # вниз с шагом в комнату
        down=trace(l['x']+nx*30.0,l['y']+ny*30.0,l['z'],l['x']+nx*30.0,l['y']+ny*30.0,l['z']-700.0)
        name=rp.split('.')[-1]
        if back is None or back>8.0 or down is None:
            bad.append('%s x=%.0f y=%.0f z=%.0f yaw=%.0f back=%s down=%s' % (name,l['x'],l['y'],l['z'],r['yaw'],back,down))
    return {'log':['bad %d of %d'%(len(bad),len(actors))]+bad}
