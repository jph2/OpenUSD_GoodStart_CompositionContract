"""Bounded adoption of the contract 0.4.0 ontology fields in the two maintained examples.

Authors, through Sdf/Usd APIs only:
- CC-31: `component` on leaf roots that lack a kind; `group` (or `assembly` for the
  top-level scene prim) on every parent between a referenced model and the stage
  root, in the GeoLyr that defines that parent. PointInstancer subtrees are skipped.
- CC-32: `SemanticsLabelsAPI:class` with one lowercase term on each published asset root.
- CC-27: provisional `assetInfo` source identity (project-local type IDs) on each
  published asset root.

Dry run by default; `--apply` archives every file it changes under
harness/evidence/before_ontology_fields/ before writing. Running again after an
apply finds nothing to change. No Kit launch; the read-back checks the model
hierarchy, labels and source IDs of every scene and asset root.
"""
import argparse
import hashlib
import json
from pathlib import Path

from pxr import Sdf, Usd, UsdGeom, UsdSemantics

REPO = Path(__file__).resolve().parents[1]
ARCHIVE = REPO / 'harness/evidence/before_ontology_fields'
TAXONOMY = 'class'
SOURCE = {'sourceAuthority': 'project-local', 'sourceIdKind': 'type'}

# file, prim, class term, source ID, profile scope
PACKAGES = {
    'examples/01_LayeredScene': ('CC-EXAMPLE-01', [
        ('010_ASS_USD/Cube.usda', '/Cube', 'cube', 'cc-example-01/Cube'),
        ('010_ASS_USD/Cone.usda', '/Cone', 'cone', 'cc-example-01/Cone'),
        ('010_ASS_USD/AssetROOT_CubeLofted.usda', '/Cube', 'cube', 'cc-example-01/Cube'),
        ('010_ASS_USD/AssetROOT_ConeLofted.usda', '/Cone', 'cone', 'cc-example-01/Cone'),
        ('010_ASS_USD/Assemblies/DisplayPair/AssetROOT_DisplayPair.usda', '/DisplayPair', 'display_pair', 'cc-example-01/DisplayPair'),
        ('010_ASS_USD/Assemblies/DisplayPairLofted/AssetROOT_DisplayPairLofted.usda', '/DisplayPair', 'display_pair', 'cc-example-01/DisplayPair'),
    ]),
    'examples/02_USDEssentials_Minimal': ('CC-ESSENTIALS-02', [
        ('010_ASS_USD/Cube.usda', '/Asset', 'cube', 'cc-essentials-02/Cube'),
        ('010_ASS_USD/Cone.usda', '/Asset', 'cone', 'cc-essentials-02/Cone'),
        ('010_ASS_USD/Cube_ColorVariants.usda', '/Asset', 'cube', 'cc-essentials-02/Cube'),
        ('010_ASS_USD/Cone_ColorVariants.usda', '/Asset', 'cone', 'cc-essentials-02/Cone'),
    ]),
}
MODEL_KINDS = ('component', 'assembly')


def rel(path):
    return Path(path).resolve().relative_to(REPO).as_posix()


def in_point_instancer(prim):
    p = prim.GetParent()
    while p and not p.IsPseudoRoot():
        if p.IsA(UsdGeom.PointInstancer):
            return True
        p = p.GetParent()
    return False


def roots(package):
    base = REPO / package
    return sorted(base.glob('SceneROOT_*.usda')) + sorted((base / '010_ASS_USD').rglob('AssetROOT_*.usda'))


def plan_assets(package, scope, assets, changes):
    for file, prim_path, term, source_id in assets:
        layer = Sdf.Layer.FindOrOpen(str(REPO / package / file))
        stage = Usd.Stage.Open(layer, Usd.Stage.LoadNone)
        prim = stage.GetPrimAtPath(prim_path)
        if not prim:
            raise RuntimeError(f'{package}/{file}: no prim {prim_path}')
        todo = []
        if not Usd.ModelAPI(prim).GetKind():
            todo.append(('kind', 'component'))
        labels = UsdSemantics.LabelsAPI(prim, TAXONOMY)
        if not prim.HasAPI(UsdSemantics.LabelsAPI, TAXONOMY) or list(labels.GetLabelsAttr().Get() or []) != [term]:
            todo.append(('label', term))
        wanted = dict(SOURCE, sourceId=source_id, sourceIdScope=scope)
        info = prim.GetAssetInfo()
        for key, value in wanted.items():
            if info.get(key) != value:
                todo.append(('assetInfo', (key, value)))
        if todo:
            changes.setdefault(layer, []).append(('asset', prim_path, todo, stage))


def apply_assets(changes):
    for layer, items in changes.items():
        for kind, prim_path, todo, stage in items:
            if kind != 'asset':
                continue
            stage.SetEditTarget(stage.GetRootLayer())
            prim = stage.GetPrimAtPath(prim_path)
            for what, value in todo:
                if what == 'kind':
                    Usd.ModelAPI(prim).SetKind(value)
                elif what == 'label':
                    UsdSemantics.LabelsAPI.Apply(prim, TAXONOMY).CreateLabelsAttr().Set([value])
                else:
                    prim.SetAssetInfoByKey(*value)


def plan_hierarchy(package, changes):
    """Parents without kind between a model and the stage root, by defining GeoLyr spec."""
    found = {}
    for root in roots(package):
        stage = Usd.Stage.Open(str(root), Usd.Stage.LoadAll)
        # Walk up from each placed model; for a scene also from its top-level prim,
        # which is `assembly` even when it holds no placed model (MotionGraphics).
        starts = [prim.GetParent() for prim in stage.Traverse()
                  if Usd.ModelAPI(prim).GetKind() in MODEL_KINDS and not in_point_instancer(prim)]
        if root.name.startswith('SceneROOT_') and stage.GetDefaultPrim():
            starts.append(stage.GetDefaultPrim())
        for parent in starts:
            while not parent.IsPseudoRoot():
                if not Usd.ModelAPI(parent).GetKind():
                    specs = [s for s in parent.GetPrimStack()
                             if s.specifier == Sdf.SpecifierDef and Path(s.layer.realPath).name.startswith('GeoLyr')]
                    if len(specs) != 1:
                        raise RuntimeError(f'{rel(root)} {parent.GetPath()}: {len(specs)} defining GeoLyr specs; resolve by hand')
                    spec = specs[0]
                    value = 'assembly' if parent.GetParent().IsPseudoRoot() else 'group'
                    key = (Sdf.Layer.FindOrOpen(spec.layer.identifier), str(spec.path))  # strong reference outlives the stage
                    if found.get(key, value) != value:
                        raise RuntimeError(f'{rel(spec.layer.realPath)} {spec.path}: conflicting kinds')
                    found[key] = value
                parent = parent.GetParent()
    for (layer, path), value in found.items():
        changes.setdefault(layer, []).append(('hierarchy', path, value, None))
    return len(found)


def apply_hierarchy(changes):
    for layer, items in changes.items():
        for kind, path, value, _ in items:
            if kind == 'hierarchy':
                layer.GetPrimAtPath(Sdf.Path(path)).kind = value


def write_layer(layer):
    path = Path(layer.realPath)
    original = path.read_bytes()
    text = layer.ExportToString()
    if not original.endswith((b'\n\n', b'\r\n\r\n')) and text.endswith('\n\n'):
        text = text.rstrip('\n') + '\n'  # keep the original single final newline
    if b'\r\n' in original:
        text = text.replace('\r\n', '\n').replace('\n', '\r\n')
    path.write_bytes(text.encode('utf-8'))
    layer.Reload(force=True)


def read_back():
    report = {}
    for package, (scope, assets) in PACKAGES.items():
        for root in roots(package):
            stage = Usd.Stage.Open(str(root), Usd.Stage.LoadAll)
            models = [p for p in stage.Traverse(Usd.TraverseInstanceProxies(Usd.PrimAllPrimsPredicate))
                      if Usd.ModelAPI(p).GetKind() in MODEL_KINDS and not in_point_instancer(p)
                      and not p.GetPath().pathString.startswith('/OmniverseKit')]
            reached = {p.GetPath() for p in stage.Traverse(Usd.TraverseInstanceProxies(Usd.PrimIsModel & Usd.PrimIsDefined))}
            missing = [str(p.GetPath()) for p in models if p.GetPath() not in reached]
            report[rel(root)] = {'models': len(models), 'not_reached_by_model_traversal': len(missing), 'examples': missing[:3]}
        for file, prim_path, term, source_id in assets:
            stage = Usd.Stage.Open(str(REPO / package / file), Usd.Stage.LoadAll)
            prim = stage.GetPrimAtPath(prim_path)
            labels = list(UsdSemantics.LabelsAPI(prim, TAXONOMY).GetLabelsAttr().Get() or [])
            report[f'{package}/{file}:{prim_path}'] = {
                'kind': Usd.ModelAPI(prim).GetKind(), 'labels': labels,
                'sourceId': prim.GetAssetInfoByKey('sourceId'),
                'ok': labels == [term] and prim.GetAssetInfoByKey('sourceId') == source_id}
    return report


def update_records(changed):
    ontology = {
        'contract': 'CompositionContract.md 0.4.0, CC-27/31/32; adopted by tools/adopt_ontology_fields.py',
        'kinds': 'Leaf roots and single-leaf wrappers component; assembly roots and the top-level scene prim assembly; occurrence, adjustment and part parents group (in the defining GeoLyr). PointInstancer prototypes stay outside the model hierarchy.',
        'taxonomies': {TAXONOMY: 'project teaching terms, lowercase, one term per asset type; revision 0.4.0'},
        'source_ids': 'Provisional project-local type IDs in assetInfo (sourceId, sourceAuthority, sourceIdKind, sourceIdScope); no governing PLM/ERP record exists for these teaching assets.',
        'ports': 'none; CC-33 ports wait for a pinned domain profile',
    }
    for package, (scope, _) in PACKAGES.items():
        path = REPO / package / '_contracts/profile.json'
        raw = path.read_text(encoding='utf-8')
        data = json.loads(raw)
        sort = raw == json.dumps(data, indent=2, sort_keys=True) + '\n'
        data['ontology'] = dict(ontology, source_id_scope=scope)
        path.write_text(json.dumps(data, indent=2, sort_keys=sort, ensure_ascii=False) + '\n', encoding='utf-8')
    manifest = REPO / 'examples/01_LayeredScene/_pipeline_reports/build_manifest.json'
    data = json.loads(manifest.read_text(encoding='utf-8'))
    data['subsequent_ontology_adoption'] = {
        'changes': {rel(p): hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in changed if 'examples/01_LayeredScene' in rel(p)},
        'prior_files': 'harness/evidence/before_ontology_fields/',
        'scope': 'Sdf/Usd-authored kind, semantic label and provisional source-ID fields (contract 0.4.0); prior observations are historical, not revalidated',
        'tests': 'USD read-back of model traversal, labels and source IDs only', 'kit_acceptance': 'pending',
    }
    manifest.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--apply', action='store_true', help='Archive and write the planned changes.')
    args = parser.parse_args()
    changes = {}
    for package, (scope, assets) in PACKAGES.items():
        plan_assets(package, scope, assets, changes)
    apply_assets(changes)  # in memory, so the hierarchy plan sees the new leaf kinds
    groups = sum(plan_hierarchy(package, changes) for package in PACKAGES)
    apply_hierarchy(changes)
    files = sorted(rel(layer.realPath) for layer in changes)
    print(json.dumps({'files': files, 'hierarchy_kinds': groups,
                      'asset_roots': sum(1 for items in changes.values() for i in items if i[0] == 'asset')}, indent=2))
    if not args.apply or not changes:
        if changes:
            print('Dry run: nothing written. Use --apply.')
        else:
            print('Nothing to change.')
        return
    if ARCHIVE.exists():
        raise SystemExit(f'{rel(ARCHIVE)} exists; inspect it before adopting again.')
    extra = [f'{p}/_contracts/profile.json' for p in PACKAGES] + ['examples/01_LayeredScene/_pipeline_reports/build_manifest.json']
    originals = {}
    for name in files + extra:
        destination = ARCHIVE / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((REPO / name).read_bytes())
        originals[name] = hashlib.sha256((REPO / name).read_bytes()).hexdigest()
    (ARCHIVE / 'sha256.json').write_text(json.dumps(originals, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    for layer in changes:
        write_layer(layer)
    update_records([layer.realPath for layer in changes])
    report = read_back()
    (ARCHIVE / 'read_back_after.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
