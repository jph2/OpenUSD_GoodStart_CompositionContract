"""Tests for asset_definition.py. Run: python -B -m pytest -p no:cacheprovider tools/test_asset_definition.py"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest

import asset_definition as ad

EXAMPLES = [ad.REPO / f'profiles/asset-definitions/{name}.json' for name in ('DeskLamp', 'ShelfBracket', 'StorageBox')]
BOX = json.loads(EXAMPLES[2].read_text(encoding='utf-8'))
SCHEMA = json.loads(ad.SCHEMA.read_text(encoding='utf-8'))
LAYERED = 'goodstart.layered-assembly'


def changed(path, value=None, base=BOX):
    """The storage box definition with one field set, or removed when no value is given."""
    d = copy.deepcopy(base)
    node = d
    for key in path[:-1]:
        node = node[key]
    if value is None:
        node.pop(path[-1])
    else:
        node[path[-1]] = value
    return d


APPROVED = changed(('status',), 'approved')


def rejects(found):
    return [(f['field'], f['message'], f['next']) for f in found if f['severity'] == 'reject']


def written(folder, content, name='definition.json', **kw):
    path = folder / name
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8', **kw)
    return path


# ---------------------------------------------------------------- the definition alone

@pytest.mark.parametrize('path', EXAMPLES, ids=lambda p: p.stem)
def test_examples_pass_and_are_marked_as_trial(path):
    d = ad.read(path)
    found = ad.check(d)
    assert rejects(found) == []
    assert [f['field'] for f in found] == ['status']
    assert d['asset'] == path.stem


@pytest.mark.parametrize('path', EXAMPLES, ids=lambda p: p.stem)
def test_examples_agree_with_the_scope_of_their_goal(path):
    """The layered assembly profile is for a scene and leaves simulation out; so do the examples."""
    profile = (ad.REPO / 'profiles/goodstart-layered-assembly.yaml').read_text(encoding='utf-8')
    assert re.search(r'^  unit: scene$', profile, re.M) and 'simulation_readiness' in re.search(r'excluded: \[(.*)\]', profile)[1]
    d = ad.read(path)
    assert [g['profile'] for g in d['goal']['fit_for']] == [LAYERED]
    assert 'simulation' in d['goal']['not_fit_for']
    assert not {'PhysicsLyr', 'SimLyr', 'BehaviorLyr'} & set(d['capabilities'])


REQUIRED = [('format',), ('status',), ('asset',), ('source',), ('kind',), ('class',), ('interface',), ('goal',),
            ('capabilities',), ('source', 'id'), ('source', 'authority'), ('source', 'id_kind'), ('source', 'scope'),
            ('interface', 'meters_per_unit'), ('interface', 'up_axis'), ('goal', 'fit_for'), ('goal', 'not_fit_for'),
            ('goal', 'fit_for', 0, 'profile'), ('goal', 'fit_for', 0, 'version')]


@pytest.mark.parametrize('path', REQUIRED, ids=lambda p: '.'.join(map(str, p)))
def test_missing_field_is_named(path):
    (field, message, following), = rejects(ad.check(changed(path)))
    assert (field, message) == ('.'.join(map(str, path)), 'missing')
    assert following


NUMBERS = [float('nan'), float('inf'), 1e300, 1e-300, 10 ** 400, 0, -1, '1']
WRONG = [(('format',), 'asset-definition/9'), (('status',), 'done'), (('asset',), 'my box'), (('source', 'id'), ' '),
         (('source', 'authority'), ' '), (('source', 'id_kind'), ' '), (('source', 'scope'), ' '),
         (('source', 'revision'), ' '), (('kind',), 'group'), (('class',), []), (('class',), ['box', 'box']),
         (('class', 0), 'Box'), (('class', 0), 'Ähre'), (('interface', 'up_axis'), 'X'), (('interface', 'parts'), {}),
         (('interface', 'parts'), {'a b': 'x'}), (('interface', 'parts', 'Body'), ' '), (('goal', 'fit_for'), []),
         (('goal', 'not_fit_for'), []), (('goal', 'not_fit_for'), ['x', 'x']), (('goal', 'not_fit_for', 0), ' '),
         (('goal', 'fit_for', 0, 'profile'), ' '), (('goal', 'fit_for', 0, 'version'), ' '), (('capabilities',), {}),
         (('capabilities', 'MatLyr'), ' '), (('capabilities', 'MatLyr'), ['simulation', 'materials']),
         # size and origin
         (('interface', 'size'), [1, 2]), (('interface', 'size'), [0, 0, 0]), (('interface', 'size', 1), -1),
         (('interface', 'size', 1), 1e6), (('interface', 'size', 1), float('nan')), (('interface', 'origin'), 'middle'),
         (('interface', 'origin'), [0, 0]), (('interface', 'origin'), [0, 0, 1e6]),
         # placeholders, paths and invisible characters
         (('source', 'id'), 'TODO'), (('source', 'id'), 'TODO: ask the owner'), (('source', 'id'), 'C:/work/box.step'),
         (('source', 'id'), '\\\\server\\box.step'), (('source', 'id'), 'file:box'), (('source', 'id'), '?'),
         (('source', 'id'), 'a\nb'), (('source', 'id'), ' box'), (('source', 'scope'), 'tbd'),
         (('capabilities', 'GeoLyr'), '?'), (('capabilities', 'GeoLyr'), '-'), (('goal', 'not_fit_for', 0), 'n/a'),
         (('asset',), 'StorageBox\n'), (('class', 0), 'box\u200b'),
         (('class', 0), 'box\x00'), (('interface', 'parts', 'Body'), 'Box\u200bbody'), (('source', 'id'), '\ud800'),
         # names that the file name or the role layers already use
         (('asset',), 'AssetROOT_StorageBox'), (('asset',), 'SceneROOT_StorageBox'), (('asset',), 'GeoLyr'),
         (('asset',), 'StorageBox_GeoLyr'), (('asset',), 'MatLyr_StorageBox')]
WRONG += [(('interface', 'meters_per_unit'), n) for n in NUMBERS]


@pytest.mark.parametrize('path,value', WRONG, ids=lambda v: ascii(v)[:40])
def test_wrong_value_is_refused_at_its_field(path, value):
    found = rejects(ad.check(changed(path, value)))
    assert [f[0] for f in found] == ['.'.join(map(str, path))]
    assert found[0][2] and len(found[0][1]) < 260


ALLOWED = [(('interface', 'parts'), {'Gehäuse': 'x'}), (('interface', 'parts'), {'Body/Lid': 'x'}),
           (('interface', 'parts'), {'Body': 'Part 1 '}), (('interface', 'parts'), {'Body': '/Root/Body'}),
           (('interface', 'meters_per_unit'), 0.0254), (('interface', 'size'), [1, 1, 0]), (('interface', 'origin'), 'centre'),
           (('interface', 'origin'), [-1, 0, 2.5]), (('$schema',), '../asset-definition.schema.json'),
           (('asset',), 'Flyer'), (('source', 'id'), '0047/11-B'), (('source', 'id'), 'unknown-7'), (('source', 'id'), '/plant/4711'),
           (('source', 'id'), '//erp/4711'), (('source', 'revision'), '-'), (('source', 'revision'), 'NA')]


@pytest.mark.parametrize('path,value', ALLOWED, ids=lambda v: ascii(v)[:40])
def test_right_value_passes(path, value):
    assert rejects(ad.check(changed(path, value))) == []


@pytest.mark.parametrize('text', ['NaN', 'Infinity', '-Infinity', '1e400', '1e300', '1' + '0' * 400, '1e-300'])
def test_number_outside_the_range_is_refused_in_the_file(tmp_path, text):
    path = written(tmp_path, json.dumps(BOX).replace('"meters_per_unit": 1', f'"meters_per_unit": {text}'))
    assert [f[0] for f in rejects(ad.check(ad.read(path)))] == ['interface.meters_per_unit']


ALL = REQUIRED + [('source', 'revision'), ('class', 0), ('interface', 'parts'), ('interface', 'parts', 'Body'),
                  ('interface', 'size'), ('interface', 'size', 0), ('interface', 'origin'), ('$schema',),
                  ('goal', 'fit_for', 0), ('goal', 'not_fit_for', 0), ('capabilities', 'MatLyr')]


@pytest.mark.parametrize('path', ALL, ids=lambda p: '.'.join(map(str, p)))
def test_wrong_type_is_refused_at_its_field(path):
    assert {f[0] for f in rejects(ad.check(changed(path, True)))} == {'.'.join(map(str, path))}


@pytest.mark.parametrize('path', [('colour',), ('source', 'colour'), ('interface', 'colour'), ('goal', 'colour'),
                                  ('goal', 'fit_for', 0, 'colour')], ids=lambda p: '.'.join(map(str, p)))
def test_unknown_field_is_refused(path):
    (field, message, _), = rejects(ad.check(changed(path, 'x')))
    assert (field, message) == ('.'.join(map(str, path)), 'unknown field')


def test_not_an_object_is_refused():
    assert rejects(ad.check([]))


def test_unknown_capability_is_refused():
    (field, message, following), = rejects(ad.check(changed(('capabilities', 'PaintLyr'), 'materials')))
    assert (field, message) == ('capabilities.PaintLyr', 'unknown capability')
    assert 'MatLyr' in following


def test_duplicate_owner_is_refused(tmp_path):
    path = written(tmp_path, json.dumps(BOX).replace('"MatLyr":', '"MatLyr": "simulation", "MatLyr":'))
    with pytest.raises(ad.RunError, match='the key "MatLyr" is written twice; keep one entry, for example one owner'):
        ad.read(path)
    assert ad.main([str(path)]) == 2


@pytest.mark.parametrize('name', ['Body', '_1', 'Gehäuse', '\u8ca8', 'class', '1Lid', 'Lid-2', '', 'Lid{a}', 'e\u0301', 'a.b', 'a b', '\u00b2'])
def test_part_name_rule_is_the_one_of_openusd(name):
    from pxr import Sdf
    assert name.isidentifier() == Sdf.Path.IsValidIdentifier(name)


@pytest.mark.parametrize('name', ['1Lid', 'Lid-2', 'Body/1Lid', 'Lid{a}'])
def test_part_name_that_openusd_refuses(name):
    assert [f[0] for f in rejects(ad.check(changed(('interface', 'parts'), {name: 'x'})))] == [f'interface.parts.{name}']


@pytest.mark.parametrize('name', ['Geometry\n', 'Lid\u200b'])
def test_part_name_with_an_invisible_character(name):
    (field, message, _), = rejects(ad.check(changed(('interface', 'parts'), {name: 'x'})))
    assert field == f'interface.parts.{name}' and 'invisible character U+' in message


def test_field_name_with_a_line_break_stays_on_one_line(tmp_path, capsys):
    ad.main([str(written(tmp_path, changed(('interface', 'parts'), {'Lid\n': 'x'})))])
    assert 'REJECT interface.parts.Lid\\n: holds' in capsys.readouterr().out


def test_two_parts_with_one_supplier_name_are_refused():
    (field, message, _), = rejects(ad.check(changed(('interface', 'parts'), {'Body': 'same', 'Lid': 'same'})))
    assert field == 'interface.parts.Lid' and 'Body' in message


def test_goal_with_an_old_profile_revision_is_refused():
    (field, message, following), = rejects(ad.check(changed(('goal', 'fit_for', 0, 'version'), '0.1.0')))
    assert field == 'goal.fit_for.0.version' and '0.1.0' in message and '0.2.0' in following


@pytest.mark.parametrize('name', ['GoodStart.layered-assembly', 'goodstart.layered_assembly', 'goodstart.layered assembly',
                                  'goodstart.layeredassembly'])
def test_profile_id_in_another_spelling_is_refused(name):
    (field, _, following), = rejects(ad.check(changed(('goal', 'fit_for', 0, 'profile'), name)))
    assert field == 'goal.fit_for.0.profile' and LAYERED in following


@pytest.mark.parametrize('name', ['goodstart.layered-asembly', 'goodstart.layered-asset', 'goodstart.layered-assembly-robot'])
def test_profile_id_with_a_similar_name_gives_only_a_question(name):
    found = ad.check(changed(('goal', 'fit_for', 0, 'profile'), name))
    assert rejects(found) == []
    (following,) = [f['next'] for f in found if f['field'] == 'goal.fit_for.0']
    assert following.startswith(f'did you mean "{LAYERED}"? If not')


def test_goal_named_twice_or_on_both_sides_is_refused():
    goal = BOX['goal']['fit_for'][0]
    for other in (goal, {**goal, 'version': '0.1.0'}):
        assert [f[0] for f in rejects(ad.check(changed(('goal', 'fit_for'), [goal, other])))] == ['goal.fit_for.1.profile']
    for text in (LAYERED, LAYERED.upper(), f'{LAYERED} 0.2.0'):
        (field, message, _), = rejects(ad.check(changed(('goal', 'not_fit_for'), [text])))
        assert field == 'goal.fit_for.0.profile' and 'not_fit_for' in message


def test_goal_from_another_registry_is_reported_as_not_checked():
    found = ad.check(changed(('goal', 'fit_for', 0, 'profile'), 'Some-Other-Profile'))
    assert rejects(found) == []
    assert any(f['field'] == 'goal.fit_for.0' and 'not checked' in f['message'] for f in found)


def test_missing_size_and_origin_are_reported_as_not_checked():
    def advice(d):
        return [f['message'] for f in ad.check(d) if f['field'] == 'interface' and f['severity'] == 'advice']
    only_size = changed(('interface', 'origin'))
    assert advice(BOX) == []
    assert advice(only_size)[0].startswith('not checked') and advice(only_size)[0].endswith(': origin')
    assert advice(changed(('interface', 'size'), base=only_size))[0].endswith(': size and origin')


def test_schema_behind_the_contract_is_reported(monkeypatch):
    monkeypatch.setattr(ad, 'contract_version', lambda: '9.9.9')
    assert any('9.9.9' in f['message'] for f in ad.check(BOX))


def test_every_field_has_a_next_step_and_stands_in_the_guide():
    def nodes(node):
        for name, sub in node.get('properties', {}).items():
            yield name, sub
            yield from nodes(sub)
            yield from nodes(sub.get('items', {}))
    guide = (ad.REPO / 'profiles/README.md').read_text(encoding='utf-8')
    for name, sub in nodes(SCHEMA):
        assert sub['x-next'], name
        assert f'`{name}`' in guide, name


def test_every_extra_key_of_the_schema_is_read_by_the_tool():
    source = ad.Path(ad.__file__).read_text(encoding='utf-8')
    assert {k for path, _ in ad.walk(SCHEMA) for k in path[-1:] if str(k).startswith('x-')} == {'x-next', 'x-contract'}
    assert "'x-next'" in source and "'x-contract'" in source


# ---------------------------------------------------------------- comparison with USD

def block(stage, path, low, high):
    """A mesh with the eight corners of a box."""
    from pxr import UsdGeom
    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr([(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])])
    mesh.CreateFaceVertexCountsAttr([4] * 6)
    mesh.CreateFaceVertexIndicesAttr([0, 1, 3, 2, 4, 6, 7, 5, 0, 4, 5, 1, 2, 3, 7, 6, 0, 2, 6, 4, 1, 5, 7, 3])
    return mesh


def publish(folder, edit=lambda stage, root: None, name='StorageBox.usda', up='Z', units=1.0, scale=1.0):
    """An invented box, 0.6 x 0.4 x 0.32 m, that matches the definition. Then one change by hand."""
    from pxr import Usd, UsdGeom, UsdSemantics
    folder.mkdir(exist_ok=True)
    path = folder / name
    stage = Usd.Stage.CreateNew(str(path))
    root = UsdGeom.Xform.Define(stage, '/StorageBox').GetPrim()
    stage.SetDefaultPrim(root)
    if up:
        UsdGeom.SetStageUpAxis(stage, up)
    if units:
        UsdGeom.SetStageMetersPerUnit(stage, units)
    block(stage, '/StorageBox/Body', [-.3 * scale, -.2 * scale, 0], [.3 * scale, .2 * scale, .3 * scale])
    block(stage, '/StorageBox/Lid', [-.3 * scale, -.2 * scale, .3 * scale], [.3 * scale, .2 * scale, .32 * scale])
    Usd.ModelAPI(root).SetKind('component')
    UsdSemantics.LabelsAPI.Apply(root, 'class').CreateLabelsAttr(['storage_box'])
    root.SetAssetInfo({'sourceId': 'example-storage-box', 'sourceAuthority': 'project-local',
                       'sourceIdKind': 'type', 'sourceIdScope': 'contract-examples', 'sourceRevision': 'B'})
    edit(stage, root)
    stage.GetRootLayer().Save()
    return path


def drifted(path, definition=APPROVED):
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    found = rejects(ad.drift(definition, path))
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before
    return found


def fields(found):
    return [f[0] for f in found]


def test_matching_asset_has_no_drift(tmp_path):
    assert drifted(publish(tmp_path)) == []
    assert drifted(publish(tmp_path, name='AssetROOT_StorageBox.usdc')) == []
    assert drifted(publish(tmp_path / 'cm', units=0.01, scale=100), changed(('interface', 'meters_per_unit'), 0.01)) == []


@pytest.mark.parametrize('path', EXAMPLES, ids=lambda p: p.stem)
def test_file_built_from_an_example_passes(tmp_path, path):
    """Units and axes differ between the examples: millimetres and Z, metres and Z, centimetres and Y."""
    from pxr import Usd, UsdGeom, UsdSemantics
    d = changed(('status',), 'approved', ad.read(path))
    face, name = d['interface'], d['asset']
    stage = Usd.Stage.CreateNew(str(tmp_path / f'{name}.usda'))
    root = UsdGeom.Xform.Define(stage, f'/{name}').GetPrim()
    stage.SetDefaultPrim(root)
    UsdGeom.SetStageUpAxis(stage, face['up_axis'])
    UsdGeom.SetStageMetersPerUnit(stage, face['meters_per_unit'])
    origin = face['origin']
    if origin == 'bottom centre':
        origin = [s / 2 if axis != face['up_axis'] else 0 for s, axis in zip(face['size'], 'XYZ')]
    low = [-o / face['meters_per_unit'] for o in origin]
    high = [(s - o) / face['meters_per_unit'] for s, o in zip(face['size'], origin)]
    for part in face['parts']:
        block(stage, f'/{name}/{part}', low, high)
    Usd.ModelAPI(root).SetKind(d['kind'])
    UsdSemantics.LabelsAPI.Apply(root, 'class').CreateLabelsAttr(d['class'])
    root.SetAssetInfo({ad.ASSET_INFO[k]: v for k, v in d['source'].items()})
    stage.GetRootLayer().Save()
    assert ad.main([str(written(tmp_path, d)), '--published', str(tmp_path / f'{name}.usda')]) == 0


def test_kind_changed_by_hand_is_reported(tmp_path):
    from pxr import Usd
    (field, message, following), = drifted(publish(tmp_path, lambda s, r: Usd.ModelAPI(r).SetKind('assembly')))
    assert field == 'kind' and 'component' in message and 'assembly' in message
    assert 'USD file is authoritative' in following


def test_other_drift_is_reported(tmp_path):
    from pxr import UsdSemantics
    cases = {'class': lambda s, r: UsdSemantics.LabelsAPI(r, 'class').GetLabelsAttr().Set(['crate'])}
    for key, name in ad.ASSET_INFO.items():
        if key != 'revision':
            cases[f'source.{key}'] = lambda s, r, n=name: r.SetAssetInfoByKey(n, 'other')
    for i, (field, edit) in enumerate(cases.items()):
        (found, _, following), = drifted(publish(tmp_path / str(i), edit))
        assert found == field and 'update the definition' in following
    assert fields(drifted(publish(tmp_path / 'up', up='Y'))) == ['interface.up_axis']
    assert fields(drifted(publish(tmp_path / 'cm', units=0.01, scale=100))) == ['interface.meters_per_unit']
    assert fields(drifted(publish(tmp_path / 'r'), changed(('source', 'revision'), 'A'))) == ['source.revision']


def test_value_that_the_usd_file_lacks_is_added_there(tmp_path):
    """The definition is right in these cases, so no advice says to update it."""
    from pxr import UsdSemantics
    cases = {'kind': lambda s, r: r.ClearMetadata('kind'),
             'class': lambda s, r: r.RemoveAPI(UsdSemantics.LabelsAPI, 'class'),
             'source.id': lambda s, r: r.ClearAssetInfoByKey('sourceId')}
    for field, edit in cases.items():
        (found, message, following), = drifted(publish(tmp_path / field, edit))
        assert found == field
        assert message.endswith('the USD file has nothing')   # other tools read this ending
        assert 'have the owner add it on the asset root' in following and 'definition' not in following


def test_file_name_must_be_the_asset_name(tmp_path):
    for name in ('Pump_final_v3.usda', 'StorageBox_v2.usda', 'SceneROOT_StorageBox.usda'):
        (field, message, following), = drifted(publish(tmp_path, name=name))
        assert field == 'asset' and name in message and 'AssetROOT_StorageBox.usda' in following


def test_units_and_up_axis_must_be_written_in_the_file(tmp_path):
    """USD reads 0.01 and Y when nothing is written, even if the definition says the same."""
    fallback = changed(('interface', 'up_axis'), 'Y', changed(('interface', 'meters_per_unit'), 0.01, APPROVED))
    del fallback['interface']['size'], fallback['interface']['origin']
    for definition in (APPROVED, fallback):
        found = drifted(publish(tmp_path / definition['interface']['up_axis'], up=None, units=None), definition)
        assert fields(found) == ['interface.meters_per_unit', 'interface.up_axis']
        for _, message, following in found:
            assert message.endswith('the USD file has nothing') and 'have the owner add it' in following


def test_size_in_another_unit_or_axis_is_reported(tmp_path):
    from pxr import Usd, UsdGeom
    (field, message, following), = drifted(publish(tmp_path / 'mm', scale=1000))
    assert field == 'interface.size' and '[600, 400, 320] m' in message
    assert '1000 times' in following

    def exchange(stage, root):   # a file in centimetres and Y-up, used without conversion
        other = Usd.Stage.CreateNew(str(tmp_path / 'cm_y.usda'))
        other.SetDefaultPrim(block(other, '/Body', [-30, 0, -20], [30, 32, 20]).GetPrim())
        UsdGeom.SetStageMetersPerUnit(other, 0.01)
        UsdGeom.SetStageUpAxis(other, 'Y')
        other.GetRootLayer().Save()
        for part in ('Body', 'Lid'):
            stage.RemovePrim(f'/StorageBox/{part}')
            stage.DefinePrim(f'/StorageBox/{part}').GetReferences().AddReference('../cm_y.usda')
    (field, message, following), = drifted(publish(tmp_path / 'ref', exchange))
    assert field == 'interface.size' and '[60, 32, 40] m' in message
    assert '100 times' in following and 'another up axis' in following

    (field, _, following), = drifted(publish(tmp_path / 'other', scale=1.05))
    assert field == 'interface.size' and 'measure the asset' in following
    assert drifted(publish(tmp_path / 'near', scale=1.005)) == []   # inside the stated tolerance


def test_size_is_measured_from_the_points(tmp_path):
    def stale(stage, root):
        from pxr import UsdGeom
        body = UsdGeom.Mesh(stage.GetPrimAtPath('/StorageBox/Body'))
        body.CreateExtentAttr([(-9, -9, -9), (9, 9, 9)])
        hidden = block(stage, '/StorageBox/Helper', [0, 0, 0], [5, 5, 5])
        hidden.CreatePurposeAttr('guide')
        block(stage, '/StorageBox/Off', [0, 0, 0], [5, 5, 5]).MakeInvisible()
    assert drifted(publish(tmp_path, stale)) == []


def test_proxy_geometry_counts_only_when_there_is_nothing_else(tmp_path):
    def purpose(stage, root):
        block(stage, '/StorageBox/Rough', [-1, -1, 0], [1, 1, 1]).CreatePurposeAttr('proxy')
    path = publish(tmp_path / 'both', purpose)
    assert drifted(path) == []

    def alone(stage, root):
        from pxr import UsdGeom
        for part in ('Body', 'Lid'):
            UsdGeom.Mesh(stage.GetPrimAtPath(f'/StorageBox/{part}')).CreatePurposeAttr('proxy')
    assert drifted(publish(tmp_path / 'alone', alone)) == []
    assert fields(drifted(publish(tmp_path / 'wrong', alone, scale=2))) == ['interface.size']


def test_size_is_measured_at_the_default_time(tmp_path):
    from pxr import UsdGeom

    def points(stage, part):
        return UsdGeom.Mesh(stage.GetPrimAtPath(f'/StorageBox/{part}')).GetPointsAttr()

    def moving(stage, root):
        points(stage, 'Body').Set([p * 3 for p in points(stage, 'Body').Get()], 1)
    assert drifted(publish(tmp_path / 'both', moving)) == []

    def samples_only(stage, root):
        for part in ('Body', 'Lid'):
            value = points(stage, part).Get()
            points(stage, part).Clear()
            points(stage, part).Set(value, 1)
    (field, message, following), = drifted(publish(tmp_path / 'samples', samples_only))
    assert field == 'interface.size' and 'at the default time' in message and 'default value' in following


@pytest.mark.parametrize('value', [float('nan'), float('inf')])
def test_point_that_is_no_number_is_a_finding(tmp_path, value):
    def broken(stage, root):
        from pxr import UsdGeom
        attribute = UsdGeom.Mesh(stage.GetPrimAtPath('/StorageBox/Body')).GetPointsAttr()
        attribute.Set([(value, 0, 0), *list(attribute.Get())[1:]])
    path = publish(tmp_path, broken)
    no_box = changed(('interface', 'size'), base=changed(('interface', 'origin'), base=APPROVED))
    for definition in (APPROVED, no_box):
        (field, message, _), = drifted(path, definition)
        assert field == 'geometry' and message == '/StorageBox/Body has a point that is not a finite number'


@pytest.mark.parametrize('shape', ['Cylinder', 'Sphere'])
def test_turned_basic_shape_is_named_when_the_size_differs(tmp_path, shape):
    def turned(stage, root):
        from pxr import UsdGeom
        prim = getattr(UsdGeom, shape).Define(stage, '/StorageBox/Knob')
        prim.CreateRadiusAttr(.3)
        prim.AddTranslateOp().Set((0, 0, .5))
        prim.AddRotateXOp().Set(45)
    (field, _, following), = drifted(publish(tmp_path, turned))
    assert field == 'interface.size' and '/StorageBox/Knob is a turned cylinder, sphere' in following and 'by hand' in following


def test_asset_without_geometry_has_no_size(tmp_path):
    from pxr import UsdGeom

    def empty(stage, root):
        for part in ('Body', 'Lid'):
            UsdGeom.Mesh(stage.GetPrimAtPath(f'/StorageBox/{part}')).GetPointsAttr().Clear()
    (field, message, _), = drifted(publish(tmp_path, empty))
    assert field == 'interface.size' and 'no visible geometry' in message


def test_origin_in_another_place_is_reported(tmp_path):
    from pxr import UsdGeom
    path = publish(tmp_path / 'root', lambda s, r: UsdGeom.Xformable(r).AddTranslateOp().Set((1000, 0, 0)))
    (field, message, following), = drifted(path)
    assert field == 'interface.origin' and '[-999.7, 0.2, 0] m' in message and 'remove its translation' in following
    path = publish(tmp_path / 'box')
    (field, _, following), = drifted(path, changed(('interface', 'origin'), 'centre'))
    assert field == 'interface.origin' and 'below the root' in following
    assert drifted(path, changed(('interface', 'origin'), [0.3, 0.2, 0])) == []
    assert fields(drifted(path, changed(('interface', 'origin'), [0, 0, 0]))) == ['interface.origin']


def test_missing_file_is_named_first(tmp_path):
    def part(kind):
        def edit(stage, root):
            stage.RemovePrim('/StorageBox/Lid')
            prim = stage.DefinePrim('/StorageBox/Lid')
            prim.GetReferences().AddReference('./parts/gone.usda') if kind == 'reference' else prim.GetPayloads().AddPayload('./parts/gone.usda')
        return edit
    cases = {'reference': part('reference'), 'payload': part('payload'),
             'sublayer': lambda s, r: s.GetRootLayer().subLayerPaths.append('./parts/gone.usda')}
    for name, edit in cases.items():
        found = drifted(publish(tmp_path / name, edit))
        assert [f[:2] for f in found] == [('files', 'parts/gone.usda is missing')], name
        assert 'put the file in this place' in found[0][2]


@pytest.mark.parametrize('address', ['omniverse://localhost/lib/wood', 'https://example.com/lib/wood'])
def test_file_on_a_server_is_named_as_not_checked(tmp_path, capsys, address):
    from pxr import Sdf, Usd, UsdShade

    def texture(stage, root):
        UsdShade.Shader.Define(stage, '/StorageBox/Shader').CreateInput('file', Sdf.ValueTypeNames.Asset).Set(f'{address}.png')
    path = publish(tmp_path / 'texture', texture)
    (found,) = ad.drift(APPROVED, path)
    assert found['severity'] == 'advice' and found['message'].startswith(f'{address}.png cannot be checked here')
    assert 'server can be reached' in found['next']
    assert ad.main([str(written(tmp_path, APPROVED)), '--published', str(path)]) == 0
    assert 'PASS definition.json, but some files were not checked\n' in capsys.readouterr().out

    def parts(stage, root):
        for part in ('Body', 'Lid'):
            stage.RemovePrim(f'/StorageBox/{part}')
        root.GetReferences().AddReference(f'{address}.usd')
        root.ClearAssetInfoByKey('sourceId')   # can stand in the file on the server
    found = ad.drift(APPROVED, publish(tmp_path / 'reference', parts))
    assert [(f['field'], f['severity']) for f in found] == [('files', 'advice')]
    assert found[0]['message'].startswith(f'{address}.usd cannot be checked here') and 'size' in found[0]['message']

    def differs(stage, root):   # what this file itself says is still compared
        parts(stage, root)
        Usd.ModelAPI(root).SetKind('assembly')
    assert fields(drifted(publish(tmp_path / 'kind', differs))) == ['kind']


def test_missing_preview_environment_does_not_stop_the_comparison(tmp_path):
    def edit(stage, root):
        stage.GetRootLayer().subLayerPaths.append('../Envs/Standard/Environment.usda')
        stage.RemovePrim('/StorageBox/Lid')
    no_box = changed(('interface', 'size'), base=changed(('interface', 'origin'), base=APPROVED))
    found = ad.drift(no_box, publish(tmp_path / 'asset', edit))
    assert [(f['field'], f['severity']) for f in found] == [('files', 'advice'), ('interface.parts.Lid', 'reject')]
    assert found[0]['message'].startswith('../Envs/Standard/Environment.usda is missing. It holds only the preview environment')


def test_folder_name_with_an_at_sign_is_printed_right(tmp_path):
    def edit(stage, root):
        stage.DefinePrim('/StorageBox/More').GetReferences().AddReference('./lib@2/gone.usda')
    assert [f[:2] for f in drifted(publish(tmp_path / 'my@work', edit))] == [('files', 'lib@2/gone.usda is missing')]


def test_missing_texture_and_broken_reference_are_named(tmp_path):
    from pxr import Sdf, UsdShade

    def texture(stage, root):
        shader = UsdShade.Shader.Define(stage, '/StorageBox/Shader')
        shader.CreateInput('file', Sdf.ValueTypeNames.Asset).Set('./tex/wood.png')
        shader.SetSourceAsset('OmniPBR.mdl', 'mdl')   # the renderer finds this one
        stage.RemovePrim('/StorageBox/Lid')
    found = drifted(publish(tmp_path / 'texture', texture), changed(('interface', 'size'), base=APPROVED))
    assert found[0][:2] == ('files', 'tex/wood.png is missing (used by /StorageBox/Shader)')
    assert 'interface.parts.Lid' in fields(found)   # a texture does not stop the comparison

    def target(stage, root):
        stage.DefinePrim('/StorageBox/Body').GetReferences().AddInternalReference('/Nowhere')
    (field, message, _), = drifted(publish(tmp_path / 'target', target))
    assert field == 'files' and '/Nowhere' in message

    damaged = publish(tmp_path / 'damaged', lambda s, r: s.GetRootLayer().subLayerPaths.append('./GeoLyr.usda'))
    written(damaged.parent, 'no USD', 'GeoLyr.usda')
    assert [f[:2] for f in drifted(damaged)] == [('files', 'GeoLyr.usda cannot be opened as USD')]


def test_missing_file_beside_the_asset_is_not_its_fault(tmp_path):
    """A consumer gets the default prim only, so the preview environment (CC-00a) does not count."""
    def preview(stage, root):
        stage.DefinePrim('/Environment').GetReferences().AddReference('./gone.usda')
    assert drifted(publish(tmp_path, preview)) == []


def test_part_must_be_there_active_and_defined(tmp_path):
    def over(stage, root):
        stage.RemovePrim('/StorageBox/Lid')
        stage.OverridePrim('/StorageBox/Lid')
    no_box = changed(('interface', 'size'), base=changed(('interface', 'origin'), base=APPROVED))
    cases = {'nothing': (lambda s, r: s.RemovePrim('/StorageBox/Lid'), 'add this part'),
             'switched off': (lambda s, r: s.GetPrimAtPath('/StorageBox/Lid').SetActive(False), 'switch it on'),
             'only as an "over"': (over, 'define it')}
    for i, (what, (edit, repair)) in enumerate(cases.items()):
        (field, message, following), = drifted(publish(tmp_path / str(i), edit), no_box)
        assert field == 'interface.parts.Lid' and what in message and repair in following
    nested = changed(('interface', 'parts'), {'Lid/Handle': 'x'}, no_box)
    (_, message, _), = drifted(publish(tmp_path / 'above', cases['switched off'][0]), nested)
    assert '/StorageBox/Lid switched off' in message
    no_parts = changed(('interface', 'parts'), base=no_box)
    (field, message, _), = drifted(publish(tmp_path / 'root', lambda s, r: r.SetActive(False)), no_parts)
    assert field == 'asset' and 'switched off' in message


def sublayers(*names):
    from pxr import Sdf

    def edit(stage, root):
        for name in names:
            Sdf.Layer.CreateNew(str(ad.Path(stage.GetRootLayer().realPath).with_name(f'{name}.usda'))).Save()
            stage.GetRootLayer().subLayerPaths.append(f'./{name}.usda')
    return edit


def test_role_layer_without_an_owner_is_reported(tmp_path):
    (field, _, following), = drifted(publish(tmp_path, sublayers('MatLyr', 'VariLyr')))   # MatLyr has an owner
    assert field == 'capabilities.VariLyr' and following.startswith('name its owner')


def test_layer_with_an_unknown_role_is_renamed_first(tmp_path):
    """An owner for PaintLyr in the definition would be refused, so that advice would lead nowhere."""
    (field, message, following), = drifted(publish(tmp_path, sublayers('PaintLyr')))
    assert field == 'capabilities.PaintLyr' and 'not a role' in message
    assert following.startswith('have the owner rename the layer') and 'MatLyr' in following


@pytest.mark.parametrize('arc', ['payload', 'reference'])
def test_role_layer_behind_an_arc_on_the_root_is_seen(tmp_path, arc):
    from pxr import Sdf, Usd

    def edit(stage, root):
        inner = Usd.Stage.CreateNew(str(tmp_path / 'ContentsLyr.usda'))   # a collection, no role (CC-05a)
        inner.SetDefaultPrim(inner.DefinePrim('/StorageBox', 'Xform'))
        Sdf.Layer.CreateNew(str(tmp_path / 'VariLyr.usda')).Save()
        inner.GetRootLayer().subLayerPaths.append('./VariLyr.usda')
        inner.GetRootLayer().Save()
        root.GetPayloads().AddPayload('./ContentsLyr.usda') if arc == 'payload' else root.GetReferences().AddReference('./ContentsLyr.usda')
    assert fields(drifted(publish(tmp_path, edit))) == ['capabilities.VariLyr']


def test_source_id_stored_as_a_file_path_is_reported(tmp_path):
    from pxr import Sdf
    (field, message, following), = drifted(publish(tmp_path, lambda s, r: r.SetAssetInfoByKey('sourceId', Sdf.AssetPath('./box.step'))))
    assert field == 'source.id' and './box.step' in message and 'as text' in following


# ---------------------------------------------------------------- command line

def test_exit_codes(tmp_path, capsys):
    good = str(written(tmp_path, APPROVED, 'good.json'))
    bad = str(written(tmp_path, changed(('goal',)), 'bad.json'))
    assert ad.main([good]) == 0
    assert ad.main([good, bad]) == 1
    assert 'REJECT goal: missing. Next: ' in capsys.readouterr().out
    assert ad.main([str(tmp_path / 'absent.json')]) == 2
    assert ad.main([good, '--published', str(tmp_path / 'absent.usda')]) == 2
    path = publish(tmp_path)
    assert ad.main([good, '--published', str(path)]) == 0
    capsys.readouterr()
    assert ad.main([bad, '--published', str(path)]) == 1
    assert 'was not compared' in capsys.readouterr().out
    text = path.read_text(encoding='utf-8')
    other = tmp_path / 'other'
    other.mkdir()
    changed_file = written(other, text.replace('kind = "component"', 'kind = "assembly"'), 'StorageBox.usda')
    assert ad.main([good, '--published', str(changed_file)]) == 1


def test_trial_definition_is_refused_for_a_published_file(tmp_path, capsys):
    trial = str(written(tmp_path, BOX))
    assert ad.main([trial]) == 0
    capsys.readouterr()
    path = publish(tmp_path, up='Y')
    assert ad.main([trial, '--published', str(path)]) == 1
    out = capsys.readouterr().out
    assert 'REJECT status: trial values must not be published' in out
    assert 'REJECT interface.up_axis' in out   # the comparison still runs
    assert ad.main([trial, '--published', str(publish(tmp_path / 'same'))]) == 1


def test_one_unreadable_file_does_not_stop_the_others(tmp_path, capsys):
    deep = written(tmp_path, '[' * 100000 + ']' * 100000, 'deep.json')
    broken = written(tmp_path, '{', 'broken.json')
    good = written(tmp_path, BOX, 'good.json')
    assert ad.main([str(deep), str(broken), str(good)]) == 2
    out, err = capsys.readouterr()
    assert 'PASS good.json' in out
    assert err.count('run failed: ') == 2
    assert 'nested too deeply' in err


def test_file_with_a_byte_order_mark_is_read(tmp_path):
    assert ad.main([str(written(tmp_path, '\ufeff' + json.dumps(BOX)))]) == 0


def run_tool(*args, code='import sys, asset_definition as ad; sys.exit(ad.main(sys.argv[1:]))', **env):
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', **env}
    return subprocess.run([sys.executable, '-B', '-c', code, *map(str, args)], cwd=ad.Path(ad.__file__).parent, env=env, capture_output=True)


def test_missing_usd_core_is_said_and_gives_exit_2(tmp_path):
    good = written(tmp_path, APPROVED)
    blocked = 'import sys; sys.modules["pxr"] = None; import asset_definition as ad; sys.exit(ad.main(sys.argv[1:]))'
    assert run_tool(good, code=blocked).returncode == 0
    result = run_tool(good, '--published', 'StorageBox.usda', code=blocked)
    assert result.returncode == 2 and b'usd-core is missing' in result.stderr and b'Traceback' not in result.stderr


def test_console_without_the_letters_does_not_crash(tmp_path):
    d = changed(('interface', 'parts'), {'Body': '\u8ca8', 'Lid': '\u8ca8'})
    result = run_tool(written(tmp_path, d), PYTHONIOENCODING='cp1252', PYTHONUTF8='0')
    assert result.returncode == 1 and b'\\u8ca8' in result.stdout and b'Traceback' not in result.stderr


def test_crash_gives_exit_2(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(ad, 'check', lambda *a, **k: 1 / 0)
    assert ad.main([str(written(tmp_path, BOX))]) == 2
    assert 'ZeroDivisionError' in capsys.readouterr().err
