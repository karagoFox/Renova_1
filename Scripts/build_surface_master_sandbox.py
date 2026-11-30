# -*- coding: utf-8 -*-
"""M_Surface_Master: базовый бетон + vertex-paint слои R=лужи, G=грязь, B=мясо.
Все текстуры и силы — параметры, чтобы тюнить в MaterialInstance."""
import json

M = 'editor_toolset.toolsets.material.MaterialTools.'
O = 'editor_toolset.toolsets.object.ObjectTools.'
A = 'editor_toolset.toolsets.asset.AssetTools.'

DIR = '/Game/MY_Content/Materials'
NAME = 'M_Surface_Master'

UT = '/Game/UndergroundTunnel/Textures/Concrete/'
MS = '/Game/Fab/Megascans/Surfaces/Damaged_Wall_Plaster_vl3mejalw/Medium/vl3mejalw_tier_2/Textures/'
ZS = '/Game/ZombiSkinMaterial/Textures/'

DEF = {
    'BaseColorTex': UT + 'T_ConcreteFloor01a_BaseColor.T_ConcreteFloor01a_BaseColor',
    'BaseNormalTex': UT + 'T_ConcreteFloor01a_Normal.T_ConcreteFloor01a_Normal',
    'BaseORMTex': UT + 'T_ConcreteFloor01a_OcclusionRoughnessMetallic.T_ConcreteFloor01a_OcclusionRoughnessMetallic',
    'DirtColorTex': MS + 'T_vl3mejalw_2K_B.T_vl3mejalw_2K_B',
    'DirtORMTex': MS + 'T_vl3mejalw_2K_ORM.T_vl3mejalw_2K_ORM',
    'MeatColorTex': ZS + 'T_ZombieSkinMaterial1_basecolor.T_ZombieSkinMaterial1_basecolor',
    'MeatNormalTex': ZS + 'T_ZombieSkinMaterial1_normal.T_ZombieSkinMaterial1_normal',
    'MeatRoughTex': ZS + 'T_ZombieSkinMaterial1_roughness.T_ZombieSkinMaterial1_roughness',
    'BreakupTex': MS + 'T_vl3mejalw_2K_B.T_vl3mejalw_2K_B',
}
SAMPLERS = {
    'BaseColorTex': 'SAMPLERTYPE_Color',
    'BaseNormalTex': 'SAMPLERTYPE_Normal',
    'BaseORMTex': 'SAMPLERTYPE_LinearColor',
    'DirtColorTex': 'SAMPLERTYPE_Color',
    'DirtORMTex': 'SAMPLERTYPE_Masks',
    'MeatColorTex': 'SAMPLERTYPE_LinearColor',
    'MeatNormalTex': 'SAMPLERTYPE_Normal',
    'MeatRoughTex': 'SAMPLERTYPE_LinearColor',
    'BreakupTex': 'SAMPLERTYPE_Color',
}


def run():
    log = []

    def call(prefix, tool, args):
        res = execute_tool(prefix + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    mat = {'refPath': '%s/%s.%s' % (DIR, NAME, NAME)}
    try:
        call(A, 'delete', {'path': '%s/%s' % (DIR, NAME)})
        log.append('old deleted')
    except Exception:
        pass
    call(M, 'create_material', {'folder_path': DIR, 'asset_name': NAME})
    log.append(NAME + ' created')

    def add(cls, x, y):
        r = call(M, 'add_expression', {
            'material_or_function': mat,
            'expression_class': {'refPath': '/Script/Engine.' + cls},
            'x': x, 'y': y})
        rv = r if isinstance(r, dict) else {}
        return rv.get('refPath')

    def setp(ref, values):
        try:
            call(O, 'set_properties', {
                'instance': {'refPath': ref}, 'values': json.dumps(values)})
        except Exception as e:
            log.append('setp ERR %s: %s' % (ref.rsplit('.', 1)[-1], str(e)[:100]))

    def con(frm, to, to_input, frm_out=''):
        call(M, 'connect_expressions', {
            'from_expression': {'refPath': frm}, 'from_output_name': frm_out,
            'to_expression': {'refPath': to}, 'to_input_name': to_input})

    def out(expr, prop, out_name=''):
        call(M, 'connect_to_output', {
            'material_or_function': mat, 'expression': {'refPath': expr},
            'output_name': out_name, 'material_property': prop})

    def const(x, y, v):
        n = add('MaterialExpressionConstant', x, y)
        setp(n, {'R': v})
        return n

    def scalar(x, y, name, v):
        n = add('MaterialExpressionScalarParameter', x, y)
        setp(n, {'ParameterName': name, 'DefaultValue': v})
        return n

    def vec(x, y, name, rgb):
        n = add('MaterialExpressionVectorParameter', x, y)
        setp(n, {'ParameterName': name,
                 'DefaultValue': {'R': rgb[0], 'G': rgb[1], 'B': rgb[2], 'A': 1.0}})
        return n

    def tex(x, y, name):
        n = add('MaterialExpressionTextureSampleParameter2D', x, y)
        setp(n, {'ParameterName': name,
                 'Texture': {'refPath': DEF[name]},
                 'SamplerType': SAMPLERS[name]})
        return n

    def texobj(x, y, name):
        n = add('MaterialExpressionTextureObjectParameter', x, y)
        setp(n, {'ParameterName': name,
                 'Texture': {'refPath': DEF[name]},
                 'SamplerType': SAMPLERS[name]})
        return n

    WAT = ('/Engine/Functions/Engine_MaterialFunctions01/'
           'Texturing/WorldAlignedTexture.WorldAlignedTexture')
    WAN = ('/Engine/Functions/Engine_MaterialFunctions01/'
           'Texturing/WorldAlignedNormal.WorldAlignedNormal')

    def funcall(x, y, func_path):
        n = add('MaterialExpressionMaterialFunctionCall', x, y)
        setp(n, {'MaterialFunction': {'refPath': func_path}})
        return n

    def oneminus(x, y, src, ch):
        n = add('MaterialExpressionOneMinus', x, y)
        con(src, n, '', ch)
        return n

    def rgbmask(x, y, src):
        n = add('MaterialExpressionComponentMask', x, y)
        setp(n, {'R': True, 'G': True, 'B': True, 'A': False})
        con(src, n, '')
        return n

    def mask(x, y, src, ch):
        n = add('MaterialExpressionComponentMask', x, y)
        setp(n, {'R': ch == 'R', 'G': ch == 'G', 'B': ch == 'B',
                 'A': False})
        con(src, n, '', ch)
        return n

    def lerp(x, y, a, b, alpha):
        n = add('MaterialExpressionLinearInterpolate', x, y)
        con(a, n, 'A'); con(b, n, 'B'); con(alpha, n, 'Alpha')
        return n

    def mult(x, y, a, b):
        n = add('MaterialExpressionMultiply', x, y)
        con(a, n, 'A'); con(b, n, 'B')
        return n

    X0 = -2400
    # --- входы: мировые XY-координаты (тайлинг = повторов на метр) ---
    vc = add('MaterialExpressionVertexColor', X0, -400)
    wp = add('MaterialExpressionWorldPosition', X0, 200)
    wpm = add('MaterialExpressionComponentMask', X0 + 200, 200)
    setp(wpm, {'R': True, 'G': True, 'B': False, 'A': False})
    con(wp, wpm, '', '')
    cm = const(X0 + 200, 320, 0.01)
    wxy = mult(X0 + 380, 200, wpm, cm)

    p_bt = scalar(X0 + 200, 60, 'BaseTiling', 0.5)
    p_dt = scalar(X0 + 200, 360, 'DirtTiling', 0.5)
    p_mt = scalar(X0 + 200, 660, 'MeatTiling', 0.5)
    p_brt = scalar(X0 + 200, 960, 'BreakupTiling', 0.08)
    uv_b = mult(X0 + 560, 20, wxy, p_bt)
    uv_d = mult(X0 + 560, 320, wxy, p_dt)
    uv_m = mult(X0 + 560, 620, wxy, p_mt)
    uv_br = mult(X0 + 560, 920, wxy, p_brt)

    # --- текстуры ---
    # базовый слой — трипланар (без растяжек на вертикальных гранях)
    p_btsize = scalar(X0 + 560, -320, 'BaseTexSize', 200.0)
    t_base = texobj(X0 + 700, -100, 'BaseColorTex')
    t_bn = texobj(X0 + 700, 140, 'BaseNormalTex')
    t_bo = texobj(X0 + 700, 380, 'BaseORMTex')
    s_base = funcall(X0 + 920, -100, WAT)
    con(t_base, s_base, 'TextureObject'); con(p_btsize, s_base, 'TextureSize')
    s_bo = funcall(X0 + 920, 380, WAT)
    con(t_bo, s_bo, 'TextureObject'); con(p_btsize, s_bo, 'TextureSize')
    s_bn = funcall(X0 + 920, 140, WAN)
    con(t_bn, s_bn, 'TextureObject'); con(p_btsize, s_bn, 'TextureSize')
    s_dirt = tex(X0 + 700, 620, 'DirtColorTex'); con(uv_d, s_dirt, 'UVs')
    s_do = tex(X0 + 700, 860, 'DirtORMTex'); con(uv_d, s_do, 'UVs')
    s_meat = tex(X0 + 700, 1100, 'MeatColorTex'); con(uv_m, s_meat, 'UVs')
    s_mn = tex(X0 + 700, 1340, 'MeatNormalTex'); con(uv_m, s_mn, 'UVs')
    s_mr = tex(X0 + 700, 1580, 'MeatRoughTex'); con(uv_m, s_mr, 'UVs')
    s_brk = tex(X0 + 700, 1820, 'BreakupTex'); con(uv_br, s_brk, 'UVs')

    # --- маски слоёв: vertex color * шум -> contrast ---
    noise = mask(X0 + 980, 1840, s_brk, 'G')
    n_hi = mult(X0 + 1160, 1900, noise, const(X0 + 1160, 1980, 0.7))
    n_add = add('MaterialExpressionAdd', X0 + 1330, 1900)
    con(n_hi, n_add, 'A'); con(const(X0 + 1330, 1980, 0.55), n_add, 'B')

    p_edge = scalar(X0 + 1330, 2050, 'EdgeSharpness', 0.55)
    p_ds = scalar(X0 + 1330, 2130, 'DirtStrength', 1.0)
    p_ms = scalar(X0 + 1330, 2210, 'MeatStrength', 1.0)

    # dirt mask (канал G vertex color), кромка формируется Power
    dm0 = mult(X0 + 1520, 640, vc, n_add)
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': dm0}, 'to_input_name': 'A'})
    om_g = oneminus(X0 + 1360, 700, vc, 'G')
    con(om_g, dm0, 'A'); con(n_add, dm0, 'B')
    dm1 = add('MaterialExpressionPower', X0 + 1700, 640)
    con(dm0, dm1, 'Base'); con(p_edge, dm1, 'Exp')
    dm2 = mult(X0 + 1880, 640, dm1, p_ds)
    dm = add('MaterialExpressionSaturate', X0 + 2050, 640)
    con(dm2, dm, '')

    # meat mask (канал B)
    mm0 = mult(X0 + 1520, 1120, vc, n_add)
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': mm0}, 'to_input_name': 'A'})
    om_b = oneminus(X0 + 1360, 1180, vc, 'B')
    con(om_b, mm0, 'A'); con(n_add, mm0, 'B')
    mm1 = add('MaterialExpressionPower', X0 + 1700, 1120)
    con(mm0, mm1, 'Base'); con(p_edge, mm1, 'Exp')
    mm2 = mult(X0 + 1880, 1120, mm1, p_ms)
    mm = add('MaterialExpressionSaturate', X0 + 2050, 1120)
    con(mm2, mm, '')

    # puddle mask — мягкая, без шума (канал R)
    pm = add('MaterialExpressionSaturate', X0 + 2050, -380)
    om_r = oneminus(X0 + 1880, -380, vc, 'R')
    con(om_r, pm, '')

    # --- альбедо ---
    p_dirt_tint = vec(X0 + 980, 700, 'DirtTint', (0.45, 0.36, 0.28))
    dirt_col = mult(X0 + 1160, 620, s_dirt, rgbmask(X0 + 1100, 700, p_dirt_tint))
    a1 = lerp(X0 + 2240, -40, s_base, dirt_col, dm)
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': a1}, 'to_input_name': 'A'})
    con(s_base, a1, 'A', 'XYZ Texture')
    p_meat_tint = vec(X0 + 980, 1180, 'MeatTint', (1.0, 0.85, 0.8))
    meat_col = mult(X0 + 1160, 1100, s_meat, rgbmask(X0 + 1100, 1180, p_meat_tint))
    a2 = lerp(X0 + 2420, -40, a1, meat_col, mm)
    p_pud_tint = vec(X0 + 2240, -320, 'PuddleTint', (0.55, 0.62, 0.55))
    p_pud_dark = scalar(X0 + 2240, -220, 'PuddleDarken', 0.4)
    pud_mul = mult(X0 + 2420, -300, rgbmask(X0 + 2360, -380, p_pud_tint), p_pud_dark)
    pud_col = mult(X0 + 2600, -220, a2, pud_mul)
    a3 = lerp(X0 + 2780, -40, a2, pud_col, pm)
    out(a3, 'MP_BaseColor')

    # --- шероховатость ---
    br = mask(X0 + 980, 400, s_bo, 'G')
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': br}, 'to_input_name': ''})
    con(s_bo, br, '', 'XYZ Texture')
    dr = mask(X0 + 1160, 880, s_do, 'G')
    r1 = lerp(X0 + 2240, 400, br, dr, dm)
    mr = mask(X0 + 1160, 1600, s_mr, 'R')
    r2 = lerp(X0 + 2420, 400, r1, mr, mm)
    p_pud_rough = scalar(X0 + 2600, 480, 'PuddleRoughness', 0.07)
    r3 = lerp(X0 + 2780, 400, r2, p_pud_rough, pm)
    out(r3, 'MP_Roughness')

    # --- нормаль ---
    n1 = lerp(X0 + 2420, 800, s_bn, s_mn, mm)
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': n1}, 'to_input_name': 'A'})
    con(s_bn, n1, 'A', 'XYZ Texture')
    flat = add('MaterialExpressionConstant3Vector', X0 + 2600, 1000)
    setp(flat, {'Constant': {'R': 0.0, 'G': 0.0, 'B': 1.0, 'A': 0.0}})
    pf = mult(X0 + 2600, 900, pm, const(X0 + 2600, 960, 0.85))
    n2 = lerp(X0 + 2780, 800, n1, flat, pf)
    out(n2, 'MP_Normal')

    # --- AO ---
    ao_b = mask(X0 + 980, 460, s_bo, 'R')
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': ao_b}, 'to_input_name': ''})
    con(s_bo, ao_b, '', 'XYZ Texture')
    ao_d = mask(X0 + 1160, 940, s_do, 'R')
    ao1 = lerp(X0 + 2240, 560, ao_b, ao_d, dm)
    out(ao1, 'MP_AmbientOcclusion')
    met = mask(X0 + 980, 520, s_bo, 'B')
    call(M, 'disconnect_expressions', {
        'to_expression': {'refPath': met}, 'to_input_name': ''})
    con(s_bo, met, '', 'XYZ Texture')
    out(met, 'MP_Metallic')

    call(M, 'recompile', {'material_or_function': mat})
    call(A, 'save_assets', {'asset_paths': ['%s/%s' % (DIR, NAME)]})
    log.append('compiled+saved, nodes ok')
    return {'ok': True, 'log': log}
