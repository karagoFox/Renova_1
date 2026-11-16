import unreal

out = []
names = [n for n in dir(unreal) if 'fab' in n.lower()]
out.append('unreal fab names: ' + json.dumps(names))
try:
    import json
    out.append('FabLibrary: ' + json.dumps([n for n in dir(unreal.FabLibrary)]))
except Exception as e:
    out.append('FabLibrary err: ' + str(e))
try:
    ps = unreal.get_editor_subsystem(unreal.PluginsSubsystem)
    out.append('plugins: ' + json.dumps([p.get_name() for p in ps.get_enabled_plugins() if 'fab' in p.get_name().lower()]))
except Exception as e:
    out.append('plugins err: ' + str(e))
print('\n'.join(out))
