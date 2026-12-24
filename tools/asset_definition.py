"""Check asset definitions, and compare one with the USD file of the asset. Read-only.

A definition says what an asset is before it is built: source, kind, class, interface, goal
and one owner per role. profiles/asset-definition.schema.json describes the fields. Once the
asset is published, the USD file is authoritative.

Exit codes as in contract_check.py: 0 pass (advice allowed), 1 findings, 2 run failed.

Usage:
  python tools/asset_definition.py profiles/asset-definitions/*.json
  python tools/asset_definition.py profiles/asset-definitions/ShelfBracket.json --published ShelfBracket.usda
Needs jsonschema; --published also needs usd-core.
"""
import argparse
import difflib
import glob
import json
import math
import os
import re
import sys
import unicodedata
from pathlib import Path

from contract_check import REPO, ROLE_CATALOGUE, RunError, contract_version, kind_of, role_of

SCHEMA = REPO / 'profiles/asset-definition.schema.json'
ASSET_INFO = {'id': 'sourceId', 'authority': 'sourceAuthority', 'id_kind': 'sourceIdKind',
              'scope': 'sourceIdScope', 'revision': 'sourceRevision'}   # CC-27 storage
TOLERANCE, SMALLEST = 0.01, 0.0001   # size and origin: 1 % of the side, at least 0.1 mm
ROLE_NAME = re.compile(r'^(Asset|Scene)ROOT(_|$)|(^|_)[A-Za-z0-9]*(Lyr|LYR)(_|$)')
PLACEHOLDER = re.compile(r'\W*((todo|tbd|tba|fixme)\b.*|xxx+|n/?a|none|null|unknown)?\W*', re.I | re.S)
ABSOLUTE = re.compile(r'([a-z]:|~)?[\\/]|file:', re.I)
MISSING_FILE = 'put the file in this place, or have the owner correct the path in the USD file; then run the check again'
DIFFERENT = 'the USD file is authoritative: update the definition, or have the owner correct the asset'


class Twice(list):
    """The values of a key that is written more than once; plain JSON keeps only the last one."""


def pairs(items):
    out = {}
    for key, value in items:
        out[key] = Twice([*(out[key] if isinstance(out[key], Twice) else [out[key]]), value]) if key in out else value
    return out


def walk(node, path=()):
    """Every value with its path, the outer one first."""
    yield path, node
    if isinstance(node, (dict, list)) and not isinstance(node, Twice):
        for key, value in node.items() if isinstance(node, dict) else enumerate(node):
            yield from walk(value, (*path, key))


def read(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=pairs)
    except (OSError, ValueError) as exc:
        raise RunError(f'cannot read {path}: {exc}')
    except RecursionError:
        raise RunError(f'cannot read {path}: it is nested too deeply for a definition')


def finding(field, message, following, severity='reject'):
    return {'severity': severity, 'field': '.'.join(str(p) for p in field), 'message': message, 'next': following}


def show(value):
    return json.dumps(value, ensure_ascii=False, default=str)


def profile_revisions():
    """ID and revision of the profiles in this repository; other registries are not read."""
    out = {}
    for path in (REPO / 'profiles').glob('*.yaml'):
        found = dict(re.findall(r'^(id|revision): "?([^"\n]+)"?$', path.read_text(encoding='utf-8'), re.M))
        out[found.get('id')] = found.get('revision')
    return out


# ---------------------------------------------------------------- the definition alone

def schema_findings(d, schema):
    from jsonschema import Draft202012Validator
    for e in sorted(Draft202012Validator(schema).iter_errors(d), key=lambda e: [str(p) for p in e.absolute_path]):
        path = list(e.absolute_path)
        if e.validator == 'required':
            name = next(n for n in e.validator_value if f"'{n}'" in e.message)
            yield finding([*path, name], 'missing', e.schema['properties'][name]['x-next'])
        elif e.validator == 'additionalProperties':
            for name in sorted(set(e.instance) - set(e.schema['properties'])):
                yield finding([*path, name], 'unknown field', 'remove it, or correct its name: '
                              + ', '.join(e.schema['properties']))
        else:
            message = f'{show(e.instance)} is not allowed here' if e.validator in ('pattern', 'anyOf', 'contains') else e.message
            yield finding(path, message if len(message) < 200 else f'{message[:80]} ... {message[-80:]}', e.schema['x-next'])


def value_findings(d):
    """What JSON Schema cannot say about single values."""
    for path, value in walk(d):
        if isinstance(value, float) and not math.isfinite(value):
            yield finding(path, f'{value} is not a finite number', 'write the measured number')
        name = path[-1] if path and isinstance(path[-1], str) else ''
        supplier = path[:2] == ('interface', 'parts')   # copied unchanged, so spaces and odd words are allowed
        for text in (name, value):
            if not isinstance(text, str):
                continue
            hidden = [c for c in text if unicodedata.category(c) in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp')]
            if hidden:
                yield finding(path, 'holds the invisible character ' + ', '.join(f'U+{ord(c):04X}' for c in hidden),
                              'type the text again without it')
            elif text is value and not supplier and text != text.strip():
                yield finding(path, f'{show(text)} begins or ends with a space', 'remove the space')
            elif text is value and not supplier and PLACEHOLDER.fullmatch(text):
                yield finding(path, f'{show(text)} is a placeholder', 'write the real value, or ask the asset owner for it')
        if path[:1] == ('source',) and isinstance(value, str) and ABSOLUTE.match(value):
            yield finding(path, f'{show(value)} is a path on one computer',
                          'write the ID from the source system, not the place of the file')


def identifier(name):
    """OpenUSD decides which prim names are allowed. Without usd-core, Python's near-identical rule does."""
    try:
        from pxr import Sdf
    except ImportError:
        return name.isidentifier()
    return Sdf.Path.IsValidIdentifier(name)


def meaning_findings(d, schema, published):
    if ROLE_NAME.search(d['asset']):
        yield finding(['asset'], f"{show(d['asset'])} holds the name of a role or a file type",
                      'write only the name of the thing; the file name adds AssetROOT_ where it is needed (CC-26)')
    for i, term in enumerate(d['class']):
        if term != term.lower():
            yield finding(['class', i], f'{show(term)} holds a capital letter', f'write {show(term.lower())}')
    parts, seen = d['interface'].get('parts', {}), {}
    for ours, supplier in parts.items():
        if not all(identifier(step) for step in ours.split('/')):
            yield finding(['interface', 'parts', ours], 'is not a prim path that OpenUSD allows',
                          schema['properties']['interface']['properties']['parts']['propertyNames']['x-next'])
        if supplier in seen:
            yield finding(['interface', 'parts', ours], f'has the same supplier name as {seen[supplier]}: {show(supplier)}',
                          'give each part the supplier name that only this part has')
        seen.setdefault(supplier, ours)
    for role in d['capabilities']:
        if role not in ROLE_CATALOGUE:
            yield finding(['capabilities', role], 'unknown capability',
                          'use a role from the CC-20 catalogue: ' + ', '.join(ROLE_CATALOGUE))
    ours, named = profile_revisions(), set()
    excluded = {text.casefold() for text in d['goal']['not_fit_for']}
    for i, goal in enumerate(d['goal']['fit_for']):
        field, profile, version = ['goal', 'fit_for', i], goal['profile'], goal['version']
        if profile in named:
            yield finding([*field, 'profile'], f'{profile} is named twice', 'keep one entry per profile')
            continue
        named.add(profile)
        if excluded & {profile.casefold(), f'{profile} {version}'.casefold()}:
            yield finding([*field, 'profile'], f'{profile} is named in fit_for and in not_fit_for',
                          'keep it in one of the two lists')
        near = difflib.get_close_matches(profile.casefold(), ours, 1, 0.85)
        if profile in ours:
            if version != ours[profile]:
                yield finding([*field, 'version'], f'{profile} {version} is not the revision in profiles/',
                              f'review the goal against revision {ours[profile]}, then update the version')
        elif near:
            yield finding([*field, 'profile'], f'{profile} is not a profile ID; {near[0]} is', f'write {show(near[0])}')
        else:
            yield finding(field, f'{profile} {version} is not a profile of this repository, so it is not checked here',
                          'check it with the tool that owns this profile', 'advice')
    left_out = [name for name in ('size', 'origin') if name not in d['interface']]
    if left_out:
        yield finding(['interface'], f"the definition does not state {' and '.join(left_out)}, so "
                      f"{'they are' if len(left_out) == 2 else 'it is'} not checked",
                      'add interface.size in metres and interface.origin, or check them by hand', 'advice')
    if d['status'] == 'trial':
        yield finding(['status'], 'trial values must not be published' if published else 'trial: the values are not approved',
                      'ask the asset owner to approve the definition; the owner then sets "approved"',
                      'reject' if published else 'advice')
    if contract_version() != schema['x-contract']:
        yield finding(['format'], f"the schema follows Contract {schema['x-contract']}, the repository has "
                      f'{contract_version()}', 'review the schema against the new Contract', 'advice')


def check(d, published=False):
    """Findings for one definition as read by read(). ``published``: trial values are refused."""
    try:
        import jsonschema  # noqa: F401
    except ImportError:
        raise RunError('jsonschema is missing; install it to check definitions')
    out = [finding(path, 'written more than once: ' + ', '.join(map(show, values)),
                   'keep one entry; one capability has one owner' if path[0] == 'capabilities' else 'keep one entry')
           for path, values in walk(d) if isinstance(values, Twice)]
    if out:
        return out
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    out = list(schema_findings(d, schema))
    if out:
        return out
    first = {}   # one finding per field: the first one leads to the repair
    for f in [*value_findings(d), *meaning_findings(d, schema, published)]:
        first.setdefault(f['field'], f)
    return list(first.values())


# ---------------------------------------------------------------- the definition and the USD file

def file_findings(stage, usd_file):
    """Files that are not there and other composition errors, at or below the asset root and in the saved
    variant selection. Second value: a USD file is missing, so the asset is incomplete."""
    from pxr import Sdf, Usd
    folder, root = Path(usd_file).absolute().parent, stage.GetDefaultPrim()
    broken, textures = {}, {}
    for error in stage.GetCompositionErrors():
        at, text = error.rootSite.path, str(error).strip().rstrip('.')
        if root and at != Sdf.Path.absoluteRootPath and not at.HasPrefix(root.GetPath()):
            continue   # for example the preview environment beside the asset (CC-00a)
        named = re.search('@(.+?)@', text) if error.errorType.name in ('ErrorType_InvalidAssetPath', 'ErrorType_InvalidSublayerPath') else None
        if not named:
            broken[text] = 'have the owner correct this reference; then run the check again'
            continue
        name, there = named[1], os.path.exists(named[1])
        if os.path.isabs(name) and Path(name).drive.lower() == folder.drive.lower():
            name = os.path.relpath(name, folder).replace('\\', '/')
        broken[f"{name} {'cannot be opened as USD' if there else 'is missing'}"] = MISSING_FILE
    for prim in Usd.PrimRange(root, Usd.TraverseInstanceProxies()) if root and not broken else ():
        for attribute in prim.GetAuthoredAttributes():
            if attribute.GetTypeName().type.typeName not in ('SdfAssetPath', 'VtArray<SdfAssetPath>'):
                continue
            value = attribute.Get(Usd.TimeCode.EarliestTime()) or ()
            for file in [value] if isinstance(value, Sdf.AssetPath) else value:
                # The renderer finds .mdl modules and the tiles of a <UDIM> name by itself.
                if file.path and not file.resolvedPath and not file.path.endswith('.mdl') and '<' not in file.path:
                    textures[f"{file.path.removeprefix('./')} is missing (used by {prim.GetPath()})"] = MISSING_FILE
    return [finding(['files'], message, following) for message, following in {**broken, **textures}.items()], bool(broken)


def state(stage, path):
    """What keeps a prim out of the asset, as (what the USD file has, next step), or None."""
    for step in path.GetPrefixes():
        prim = stage.GetPrimAtPath(step)
        if not prim:
            return 'nothing', 'have the owner add this part to the USD file, or correct our name for it in the definition'
        if not prim.IsActive():
            return f'{step} switched off (active = false)', 'have the owner switch it on'
        if not prim.IsDefined() or prim.IsAbstract():
            return f'{step} only as an "over" or a "class", so it does not appear', 'have the owner define it with "def"'
    return None


def bounds(root):
    """Box of all visible geometry as a consumer gets it: with the root's own transform, from the points
    and not from stored extents."""
    from pxr import Gf, Usd, UsdGeom
    time = Usd.TimeCode.EarliestTime()
    cache, box = UsdGeom.XformCache(time), Gf.Range3d()
    above = cache.GetParentToWorldTransform(root).GetInverse()
    prims = iter(Usd.PrimRange(root, Usd.TraverseInstanceProxies()))
    for prim in prims:
        if prim.IsA(UsdGeom.PointInstancer):
            prims.PruneChildren()
        elif not prim.IsA(UsdGeom.Gprim):
            continue
        shape = UsdGeom.Boundable(prim)
        if shape.ComputeVisibility(time) == 'invisible' or shape.ComputePurpose() == 'guide':
            continue
        extent = UsdGeom.Boundable.ComputeExtentFromPlugins(shape, time, cache.GetLocalToWorldTransform(prim) * above)
        if extent:
            box.UnionWith(Gf.Range3d(Gf.Vec3d(extent[0]), Gf.Vec3d(extent[1])))
    return box


def near(have, want, side):
    return abs(have - want) <= max(TOLERANCE * side, SMALLEST)


def size_findings(face, root, unit):
    """Size and origin in metres."""
    from pxr import UsdGeom
    if 'size' not in face and 'origin' not in face:
        return
    box = bounds(root)
    if box.IsEmpty():
        yield finding(['interface', 'size' if 'size' in face else 'origin'], 'the USD file holds no visible geometry to measure',
                      'have the owner add the geometry or make it visible')
        return
    size, place = [v * unit for v in box.GetSize()], [-v * unit for v in box.GetMin()]
    metres = lambda values: '[' + ', '.join(f'{round(v, 6) + 0:.4g}' for v in values) + '] m'
    want = face.get('size', size)
    if not all(near(h, w, w) for h, w in zip(size, want)):
        ratio, advice = max(size) / max(want), []
        same_shape = ratio > 0 and all(near(h / ratio, w, w) for h, w in zip(sorted(size), sorted(want)))
        if same_shape and not 0.12 < ratio < 9:
            advice.append(f'every side is {ratio:.4g} times as long. First check that the definition gives metres. If it does, the '
                          'points or a referenced file use another unit than metersPerUnit says: have the owner convert the geometry')
        if same_shape and not all(near(h / ratio, w, w) for h, w in zip(size, want)):
            advice.append('the sides are in another order. If the definition is right, the geometry comes from a file with '
                          'another up axis: have the owner turn the geometry')
        yield finding(['interface', 'size'], f'the definition says {metres(want)}, the USD file has {metres(size)}',
                      '; '.join(advice) or 'measure the asset; then update the definition, or have the owner correct the geometry')
        return   # the origin can only be judged in the right box
    if 'origin' not in face:
        return
    target = face['origin']
    if isinstance(target, str):
        target = [s / 2 for s in size]
        if face['origin'] == 'bottom centre':
            target['XYZ'.index(face['up_axis'])] = 0
    if not all(near(p, t, s) for p, t, s in zip(place, target, size)):
        moved = any(UsdGeom.Xformable(root).GetLocalTransformation().ExtractTranslation()) if root.IsA(UsdGeom.Xformable) else False
        yield finding(['interface', 'origin'], f"the definition says {show(face['origin'])}, which is {metres(target)} from the "
                      f'lowest corner of the box; the USD file has {metres(place)}',
                      'the asset root itself is moved: have the owner remove its translation' if moved else
                      'have the owner move the geometry below the root, or update the definition')


def drift(d, usd_file):
    """Differences between a valid definition and the USD file of the asset. Nothing is written."""
    try:
        from pxr import Tf, Usd, UsdGeom, UsdSemantics
    except ImportError:
        raise RunError('usd-core is missing or too old; install it to compare a definition with a USD file')
    try:
        stage = Usd.Stage.Open(str(usd_file))
    except Tf.ErrorException as exc:
        raise RunError(f'cannot open {usd_file}: ' + '; '.join(str(getattr(e, 'commentary', e)) for e in exc.args))
    out, incomplete = file_findings(stage, usd_file)
    if incomplete:
        return out   # what is missing in the asset may stand in the missing file
    root = stage.GetDefaultPrim()
    if not root:
        raise RunError(f'{usd_file} has no default prim, so there is no asset to compare; have the owner set it')
    face, info, name = d['interface'], root.GetAssetInfo(), Path(usd_file)
    if name.stem not in (d['asset'], f"AssetROOT_{d['asset']}") or not name.suffix.lower().startswith('.usd'):
        out.append(finding(['asset'], f"the definition says {show(d['asset'])}, the USD file is named {show(name.name)}",
                           f"compare with the file of this asset, or have the owner name it {d['asset']}.usda "
                           f"or AssetROOT_{d['asset']}.usda (CC-26)"))
    off = state(stage, root.GetPath())
    if off:
        return [*out, finding(['asset'], f'the USD file has the asset root {off[0]}', off[1])]

    labels = UsdSemantics.LabelsAPI(root, 'class').GetLabelsAttr().Get() if root.HasAPI(UsdSemantics.LabelsAPI, 'class') else []
    rows = [('kind', d['kind'], kind_of(root), 'kind'),
            ('class', sorted(d['class']), sorted(labels or []), 'SemanticsLabelsAPI:class with its labels')]
    rows += [(f'source.{k}', v, info.get(ASSET_INFO[k]), f'assetInfo {ASSET_INFO[k]}') for k, v in d['source'].items()]
    for field, want, have, place in rows:
        if not have:
            out.append(finding([field], f'the definition says {show(want)}, the USD file has nothing',
                               f'have the owner write {place} on the asset root {root.GetPath()}'))
        elif want != have:
            as_text = field.startswith('source.') and not isinstance(have, str)
            out.append(finding([field], f'the definition says {show(want)}, the USD file has {show(have)}',
                               f'have the owner store {place} as text (string)' if as_text else DIFFERENT))

    unit, up = UsdGeom.GetStageMetersPerUnit(stage), str(UsdGeom.GetStageUpAxis(stage))
    for field, key, same in (('meters_per_unit', 'metersPerUnit', math.isclose(face['meters_per_unit'], unit, rel_tol=1e-6)),
                             ('up_axis', 'upAxis', face['up_axis'] == up)):
        if not stage.HasAuthoredMetadata(key):
            out.append(finding(['interface', field], f'the definition says {show(face[field])}, {key} is not written in the file',
                               f'have the owner check that the geometry is built this way and add {key} = {show(face[field])} to the USD file'))
        elif not same:
            out.append(finding(['interface', field], f'the definition says {show(face[field])}, the USD file has '
                               + show(unit if key == 'metersPerUnit' else up), 'update the definition if the file is right, or have '
                               'the owner convert the asset; a new value alone does not change the geometry'))
    for part in face.get('parts', {}):
        off = state(stage, root.GetPath().AppendPath(part))
        if off:
            out.append(finding(['interface', 'parts', part], f'the definition says {show(part)}, the USD file has {off[0]}', off[1]))
    out += size_findings(face, root, unit if stage.HasAuthoredMetadata('metersPerUnit') else face['meters_per_unit'])

    # Layers of the asset itself, also behind a payload or reference on its root. Child assets have their own definition.
    # ContentsLyr only collects the role files (CC-05a), so it needs no owner.
    layers = [layer for arc in Usd.PrimCompositionQuery(root).GetCompositionArcs() for layer in arc.GetTargetNode().layerStack.layers]
    for role in sorted({role_of(layer.realPath)[0] for layer in layers} - {None, 'ContentsLyr'} - set(d['capabilities'])):
        known = role in ROLE_CATALOGUE
        out.append(finding(['capabilities', role], 'the USD file has a layer with this role, the definition names no owner' if known else
                           'the USD file has a layer with this name, which is not a role of the CC-20 catalogue',
                           'name its owner in the definition, or have the owner of the asset remove the layer' if known else
                           'have the owner rename the layer to one of these roles, then name its owner: ' + ', '.join(ROLE_CATALOGUE)))
    return out


def run(name, usd_file):
    """Check one definition, print the result and return True when it passes."""
    d = read(name)
    found = check(d, published=bool(usd_file))
    wrong = any(f['severity'] == 'reject' and f['field'] != 'status' for f in found)
    if usd_file and not wrong:
        found += drift(d, usd_file)
    bad = any(f['severity'] == 'reject' for f in found)
    print(f"{'FAIL' if bad else 'PASS'} {Path(name).name}")
    for f in found:
        print(f"  {f['severity'].upper():6} {show(f['field'])[1:-1] or 'definition'}: {f['message']}. Next: {f['next']}.")
    if usd_file and wrong:
        print('  The USD file was not compared. Correct the definition first.')
    return not bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('definition', nargs='+', help='definition JSON files')
    ap.add_argument('--published', help='USD file of the asset; needs exactly one definition')
    args = ap.parse_args(argv)
    files = [f for name in args.definition for f in (sorted(glob.glob(name)) or [name])]
    if args.published and len(files) != 1:
        ap.error('--published needs exactly one definition')
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='backslashreplace')   # a console that cannot show every letter
    code = 0
    for name in files:
        try:
            code = max(code, 0 if run(name, args.published) else 1)
        except RunError as exc:
            print(f'run failed: {exc}', file=sys.stderr)
            code = 2
        except Exception as exc:   # a crash must not look like a finding
            print(f'run failed: {name}: {type(exc).__name__}: {exc}', file=sys.stderr)
            code = 2
    return code


if __name__ == '__main__':
    sys.exit(main())
