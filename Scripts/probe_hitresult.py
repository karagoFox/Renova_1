import unreal

world = unreal.EditorLevelLibrary.get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(
    world, unreal.Vector(100, 0, 200), unreal.Vector(100, 0, -500),
    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [],
    unreal.DrawDebugTrace.NONE, True)
unreal.log(f"hit: {hit}")
if hit:
    unreal.log(f"HitResult tuple: {hit.to_tuple()}")
unreal.log(f"SystemLibrary trace variants: {[a for a in dir(unreal.SystemLibrary) if 'trace' in a]}")
unreal.log(f"GameplayStatics hit helpers: {[a for a in dir(unreal.GameplayStatics) if 'hit' in a.lower()]}")
