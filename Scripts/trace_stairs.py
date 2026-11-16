import unreal, json

sub = unreal.EditorActorSubsystem()
actors = sub.get_all_level_actors()
by_label = {}
for a in actors:
    try:
        by_label[a.get_actor_label()] = a
    except Exception:
        pass

out = {}

def trace_down(actor, x, y):
    start = unreal.Vector(x, y, 400.0)
    end = unreal.Vector(x, y, -200.0)
    for fn in ('line_trace_single',):
        try:
            hit = unreal.SystemLibrary.line_trace_single(
                actor, start, end,
                unreal.CollisionChannel.VISIBILITY,
                True, [], unreal.DrawDebugTrace.NONE, False)
            if hit:
                return {'hit': True, 'z': round(hit.impact_point.z, 1),
                        'actor': hit.actor.get_actor_label() if hit.actor else None}
            return {'hit': False}
        except Exception as e:
            return {'error': str(e)[:120]}

# Марш В: ось длины вдоль Y, центр (2760, 1515.6)
out['SM_R6_Лестница_В'] = {}
for y in range(1400, 1641, 20):
    out['SM_R6_Лестница_В'][str(y)] = trace_down(by_label.get('SM_R6_Лестница_В') or actors[0], 2760, y)

# Марш З: ось длины вдоль Y, центр (960, 1765.6)
out['SM_R6_Лестница_З'] = {}
for y in range(1650, 1891, 20):
    out['SM_R6_Лестница_З'][str(y)] = trace_down(by_label.get('SM_R6_Лестница_З') or actors[0], 960, y)

# Быстрая сверка новых SM_R* акторов: bbox
bounds = {}
for label, a in by_label.items():
    if label.startswith('SM_R'):
        b = a.actor_bounds
        # actor_bounds — BoxSphereBounds; берём expanded_box через get_actor_bounds? проще: bounds
        box = a.bounds if hasattr(a, 'bounds') else None
        try:
            cb = a.get_actor_bounds(False)
            bounds[label] = {
                'min': [round(cb[0].x,1), round(cb[0].y,1), round(cb[0].z,1)],
                'max': [round(cb[1].x,1), round(cb[1].y,1), round(cb[1].z,1)],
            }
        except Exception as e:
            bounds[label] = {'error': str(e)[:100]}
out['bounds'] = bounds

s = json.dumps(out, ensure_ascii=False, indent=1)
print(s)
with open(r'E:\Games-with-AI\Renova 5.8\Scripts\trace_stairs_result.json', 'w', encoding='utf-8') as f:
    f.write(s)
