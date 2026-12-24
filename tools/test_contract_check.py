"""Tests for contract_check.py. Run: python -B -m pytest -p no:cacheprovider tools/test_contract_check.py

They cover files that cannot be read. The rules themselves are checked on both example packages.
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
