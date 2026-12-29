"""Tests for contract_check.py. Run: python -B -m pytest -p no:cacheprovider tools/test_contract_check.py

They cover files that cannot be read and the rules CCK-60 to CCK-63 with the solver variant sets. The other rules are checked on both example packages.
"""
import json
import os

import pytest

import contract_check as cc

PROFILE = {'id': 'test', 'metrics': {'metersPerUnit': 1, 'upAxis': 'Z'},
           'ontology': {'taxonomies': {'class': {}}, 'source_id_authority': 'a', 'source_id_kind': 'type', 'source_id_scope': 's'}}
MISSING = 'is missing; put the file there or correct the path'
SERVER = 'is on a server and cannot be checked here; run the checker where the server can be reached'
VARIANT = """def Xform "Hall" (
    kind = "assembly"
    variants = {
        string look = "a"
    }
    prepend variantSets = "look"
)
{
    variantSet "look" = {
        "a" {
        }
        "b" (
            %s
        ) {
            def "Extra" (
                %s
            )
            {
            }
        }
    }
}
"""


def layer(root, body='', *sublayers):
    names = ', '.join(f'@{name}@' for name in sublayers)
    return f'''#usda 1.0
(
    defaultPrim = "{root}"
    metersPerUnit = 1
    subLayers = [{names}]
    upAxis = "Z"
)
{body}'''


def scene(body='', *sublayers):
    return layer('Hall', f'def Xform "Hall" (\n    kind = "assembly"\n)\n{{\n{body}}}\n', *sublayers)


def asset(name, body='', kind='component', labels='["box"]'):
    return layer(name, f'''def Xform "{name}" (
    kind = "{kind}"
    apiSchemas = ["SemanticsLabelsAPI:class"]
    assetInfo = {{
        string sourceId = "x"
    }}
)
{{
    token[] semantics:labels:class = {labels}
{body}}}
''')


def use(name, file, arc='references', kind=''):
    return f'def "{name}" (\n    {kind}\n    prepend {arc} = @{file}@\n)\n{{\n}}\n'


def package(folder, **files):
    """A small package; a key such as SceneROOT_A stands for SceneROOT_A.usda."""
    (folder / '_contracts').mkdir(parents=True)
    (folder / '_contracts/profile.json').write_text(json.dumps(PROFILE), encoding='utf-8')
    for name, text in files.items():
        (folder / f'{name}.usda').write_text(text, encoding='utf-8')
    return folder


def found(folder, severity=('reject', 'fix')):
    report = cc.run(folder)
    assert report['report_schema'] == 'cc-check-report/0.1'
    assert report['summary']['result'] == ('fail' if any(f['severity'] != 'advice' for f in report['findings']) else 'pass')
    return [(f['rule'], f['prim'], f['layer'].rsplit('/')[-1], f['message']) for f in report['findings'] if f['severity'] in severity]


def test_complete_package_passes(tmp_path):
    assert found(package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usda')), Box=asset('Box'))) == []
    assert found(package(tmp_path / 'empty', SceneROOT_A=scene('', ''))) == []   # OpenUSD ignores an empty sublayer


@pytest.mark.parametrize('arc', ['references', 'payload'])
@pytest.mark.parametrize('kind', ['', 'kind = "component"'])
def test_missing_file_is_a_finding_and_the_rest_is_checked(tmp_path, arc, kind):
    folder = package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usda') + use('Lid', './parts/gone.usda', arc, kind)),
                     Box=asset('Box', labels='["Box"]'))
    assert found(folder) == [
        ('CCK-01', '/Hall/Lid', 'SceneROOT_A.usda', f'{arc.removesuffix("s")} "./parts/gone.usda" {MISSING}'),
        ('CCK-30', '/Box', 'Box.usda', "class terms must be lowercase: ['Box']")]
    assert cc.main([str(folder), '--quiet']) == 1


def test_missing_file_is_reported_once_at_the_file_that_refers_to_it(tmp_path):
    folder = package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usda')), SceneROOT_B=scene(use('Box', './Box.usda')),
                     Box=asset('Box', use('Lid', './gone.usda')))
    assert found(folder) == [('CCK-01', '/Box/Lid', 'Box.usda', f'reference "./gone.usda" {MISSING}')]
    (finding,) = cc.run(folder)['findings']
    assert [name.rsplit('/')[-1] for name in finding['entrypoints']] == ['Box.usda', 'SceneROOT_A.usda', 'SceneROOT_B.usda']
    assert finding['evidence']['file'].endswith('/p/gone.usda')


def test_missing_file_in_another_variant_is_a_finding(tmp_path):
    """The saved selection does not compose it, so OpenUSD itself says nothing."""
    text = layer('Hall', VARIANT % ('prepend references = @./one.usda@', 'prepend payload = @./two.usda@'))
    assert found(package(tmp_path / 'p', SceneROOT_A=text)) == [
        ('CCK-01', '/Hall{look=b}', 'SceneROOT_A.usda', f'reference "./one.usda" {MISSING}'),
        ('CCK-01', '/Hall{look=b}Extra', 'SceneROOT_A.usda', f'payload "./two.usda" {MISSING}')]


@pytest.mark.parametrize('name,content', [('part.usda', 'no USD'), ('part.usdc', 'PXR-USDC' + 'x' * 200), ('part.usdz', 'no zip'),
                                          ('part.obj', 'v 0 0 0')])
def test_file_that_is_not_usd_is_a_finding(tmp_path, name, content):
    folder = package(tmp_path / 'p', SceneROOT_A=scene(use('Part', f'./{name}', kind='kind = "component"')))
    (folder / name).write_text(content, encoding='utf-8')
    assert found(folder) == [('CCK-01', '/Hall/Part', 'SceneROOT_A.usda', f'reference "./{name}" cannot be opened as USD')]


def test_unreadable_sublayers_are_findings(tmp_path):
    folder = package(tmp_path / 'p', SceneROOT_A=scene('', './GeoLyr.usda', './MatLyr.usda'), GeoLyr='no USD')
    assert found(folder, ('reject', 'fix', 'advice')) == [
        ('CCK-01', '', 'SceneROOT_A.usda', 'sublayer "./GeoLyr.usda" cannot be opened as USD'),
        ('CCK-01', '', 'SceneROOT_A.usda', f'sublayer "./MatLyr.usda" {MISSING}')]


@pytest.mark.parametrize('address', ['omniverse://localhost/lib/Box.usda', 'https://example.com/lib/Box.usda'])
def test_server_address_is_never_a_pass(tmp_path, address):
    expected = f'"{address}" {SERVER}'
    cases = {'reference': (scene(use('Box', address, kind='kind = "component"')), '/Hall/Box'),
             'sublayer': (scene('', address), ''),
             'payload': (layer('Hall', VARIANT % ('', use('In', address, 'payload').split('(')[1].split(')')[0])), '/Hall{look=b}Extra')}
    for arc, (text, prim) in cases.items():
        assert found(package(tmp_path / arc, SceneROOT_A=text)) == [('CCK-01', prim, 'SceneROOT_A.usda', f'{arc} {expected}')]


def test_no_fix_or_kind_is_derived_from_an_incomplete_asset(tmp_path):
    """The models below an assembly, the kind of a group and the other root prims can stand in the missing file."""
    inner = 'def Xform "Group" (\n    prepend references = @./gone.usda@\n)\n{\n' + use('Box', './Box.usda') + '}\n'
    cases = {'assembly': dict(SceneROOT_A=scene(use('Set', './AssetROOT_Set.usda')),
                              AssetROOT_Set=asset('Set', use('Box', './gone.usda'), 'assembly')),
             'group': dict(SceneROOT_A=scene(inner), Box=asset('Box'))}
    for name, files in cases.items():
        assert [f[0] for f in found(package(tmp_path / name, **files))] == ['CCK-01'], name
    no_default = scene('', './GeoLyr.usda').replace('    defaultPrim = "Hall"\n', '')
    report = cc.run(package(tmp_path / 'root', SceneROOT_A=no_default))
    assert [(f['rule'], f['severity']) for f in report['findings']] == [('CCK-01', 'reject'), ('CCK-10', 'reject')]


def test_other_composition_errors_stay_findings(tmp_path):
    body = use('Box', './Box.usda').replace('Box.usda@', 'Box.usda@</Nowhere>')
    folder = package(tmp_path / 'p', SceneROOT_A=scene(body), Box=asset('Box'))
    (rule, _, _, message), = found(folder)
    assert rule == 'CCK-01' and message.startswith('composition error: Unresolved reference prim path')


def test_usdz_with_a_reference_inside_is_read(tmp_path):
    from pxr import UsdUtils
    folder = package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usdz')))
    source = package(tmp_path / 'source', Box=asset('Box', use('Lid', './Lid.usda')), Lid=asset('Lid'))
    before = os.getcwd()
    os.chdir(source)
    try:
        assert UsdUtils.CreateNewUsdzPackage('Box.usda', str(folder / 'Box.usdz'))
    finally:
        os.chdir(before)
    report = cc.run(folder)
    assert [a['file'].rsplit('/')[-1] for a in report['inputs']['asset_entrypoints']] == ['Box.usdz', 'Box.usdz[Lid.usda]']
    assert len({a['sha256'] for a in report['inputs']['asset_entrypoints']}) == 1


def test_reference_with_file_format_arguments_is_read(tmp_path):
    folder = package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usda:SDF_FORMAT_ARGS:a=b')), Box=asset('Box'))
    assert found(folder) == []


def test_unreadable_scene_stops_the_run_with_a_plain_message(tmp_path, capsys):
    assert cc.main([str(package(tmp_path / 'p', SceneROOT_A='no USD'))]) == 2
    error = capsys.readouterr().err
    assert 'SceneROOT_A.usda: the file is not readable as USD' in error and 'Traceback' not in error


# ---------------------------------------------------------------- materials, physics and sensors (0.2.0)

LOOK = '''def Scope "Looks" {
    def Material "Steel" (%s) {
        color3f inputs:base_color = (0.5, 0.5, 0.5)
        %s
        token outputs:mtlx:surface.connect = </Box/Looks/Steel/OpenPBR.outputs:out>
        token outputs:surface.connect = </Box/Looks/Steel/Surface.outputs:surface>
        def Shader "OpenPBR" {
            uniform token info:id = "ND_open_pbr_surface_surfaceshader"
            color3f inputs:base_color.connect = </Box/Looks/Steel.inputs:base_color>
            token outputs:out
        }
        def Shader "Surface" {
            uniform token info:id = "UsdPreviewSurface"
            color3f inputs:diffuseColor.connect = </Box/Looks/Steel.inputs:base_color>
            token outputs:surface
        }
    }
}
'''
STEEL = '/Box/Looks/Steel'
CLASS = '''uniform token omni:simready:nonvisual:base = "steel"
        uniform token omni:simready:nonvisual:coating = "paint"
        uniform token[] omni:simready:nonvisual:attributes = ["none"]'''
CONTACT = '''def Material "Contact" (apiSchemas = ["PhysicsMaterialAPI"]) {
    float physics:staticFriction = 0.6
    %s
}
'''
COLLIDER = '''def Cube "Body" (apiSchemas = ["PhysicsCollisionAPI", "MaterialBindingAPI"]) {
    rel material:binding = </Box/Looks/Steel>
    %s
}
'''


def look(values='', api=''):
    return LOOK % (api, values)


def messages(folder, body, options=None, severity=('reject', 'fix'), **files):
    """Findings of the rules CCK-60 to CCK-63 on one asset with this content."""
    folder = package(folder, SceneROOT_A=scene(use('Box', './Box.usda')), Box=asset('Box', body), **files)
    (folder / '_contracts/profile.json').write_text(json.dumps(dict(PROFILE, contract_check=options or {})), encoding='utf-8')
    return [(f[0], f[1], f[3]) for f in found(folder, severity) if f[0].startswith('CCK-6')]


def test_material_with_both_routes_and_shared_values_passes(tmp_path):
    assert messages(tmp_path / 'p', look()) == []


@pytest.mark.parametrize('old,new,part', [
    ('token outputs:mtlx:surface.connect = </Box/Looks/Steel/OpenPBR.outputs:out>', '', 'outputs:mtlx:surface leads to no shader'),
    ('token outputs:surface.connect = </Box/Looks/Steel/Surface.outputs:surface>', '', 'outputs:surface leads to no shader'),
    ('ND_open_pbr_surface_surfaceshader', 'ND_standard_surface_surfaceshader', 'leads to ND_standard_surface_surfaceshader'),
    ('inputs:diffuseColor.connect = </Box/Looks/Steel.inputs:base_color>', 'inputs:diffuseColor = (0.5, 0.5, 0.5)', 'do not share one source'),
    ('color3f inputs:diffuseColor.connect = </Box/Looks/Steel.inputs:base_color>', '', 'do not share one source')])
def test_material_with_one_route_or_unshared_values_is_rejected(tmp_path, old, new, part):
    assert old in look()
    (finding,) = messages(tmp_path / 'p', look().replace(old, new))
    assert finding[:2] == ('CCK-60', STEEL) and part in finding[2]


def test_declared_exception_is_advice_and_preview_materials_are_left_alone(tmp_path):
    body = look().replace('ND_open_pbr_surface_surfaceshader', 'OmniGlass')
    options = {'material_exceptions': {STEEL: 'glass'}}
    assert messages(tmp_path / 'a', body, options) == []
    assert 'declared exception (glass)' in messages(tmp_path / 'b', body, options, ('advice',))[0][2]
    folder = package(tmp_path / 'c', SceneROOT_A=scene(use('Box', './Box.usda')),
                     Box=asset('Box', look()) + 'def Scope "Environment" {\n    def Material "Grid" {\n    }\n}\n')
    assert found(folder) == []


def texture(name, node, file):
    return f'''def Shader "{name}" {{
        uniform token info:id = "{node}"
        asset inputs:file = @{file}@
        color3f outputs:out
    }}
    '''


@pytest.mark.parametrize('second,count', [('./steel.png', 0), ('./other.png', 1)])
def test_both_routes_read_the_same_texture(tmp_path, second, count):
    body = look(texture('A', 'ND_image_color3', './steel.png') + texture('B', 'UsdUVTexture', second))
    body = body.replace('inputs:base_color.connect = </Box/Looks/Steel.inputs:base_color>', 'inputs:base_color.connect = </Box/Looks/Steel/A.outputs:out>')
    body = body.replace('inputs:diffuseColor.connect = </Box/Looks/Steel.inputs:base_color>', 'inputs:diffuseColor.connect = </Box/Looks/Steel/B.outputs:out>')
    assert len(messages(tmp_path / 'p', body)) == count


def test_sensor_class(tmp_path):
    table = {'base': ['steel'], 'coating': ['paint'], 'attributes': []}
    options = {'nonvisual_sensors': True, 'nonvisual_tokens': table}
    assert messages(tmp_path / 'good', look(CLASS), options) == []
    cases = {'type': (CLASS.replace('token[]', 'token').replace('["none"]', '"none"'), 'has type token; it must be token[]'),
             'word': (CLASS.replace('"steel"', '"Steel"'), "['Steel'] is not in the table"),
             'none': (CLASS.replace('"steel"', '"none"'), 'unlabeled'), 'missing': ('', 'unlabeled')}
    for name, (values, part) in cases.items():
        (finding,) = messages(tmp_path / name, look(values), options)
        assert finding[:2] == ('CCK-61', STEEL) and part in finding[2], name
    assert messages(tmp_path / 'not_in_profile', look()) == []
    assert 'not compared' in messages(tmp_path / 'no_table', look(CLASS), {'nonvisual_sensors': True}, ('advice',))[0][2]


def test_sensor_class_beside_the_material_is_rejected(tmp_path):
    body = look() + 'def Cube "Body" {\n    uniform token omni:simready:nonvisual:base = "steel"\n}\n'
    assert messages(tmp_path / 'p', body) == [('CCK-61', '/Box/Body', 'sensor class is not on the look Material (CC-10b.1)')]


def test_physics_material(tmp_path):
    on = {'physics': True}
    bound = COLLIDER % 'rel material:binding:physics = </Box/Contact>'
    assert messages(tmp_path / 'good', look() + CONTACT % '' + bound, on) == []
    # The look binding alone is what OpenUSD returns for the physics purpose; it must not count.
    (finding,) = messages(tmp_path / 'look_only', look() + COLLIDER % '', on)
    assert finding == ('CCK-62', '/Box/Body', 'collider has no physics material (material:binding:physics)')
    assert messages(tmp_path / 'no_physics', look() + COLLIDER % '') == []
    (finding,) = messages(tmp_path / 'solver', look() + CONTACT % 'uniform token physxMaterial:frictionCombineMode = "min"' + bound, on)
    assert finding[:2] == ('CCK-62', '/Box/Contact') and 'solver-neutral base' in finding[2]
    (finding,) = messages(tmp_path / 'mixed', look('float physics:density = 1', 'apiSchemas = ["PhysicsMaterialAPI"]'))
    assert finding[:2] == ('CCK-62', STEEL) and 'separate physics material' in finding[2]


PAYLOAD = '#usda 1.0\n(\n    defaultPrim = "Box"\n)\nover "Box" {\n    over "Contact" (prepend apiSchemas = ["%s"]) {\n        %s\n    }\n}\n'
PHYSX = PAYLOAD % ('PhysxMaterialAPI', 'uniform token physxMaterial:frictionCombineMode = "min"')
NEWTON = PAYLOAD % ('NewtonMaterialAPI', 'float newton:rollingFriction = 0.1')
MUJOCO = PAYLOAD % ('MjcMaterialAPI', 'float newton:rollingFriction = 0.1')
INLINE = 'over "Contact" {\n uniform token physxMaterial:frictionCombineMode = "min"\n }\n'


def solver_set(name, enabled='', body='', disabled=''):
    enabled = enabled or f'prepend payload = @./{name.lower()}.usda@'
    return f'    variantSet "{name}" = {{\n        "Disabled" {{\n {disabled} }}\n        "Enabled" ({enabled}) {{\n {body} }}\n    }}\n'


def solvers(folder, *sets, default=None, on_scene=None, options=None, severity=('reject', 'fix'), sublayer='', contact='', **files):
    """CCK-62 findings on a box with these solver variant sets; files are the payloads."""
    names = [s.split('"')[1] for s in sets]
    def select(chosen):
        return 'variants = {\n%s\n}' % '\n'.join(f'string {n} = "{"Enabled" if n in chosen else "Disabled"}"' for n in names)
    box = asset('Box', look() + CONTACT % contact + ''.join(sets))
    box = box.replace('    kind =', f'    prepend variantSets = {json.dumps(names)}\n    {select(default or [])}\n    kind =', 1) if names else box
    box = box.replace('subLayers = []', f'subLayers = [{sublayer}]')
    placed = use('Box', './Box.usda', kind=select(on_scene) if on_scene else '')
    package(folder, SceneROOT_A=scene(placed), Box=box, **files)
    (folder / '_contracts/profile.json').write_text(json.dumps(dict(PROFILE, contract_check=options or {})), encoding='utf-8')
    return found(folder, severity)


def test_solver_sets_with_one_payload_each_pass(tmp_path):
    sets = solver_set('PhysX'), solver_set('Newton')
    files = {'physx': PHYSX, 'newton': NEWTON}
    before = PHYSX, NEWTON
    # All rules: the payload files are not assets, so they need no kind, label or source ID.
    assert solvers(tmp_path / 'off', *sets, **files) == []
    assert solvers(tmp_path / 'one', *sets, on_scene=['PhysX'], **files) == []
    assert ((tmp_path / 'one/physx.usda').read_text(encoding='utf-8'), (tmp_path / 'one/newton.usda').read_text(encoding='utf-8')) == before


def test_two_active_solvers_are_rejected(tmp_path):
    (finding,) = solvers(tmp_path / 'p', solver_set('PhysX'), solver_set('Newton'), on_scene=['PhysX', 'Newton'], physx=PHYSX, newton=NEWTON)
    assert finding[0] == 'CCK-62' and finding[2] == 'SceneROOT_A.usda' and '2 solvers are active together: Newton, PhysX' in finding[3]


def test_two_active_solvers_on_different_assets_are_rejected(tmp_path):
    solvers(tmp_path / 'p', solver_set('PhysX'), solver_set('Newton'), physx=PHYSX, newton=NEWTON)
    body = ''.join(use(n, './Box.usda', kind=f'variants = {{\n string {s} = "Enabled"\n }}') for n, s in (('One', 'PhysX'), ('Two', 'Newton')))
    (tmp_path / 'p/SceneROOT_A.usda').write_text(scene(body), encoding='utf-8')
    (finding,) = found(tmp_path / 'p')
    assert '2 solvers are active together' in finding[3]


def test_solver_sublayer_is_rejected(tmp_path):
    (finding,) = solvers(tmp_path / 'p', sublayer='@./PhysicsLyr_PhysX.usda@', PhysicsLyr_PhysX=PHYSX)
    assert finding[:3] == ('CCK-62', '/Box/Contact', 'PhysicsLyr_PhysX.usda') and 'active with no solver selected' in finding[3]
    # A value that the scene itself writes is reported in the scene.
    solvers(tmp_path / 'scene', solver_set('PhysX'), physx=PHYSX)
    own = scene(use('Box', './Box.usda').replace('{\n}', '{\n' + INLINE + '}'))
    (tmp_path / 'scene/SceneROOT_A.usda').write_text(own, encoding='utf-8')
    (finding,) = found(tmp_path / 'scene')
    assert finding[1:3] == ('/Hall/Box/Contact', 'SceneROOT_A.usda')


def test_solver_schema_without_values_in_the_base_is_rejected(tmp_path):
    package(tmp_path / 'p', SceneROOT_A=scene(use('Box', './Box.usda')),
            Box=asset('Box', look() + (CONTACT % '').replace('"PhysicsMaterialAPI"', '"PhysicsMaterialAPI", "NewtonMaterialAPI"')))
    assert all(f[0] == 'CCK-62' and 'NewtonMaterialAPI' in f[3] for f in found(tmp_path / 'p')) and found(tmp_path / 'p')


def test_enabled_by_default_and_inline_values_need_the_exception(tmp_path):
    inline = solver_set('PhysX', enabled='doc = "PhysX"', body=INLINE)
    texts = [f[3] for f in solvers(tmp_path / 'plain', inline, default=['PhysX'])]
    assert len(texts) == 2 and any('Enabled by default' in t for t in texts) and any('only one payload file' in t for t in texts)
    excepted = {'single_solver': {'/Box': {'solver': 'PhysX', 'reason': 'runs in Kit only'}}}
    assert solvers(tmp_path / 'excepted', inline, default=['PhysX'], options=excepted) == []
    # The exception is for exactly one solver and needs a reason.
    assert solvers(tmp_path / 'no_reason', inline, default=['PhysX'], options={'single_solver': {'/Box': {'solver': 'PhysX'}}})
    assert solvers(tmp_path / 'second', inline, solver_set('Newton'), default=['PhysX'], options=excepted, newton=NEWTON)


@pytest.mark.parametrize('sets, part', [
    ((solver_set('PhysX', disabled=INLINE),), 'has content in Disabled'),
    ((solver_set('PhysX').replace('"Disabled"', '"Off"'),), "has the options ['Enabled', 'Off']")])
def test_shape_of_a_solver_set(tmp_path, sets, part):
    assert any(part in f[3] for f in solvers(tmp_path / 'p', *sets, physx=PHYSX))


def test_values_of_another_solver_in_a_payload(tmp_path):
    result = solvers(tmp_path / 'wrong', solver_set('PhysX'), physx=NEWTON)
    assert result and all('Newton values' in f[3] and 'active when PhysX is selected' in f[3] for f in result)
    assert solvers(tmp_path / 'mujoco', solver_set('MuJoCo'), mujoco=MUJOCO) == []
    assert any('pinned MuJoCo schema' in f[3] for f in solvers(tmp_path / 'open', solver_set('MuJoCo'), severity=('advice',), mujoco=MUJOCO))


SENSOR = '#usda 1.0\nover "Box" {\n    def TestLidar "Scanner" {\n    }\n%s}\n'
PRODUCT = '    def RenderProduct "Scan" {\n        rel camera = </Box/Scanner>\n    }\n'


def test_sensor_prims_and_outputs(tmp_path):
    options = {'sensor_types': ['TestLidar'], 'sensor_schema': 'test.sensor 1.0'}

    def sensors(name, options=options, **layers):
        folder = tmp_path / name
        files = ''.join(f'@./{n}.usda@, ' for n in layers)
        messages(folder, look(), options, **layers)   # writes the package
        text = (folder / 'Box.usda').read_text(encoding='utf-8').replace('subLayers = []', f'subLayers = [{files}]')
        (folder / 'Box.usda').write_text(text, encoding='utf-8')
        return [(f[0], f[1], f[2]) for f in found(folder)]

    product = '#usda 1.0\nover "Box" {\n' + PRODUCT + '}\n'
    assert sensors('good', SensorLyr=SENSOR % '', RenderLyr=product) == []
    assert sensors('wrong', PhysicsLyr=SENSOR % '') == [('CCK-63', '/Box/Scanner', 'PhysicsLyr.usda')]
    assert sensors('output', SensorLyr=SENSOR % PRODUCT) == [('CCK-63', '/Box/Scan', 'SensorLyr.usda')]
    assert sensors('unpinned', {'sensor_types': ['TestLidar']}, SensorLyr=SENSOR % '') == [('CCK-63', '', 'profile.json')]
    material = SENSOR % '    over "Looks" {\n        over "Steel" {\n            color3f inputs:base_color = (1, 0, 0)\n        }\n    }\n'
    assert sensors('material', SensorLyr=material) == [('CCK-63', STEEL, 'SensorLyr.usda')]
