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
PLACEHOLDER = re.compile(r'\W*((todo|tbd|tba|fixme)\b.*|xxx+|unknown|\?+)\W*', re.I | re.S)
EMPTY = re.compile(r'\W+|\W*(n/?a|none|null)\W*', re.I)   # allowed in source: "-" and "NA" are real revisions
ONE_COMPUTER = re.compile(r'[a-z]:[\\/]|\\\\|file:', re.I)   # "/plant/4711" and "//erp/4711" are real IDs
PREVIEW = re.compile(r'(^|/)(Envs/|Environment|EnvLyr)')   # the preview environment of an asset (CC-00a)
MISSING_FILE = 'put the file in this place, or have the owner correct the path in the USD file; then run the check again'
SERVER = 'run the check where this server can be reached'
DIFFERENT = 'the USD file is authoritative: update the definition, or have the owner correct the asset'


def pairs(items):
    out = {}
    for key, value in items:
        if key in out:   # plain JSON would keep the last one silently
            raise ValueError(f'the key {show(key)} is written twice; keep one entry, for example one owner per role')
        out[key] = value
    return out


def walk(node, path=()):
    """Every value with its path, the outer one first."""
    yield path, node
    if isinstance(node, (dict, list)):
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
    found = [dict(re.findall(r'^(id|revision): "?([^"\n]+)"?$', path.read_text(encoding='utf-8'), re.M))
             for path in (REPO / 'profiles').glob('*.yaml')]
    return {f['id']: f.get('revision') for f in found if 'id' in f}


# ---------------------------------------------------------------- the definition alone

def schema_findings(d, schema):
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        raise RunError('jsonschema is missing; install it to check definitions')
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
        text, source = value if isinstance(value, str) else '', path[:1] == ('source',)
        hidden = [f'U+{ord(c):04X}' for c in f"{path[-1] if path else ''}{text}"
                  if unicodedata.category(c) in ('Cc', 'Cf', 'Cs', 'Zl', 'Zp')]
        if hidden:
            yield finding(path, f"holds the invisible character {', '.join(hidden)}", 'type the text again without it')
        elif isinstance(value, float) and not math.isfinite(value):
            yield finding(path, f'{value} is not a finite number', 'write the measured number')
        elif not text or path[:2] == ('interface', 'parts'):
            continue   # supplier names are copied unchanged, so spaces and odd words are allowed
        elif text != text.strip():
            yield finding(path, f'{show(text)} begins or ends with a space', 'remove the space')
        elif PLACEHOLDER.fullmatch(text) or not source and EMPTY.fullmatch(text):
            yield finding(path, f'{show(text)} is a placeholder', 'write the real value, or ask the asset owner for it')
        elif source and ONE_COMPUTER.match(text):
            yield finding(path, f'{show(text)} is a path on one computer',
                          'write the ID from the source system, not the place of the file')


def meaning_findings(d, schema, published):
    if ROLE_NAME.search(d['asset']):
        yield finding(['asset'], f"{show(d['asset'])} holds the name of a role or a file type",
                      'write only the name of the thing; the file name adds AssetROOT_ where it is needed (CC-26)')
    for i, term in enumerate(d['class']):
        if term != term.lower():
            yield finding(['class', i], f'{show(term)} holds a capital letter', f'write {show(term.lower())}')
    seen = {}
    for ours, supplier in d['interface'].get('parts', {}).items():
        if not all(step.isidentifier() for step in ours.split('/')):   # the same rule as in OpenUSD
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
    ours, named = profile_revisions(), {text.casefold(): 'in fit_for and in not_fit_for' for text in d['goal']['not_fit_for']}
    for i, goal in enumerate(d['goal']['fit_for']):
        field, profile, version = ['goal', 'fit_for', i], goal['profile'], goal['version']
        key, full = profile.casefold(), f'{profile} {version}'
        same = [name for name in ours if re.sub(r'[\s_-]', '', name) == re.sub(r'[\s_-]', '', key)]
        close = difflib.get_close_matches(profile, ours, 1, 0.85)
        if key in named or full.casefold() in named:
            yield finding([*field, 'profile'], f'{profile} is named {named.get(key) or named[full.casefold()]}', 'keep one entry')
        elif same and profile != same[0]:
            yield finding([*field, 'profile'], f'{profile} is not spelled like the profile ID', f'write {show(same[0])}')
        elif same and version != ours[profile]:
            yield finding([*field, 'version'], f'{full} is not the revision in profiles/',
                          f'review the goal against revision {ours[profile]}, then update the version')
        elif not same:
            yield finding(field, f'{full} is not a profile of this repository, so it is not checked here',
                          (f'did you mean {show(close[0])}? If not, ' if close else '') + 'check it with the tool that owns it', 'advice')
        named.setdefault(key, 'twice')
    left_out = [name for name in ('size', 'origin') if name not in d['interface']]
    if left_out:
        yield finding(['interface'], f"not checked, because the definition does not state it: {' and '.join(left_out)}",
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
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    found = list(schema_findings(d, schema)) or [*value_findings(d), *meaning_findings(d, schema, published)]
    first = {f['field']: f for f in reversed(found)}   # one finding per field: the first one leads to the repair
    return [f for f in found if first[f['field']] is f]


# ---------------------------------------------------------------- the definition and the USD file

def file_findings(stage, usd_file):
    """Files that cannot be opened and other composition errors, at or below the asset root and in the saved variant
    selection. Then whether a USD file is missing, and whether one lies on a server that is not reached here."""
    from pxr import Sdf, Usd
    folder, root, out, stop, remote = Path(usd_file).absolute().parent, stage.GetDefaultPrim(), {}, False, False
    written = {f'@{layer.ComputeAbsolutePath(name)}@': name for layer in stage.GetUsedLayers()
               for name in layer.GetCompositionAssetDependencies()}

    def add(message, following=MISSING_FILE, severity='reject'):
        out[message] = finding(['files'], message, following, severity)
    for error in stage.GetCompositionErrors():
        at, text, kind = error.rootSite.path, str(error).strip().rstrip('.'), error.errorType.name
        if root and at != Sdf.Path.absoluteRootPath and not at.HasPrefix(root.GetPath()):
            continue   # beside the asset, so a consumer does not get it
        named = [name for name in written if name in text] if kind.endswith(('AssetPath', 'SublayerPath')) else []
        file = min(named, key=text.index, default='')
        if '://' in written.get(file, ''):
            remote = True
            add(f'{written[file]} cannot be checked here. So size, origin and what is absent in the asset are not checked either',
                SERVER, 'advice')
            continue
        name = file.strip('@')
        what = 'cannot be opened as USD' if os.path.exists(name) else 'is missing'
        if name and Path(name).drive.lower() == folder.drive.lower():
            name = os.path.relpath(name, folder).replace('\\', '/')
        if kind.endswith('SublayerPath') and PREVIEW.search(name):
            add(f'{name} {what}. It holds only the preview environment', severity='advice')
            continue
        stop = True
        add(f'{name} {what}') if name else add(text, 'have the owner correct this reference; then run the check again')
    for prim in Usd.PrimRange(root, Usd.TraverseInstanceProxies()) if root and not stop else ():
        for attribute in prim.GetAuthoredAttributes():
            value = attribute.Get() if 'SdfAssetPath' in attribute.GetTypeName().type.typeName else None
            for file in [value] if isinstance(value, Sdf.AssetPath) else value or ():
                if '://' in file.path and not file.resolvedPath:
                    add(f'{file.path} cannot be checked here (used by {prim.GetPath()})', SERVER, 'advice')
                elif file.path and not file.resolvedPath and not re.search(r'\.mdl$|<', file.path):   # the renderer finds .mdl and <UDIM>
                    add(f"{file.path.removeprefix('./')} is missing (used by {prim.GetPath()})")
    return list(out.values()), stop, remote


def state(stage, path, remote):
    """What keeps a prim out of the asset, as (what the USD file has, next step), or None."""
    for step in path.GetPrefixes():
        prim = stage.GetPrimAtPath(step)
        if prim and not prim.IsActive():
            return f'{step} switched off (active = false)', 'have the owner switch it on'
        if prim and prim.IsDefined() and not prim.IsAbstract():
            continue
        if remote:
            return None   # the definition can stand in the file on the server
        return ((f'{step} only as an "over" or a "class", so it does not appear', 'have the owner define it with "def"') if prim else
                ('nothing', 'have the owner add this part to the USD file, or correct our name for it in the definition'))


def bounds(root):
    """Box of the visible geometry as a consumer gets it: with the root's own transform, at the default time, from the
    points and not from stored extents. Proxies count only when there is nothing else. Then the first prim with a point
    that is no number, and the first turned basic shape, whose box is too large."""
    from pxr import Gf, Usd, UsdGeom
    time, boxes, broken, turned = Usd.TimeCode.Default(), (Gf.Range3d(), Gf.Range3d()), '', ''
    cache = UsdGeom.XformCache(time)
    above = cache.GetParentToWorldTransform(root).GetInverse()
    prims = iter(Usd.PrimRange(root, Usd.TraverseInstanceProxies()))
    for prim in prims:
        instancer, points = prim.IsA(UsdGeom.PointInstancer), None
        if instancer:
            prims.PruneChildren()
        elif not prim.IsA(UsdGeom.Gprim):
            continue
        shape = UsdGeom.Boundable(prim)
        if shape.ComputeVisibility(time) == 'invisible' or shape.ComputePurpose() == 'guide':
            continue
        place = cache.GetLocalToWorldTransform(prim) * above
        if prim.IsA(UsdGeom.PointBased):
            points = UsdGeom.PointBased(prim).GetPointsAttr().Get(time)
            if points and points - points != points - points:   # only true for NaN and infinity
                broken = broken or prim.GetPath()
        elif not instancer and not prim.IsA(UsdGeom.Cube) and any(
                sum(abs(v) > 1e-6 for v in place.GetRow3(i).GetNormalized()) > 1 for i in range(3)):
            turned = turned or prim.GetPath()
        extent = UsdGeom.Boundable.ComputeExtentFromPlugins(shape, time, place)
        if extent:
            boxes[shape.ComputePurpose() == 'proxy'].UnionWith(Gf.Range3d(Gf.Vec3d(extent[0]), Gf.Vec3d(extent[1])))
    return boxes[boxes[0].IsEmpty()], broken, turned


def near(have, want, side):
    return abs(have - want) <= max(TOLERANCE * side, SMALLEST)


def size_findings(face, root, unit):
    """Size and origin in metres."""
    from pxr import UsdGeom
    box, broken, turned = bounds(root)
    if broken:
        yield finding(['geometry'], f'{broken} has a point that is not a finite number', 'have the owner export this mesh again')
        return
    stated = [name for name in ('size', 'origin') if name in face]
    if stated and box.IsEmpty():
        yield finding(['interface', stated[0]], 'the USD file holds no visible geometry to measure at the default time',
                      'have the owner add the geometry, make it visible, or write a default value beside its animation')
    if not stated or box.IsEmpty():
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
        if turned:
            advice.append(f'{turned} is a turned cylinder, sphere or other basic shape. The check measures the box around it, '
                          'which can be too large: measure this shape by hand')
        yield differs('interface.size', metres(want), metres(size),
                      '; '.join(advice) or 'measure the asset; then update the definition, or have the owner correct the geometry')
        return   # the origin can only be judged in the right box
    target = face.get('origin', place)
    if isinstance(target, str):
        target = [s / 2 for s in size]
        if face['origin'] == 'bottom centre':
            target['XYZ'.index(face['up_axis'])] = 0
    if not all(near(p, t, s) for p, t, s in zip(place, target, size)):
        moved = root.IsA(UsdGeom.Xformable) and any(UsdGeom.Xformable(root).GetLocalTransformation().ExtractTranslation())
        yield differs('interface.origin', f"{show(face['origin'])}, which is {metres(target)} from the lowest corner of the box",
                      metres(place), 'the asset root itself is moved: have the owner remove its translation' if moved else
                      'have the owner move the geometry below the root, or update the definition')


def differs(field, want, have, following):
    return finding([field], f'the definition says {want}, the USD file has {have}', following)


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
    out, stop, remote = file_findings(stage, usd_file)
    if stop:
        return out   # what is missing in the asset may stand in the missing file
    root, name = stage.GetDefaultPrim(), Path(usd_file)
    if not root:
        raise RunError(f'{usd_file} has no default prim, so there is no asset to compare; '
                       + (out[0]['message'] if remote else 'have the owner set it'))
    if name.stem not in (d['asset'], f"AssetROOT_{d['asset']}") or not name.suffix.lower().startswith('.usd'):
        out.append(finding(['asset'], f"the definition says {show(d['asset'])}, the USD file is named {show(name.name)}",
                           f"compare with the file of this asset, or have the owner name it {d['asset']}.usda "
                           f"or AssetROOT_{d['asset']}.usda (CC-26)"))
    off = state(stage, root.GetPath(), remote)
    if off:
        return [*out, finding(['asset'], f'the USD file has the asset root {off[0]}', off[1])]

    face, info = d['interface'], root.GetAssetInfo()
    labels = UsdSemantics.LabelsAPI(root, 'class').GetLabelsAttr().Get() if root.HasAPI(UsdSemantics.LabelsAPI, 'class') else []
    unit, up = UsdGeom.GetStageMetersPerUnit(stage), str(UsdGeom.GetStageUpAxis(stage))   # with the OpenUSD fallback
    rows = [('kind', d['kind'], kind_of(root), 'kind'),
            ('class', sorted(d['class']), sorted(labels or []), 'SemanticsLabelsAPI:class with its labels'),
            ('interface.meters_per_unit', face['meters_per_unit'], stage.HasAuthoredMetadata('metersPerUnit') and unit, 'metersPerUnit'),
            ('interface.up_axis', face['up_axis'], stage.HasAuthoredMetadata('upAxis') and up, 'upAxis')]
    rows += [(f'source.{k}', v, info.get(ASSET_INFO[k]), f'assetInfo {ASSET_INFO[k]}') for k, v in d['source'].items()]
    for field, want, have, place in rows:
        metadata = field.startswith('interface.')
        if not have and (metadata or not remote):
            out.append(differs(field, show(want), 'nothing', f'{place} is not written in the file: have the owner add it '
                               + ('if the geometry is built this way' if metadata else f'on the asset root {root.GetPath()}')))
        elif have and want != have and not (isinstance(have, float) and math.isclose(want, have, rel_tol=1e-6)):
            as_text = field.startswith('source.') and not isinstance(have, str)
            out.append(differs(field, show(want), show(have), f'have the owner store {place} as text (string)' if as_text else
                               DIFFERENT + ('. A new value alone does not change the geometry' if metadata else '')))
    parts = {part: state(stage, root.GetPath().AppendPath(part), remote) for part in face.get('parts', {})}
    out += [differs(f'interface.parts.{part}', show(part), *off) for part, off in parts.items() if off]
    out += size_findings({} if remote else face, root, unit if stage.HasAuthoredMetadata('metersPerUnit') else face['meters_per_unit'])

    # Layers of the asset itself, also behind a payload or reference on its root. Child assets have their own definition.
    # ContentsLyr only collects the role files (CC-05a), so it needs no owner.
    arcs = Usd.PrimCompositionQuery(root).GetCompositionArcs()
    for role in sorted({role_of(layer.realPath)[0] for arc in arcs for layer in arc.GetTargetNode().layerStack.layers}
                       - {None, 'ContentsLyr'} - set(d['capabilities'])):
        out.append(finding(['capabilities', role], *(
            ('the USD file has a layer with this role, the definition names no owner',
             'name its owner in the definition, or have the owner of the asset remove the layer') if role in ROLE_CATALOGUE else
            ('the USD file has a layer with this name, which is not a role of the CC-20 catalogue',
             'have the owner rename the layer to one of these roles, then name its owner: ' + ', '.join(ROLE_CATALOGUE)))))
    return out


def run(name, usd_file):
    """Check one definition, print the result and return True when it passes."""
    d = read(name)
    found = check(d, published=bool(usd_file))
    wrong = any(f['severity'] == 'reject' and f['field'] != 'status' for f in found)
    if usd_file and not wrong:
        found += drift(d, usd_file)
    bad = any(f['severity'] == 'reject' for f in found)
    open_files = ', but some files were not checked' if not bad and any(f['field'] == 'files' for f in found) else ''
    print(f"{'FAIL' if bad else 'PASS'} {Path(name).name}{open_files}")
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
        except Exception as exc:   # a crash must not look like a finding
            print('run failed:', exc if isinstance(exc, RunError) else f'{name}: {type(exc).__name__}: {exc}', file=sys.stderr)
            code = 2
    return code


if __name__ == '__main__':
    sys.exit(main())
