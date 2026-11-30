# -*- coding: utf-8 -*-
"""Строит M_Egg_Shell (translucent fresnel + IOR 1.37) и M_Egg_Core (subsurface
градиент + SSS), оба с медленной расфазированной пульсацией. Идемпотентно:
существующие ассеты удаляются и создаются заново."""
import json, subprocess

MCP = "E:/Kimi-projects/daimon-share/daimon/runtime/kimi-code/home/plugins/managed/unreal-engine/skills/unreal-mcp/scripts/ue-mcp.py"

SCRIPT = r'''
def run():
    import json
    M = 'editor_toolset.toolsets.material.MaterialTools'
    O = 'editor_toolset.toolsets.object.ObjectTools'
    A = 'editor_toolset.toolsets.asset.AssetTools'
    log = []

    def build(name, kind):
        base = '/Game/Growth/Materials/%s.%s' % (name, name)
        mat = {'refPath': base}
        try:
            execute_tool(A + '.delete', json.dumps({'path': '/Game/Growth/Materials/' + name}))
        except Exception:
            pass
        execute_tool(M + '.create_material', json.dumps({'folder_path': '/Game/Growth/Materials', 'asset_name': name}))
        log.append(name + ' created')

        def add(cls, x, y):
            r = execute_tool(M + '.add_expression', json.dumps({
                'material_or_function': mat,
                'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': x, 'y': y}))
            rv = r['returnValue']
            return rv.get('refPath') if isinstance(rv, dict) else None

        def setp(ref, values):
            try:
                execute_tool(O + '.set_properties', json.dumps({'instance': {'refPath': ref}, 'values': json.dumps(values)}))
            except Exception as e:
                log.append('setp ERR ' + str(e)[:120])

        def con(frm, to, to_input, frm_out=''):
            execute_tool(M + '.connect_expressions', json.dumps({
                'from_expression': {'refPath': frm}, 'from_output_name': frm_out,
                'to_expression': {'refPath': to}, 'to_input_name': to_input}))

        def out(expr, prop, out_name=''):
            execute_tool(M + '.connect_to_output', json.dumps({
                'material_or_function': mat,
                'expression': {'refPath': expr}, 'output_name': out_name,
                'material_property': prop}))

        def pulse_chain(x0, y0):
            """возвращает ref ноды с heartbeat-огибающей (0..1) с расфазировкой"""
            n_time = add('MaterialExpressionTime', x0, y0)
            n_spd = add('MaterialExpressionConstant', x0, y0 + 120)
            setp(n_spd, {'R': 0.2})
            n_mult = add('MaterialExpressionMultiply', x0 + 200, y0)
            con(n_time, n_mult, 'A'); con(n_spd, n_mult, 'B')
            n_objpos = add('MaterialExpressionObjectPositionWS', x0, y0 + 260)
            n_c3v = add('MaterialExpressionConstant3Vector', x0, y0 + 420)
            setp(n_c3v, {'Constant': {'R': 12.9898, 'G': 78.233, 'B': 37.719, 'A': 0.0}})
            n_dot = add('MaterialExpressionDotProduct', x0 + 200, y0 + 300)
            con(n_objpos, n_dot, 'A'); con(n_c3v, n_dot, 'B')
            n_sin = add('MaterialExpressionSine', x0 + 380, y0 + 300)
            con(n_dot, n_sin, '')
            n_c43k = add('MaterialExpressionConstant', x0 + 380, y0 + 440)
            setp(n_c43k, {'R': 43758.5453})
            n_mul1 = add('MaterialExpressionMultiply', x0 + 540, y0 + 320)
            con(n_sin, n_mul1, 'A'); con(n_c43k, n_mul1, 'B')
            n_frac = add('MaterialExpressionFrac', x0 + 700, y0 + 320)
            con(n_mul1, n_frac, '')
            n_c2pi = add('MaterialExpressionConstant', x0 + 700, y0 + 460)
            setp(n_c2pi, {'R': 6.2831853})
            n_mul2 = add('MaterialExpressionMultiply', x0 + 860, y0 + 320)
            con(n_frac, n_mul2, 'A'); con(n_c2pi, n_mul2, 'B')
            n_add = add('MaterialExpressionAdd', x0 + 1040, y0)
            con(n_mult, n_add, 'A'); con(n_mul2, n_add, 'B')
            n_sine = add('MaterialExpressionSine', x0 + 1200, y0)
            con(n_add, n_sine, '')
            n_c0 = add('MaterialExpressionConstant', x0 + 1200, y0 + 140)
            setp(n_c0, {'R': 0.0})
            n_max = add('MaterialExpressionMax', x0 + 1360, y0)
            con(n_sine, n_max, 'A'); con(n_c0, n_max, 'B')
            n_c6 = add('MaterialExpressionConstant', x0 + 1360, y0 + 140)
            setp(n_c6, {'R': 6.0})
            n_pow = add('MaterialExpressionPower', x0 + 1520, y0)
            con(n_max, n_pow, 'Base'); con(n_c6, n_pow, 'Exp')
            return n_pow

        def wpo(x0, y0, amp):
            n_hb = pulse_chain(x0, y0)
            n_amp = add('MaterialExpressionScalarParameter', x0 + 1700, y0 + 140)
            setp(n_amp, {'ParameterName': 'PulseAmp', 'DefaultValue': amp})
            n_mul = add('MaterialExpressionMultiply', x0 + 1860, y0)
            con(n_hb, n_mul, 'A'); con(n_amp, n_mul, 'B')
            n_vn = add('MaterialExpressionVertexNormalWS', x0 + 1860, y0 - 160)
            n_mulv = add('MaterialExpressionMultiply', x0 + 2020, y0)
            con(n_mul, n_mulv, 'A'); con(n_vn, n_mulv, 'B')
            out(n_mulv, 'MP_WorldPositionOffset')

        if kind == 'shell':
            # настройки бленда
            for prop_name, val in [('blendMode', 'BLEND_TRANSLUCENT')]:
                try:
                    setp(base, {prop_name: val})
                    log.append(prop_name + ' ok')
                except Exception as e:
                    log.append(prop_name + ' ERR ' + str(e)[:90])
            n_fr = add('MaterialExpressionFresnel', -1800, -200)
            try:
                setp(n_fr, {'Exponent': 2.75})
            except Exception as e:
                log.append('fresnel exp ERR ' + str(e)[:60])
            # base color lerp
            n_cy = add('MaterialExpressionConstant3Vector', -1800, -450)
            setp(n_cy, {'Constant': {'R': 0.78, 'G': 0.70, 'B': 0.38, 'A': 1.0}})
            n_cp = add('MaterialExpressionConstant3Vector', -1800, -620)
            setp(n_cp, {'Constant': {'R': 0.58, 'G': 0.50, 'B': 0.22, 'A': 1.0}})
            n_lerpc = add('MaterialExpressionLinearInterpolate', -1550, -450)
            con(n_cy, n_lerpc, 'A'); con(n_cp, n_lerpc, 'B'); con(n_fr, n_lerpc, 'Alpha')
            out(n_lerpc, 'MP_BaseColor')
            # opacity lerp
            n_oa = add('MaterialExpressionConstant', -1800, 50)
            setp(n_oa, {'R': 0.55})
            n_ob = add('MaterialExpressionConstant', -1800, 220)
            setp(n_ob, {'R': 0.9})
            n_lerpo = add('MaterialExpressionLinearInterpolate', -1550, 100)
            con(n_oa, n_lerpo, 'A'); con(n_ob, n_lerpo, 'B'); con(n_fr, n_lerpo, 'Alpha')
            out(n_lerpo, 'MP_Opacity')
            # roughness / refraction
            n_r = add('MaterialExpressionConstant', -1800, 450)
            setp(n_r, {'R': 0.5})
            out(n_r, 'MP_Roughness')
            n_rf = add('MaterialExpressionConstant', -1800, 650)
            setp(n_rf, {'R': 1.37})
            out(n_rf, 'MP_Refraction')
            wpo(-2400, 900, 0.12)
        else:
            # core: subsurface
            try:
                setp(base, {'shading_model': 'MSM_SUBSURFACE'})
                log.append('shading_model ok')
            except Exception as e:
                log.append('shading_model ERR ' + str(e)[:90])
            n_op = add('MaterialExpressionObjectPositionWS', -1800, -100)
            n_sc = add('MaterialExpressionConstant', -1800, 60)
            setp(n_sc, {'R': 0.05})
            n_mulp = add('MaterialExpressionMultiply', -1620, -60)
            con(n_op, n_mulp, 'A'); con(n_sc, n_mulp, 'B')
            n_noise = add('MaterialExpressionNoise', -1450, -60)
            try:
                setp(n_noise, {'Scale': 1.0})
            except Exception:
                pass
            con(n_mulp, n_noise, 'World Position')
            n_c1 = add('MaterialExpressionConstant3Vector', -1450, -260)
            setp(n_c1, {'Constant': {'R': 0.961, 'G': 0.690, 'B': 0.337, 'A': 1.0}})  # F5B056
            n_c2 = add('MaterialExpressionConstant3Vector', -1450, -440)
            setp(n_c2, {'Constant': {'R': 0.851, 'G': 0.220, 'B': 0.118, 'A': 1.0}})  # D9381E
            n_lerp = add('MaterialExpressionLinearInterpolate', -1200, -200)
            con(n_c1, n_lerp, 'A'); con(n_c2, n_lerp, 'B')
            con(n_noise, n_lerp, 'Alpha')
            out(n_lerp, 'MP_BaseColor')
            n_sss = add('MaterialExpressionConstant3Vector', -1450, -650)
            setp(n_sss, {'Constant': {'R': 1.0, 'G': 0.42, 'B': 0.05, 'A': 1.0}})
            out(n_sss, 'MP_SubsurfaceColor')
            n_r = add('MaterialExpressionConstant', -1450, 200)
            setp(n_r, {'R': 0.5})
            out(n_r, 'MP_Roughness')
            n_o = add('MaterialExpressionConstant', -1450, 380)
            setp(n_o, {'R': 0.3})
            out(n_o, 'MP_Opacity')
            wpo(-2400, 1100, 1.0)

        execute_tool(M + '.recompile', json.dumps({'material_or_function': mat}))
        execute_tool(A + '.save_assets', json.dumps({'asset_paths': ['/Game/Growth/Materials/' + name]}))
        log.append(name + ' saved')

    build('M_Egg_Shell', 'shell')
    return {'log': log}
'''

open("Scripts/_mcp_eggmats.json", "w").write(json.dumps(
    [{"toolset": "editor_toolset.toolsets.programmatic.ProgrammaticToolset",
      "tool": "execute_tool_script", "args": {"script": SCRIPT}}]))
out = subprocess.run(["python", MCP, "batch", "@Scripts/_mcp_eggmats.json"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
print(out[-3500:])
