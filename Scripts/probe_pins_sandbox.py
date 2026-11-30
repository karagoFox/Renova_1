# -*- coding: utf-8 -*-
"""Проба: имена пинов текстуры, VertexColor, ComponentMask, Saturate, CheapContrast."""
import json

M = 'editor_toolset.toolsets.material.MaterialTools.'


def run():
    def call(tool, args):
        res = execute_tool(M + tool, json.dumps(args))
        rv = res['returnValue'] if 'returnValue' in res else res
        return json.loads(json.dumps(rv))

    mat = {'refPath': '/Game/MY_Content/Materials/M_Surface_Master.M_Surface_Master'}
    report = {}
    for cls in ('MaterialExpressionTextureSampleParameter2D',
                'MaterialExpressionVertexColor',
                'MaterialExpressionComponentMask',
                'MaterialExpressionSaturate',
                'MaterialExpressionScalarParameter',
                'MaterialExpressionTextureCoordinate'):
        try:
            r = call('add_expression', {
                'material_or_function': mat,
                'expression_class': {'refPath': '/Script/Engine.' + cls},
                'x': 3000, 'y': 3000})
            ref = r.get('refPath') if isinstance(r, dict) else None
            report[cls + '_raw'] = r
            if not ref:
                report[cls] = 'ADD FAILED: %s' % r
                continue
            outs = call('get_expression_output_names', {'expression': {'refPath': ref}})
            ins = call('get_expression_input_names', {'expression': {'refPath': ref}})
            report[cls] = {'in': ins, 'out': outs}
        except Exception as e:
            report[cls] = 'ERR %s' % str(e)[:150]
    try:
        classes = call('list_expression_classes', {'material_or_function': mat})
        names = [c for c in json.dumps(classes).split('"') if 'Contrast' in c or 'ontrast' in c]
        report['contrast_classes'] = names[:20]
    except Exception as e:
        report['classes_err'] = str(e)[:200]
    return report
