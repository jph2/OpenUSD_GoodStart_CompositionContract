"""Headless Composition Contract checker: the first slice of DT-03, DT-08 and DT-09.

Turns precise Composition Contract rules into read-only USD checks. Every finding names
its rule, CC IDs, prim path and layer. The checker never writes USD: a "fix" finding
carries a field-level dry-run edit (DT-04) for a reviewer or a later repair tool.

Severity
  reject  the owner must decide or repair; no edit is proposed (fatal)
  fix     a deterministic, behaviour-preserving edit is proposed (safe fix)
  advice  convention or evidence note; never fails the run

Exit codes
  0  pass: no reject or fix findings (advice allowed)
  1  check failed: at least one reject or fix finding
  2  run failed: bad arguments, missing profile, unreadable stage, limit exceeded, crash

Scope: one package directory per run. Entrypoints are its top-level SceneROOT_*.usda
files (or --entrypoint); asset entrypoints are found through the references and payloads
those stages compose, inside the package only. Variant selections are the saved ones.

Core independent of Omniverse UI (DT-08). Each rule is a plain function over a stage
context; the rule metadata mirrors usd-validate's BaseRule reporting (message, at=prim,
requirement, suggestion), so an adapter can register the same functions there later.

Usage:
  python tools/contract_check.py examples/01_LayeredScene --json report.json --csv report.csv
"""
import argparse
import csv
import hashlib
import json
import math
import re
import sys
import traceback
from dataclasses import dataclass, field, asdict
from contextlib import contextmanager
from pathlib import Path

CHECKER_VERSION = '0.2.0'
RULESET_CONTRACT = '0.4.1'
REPORT_SCHEMA = 'cc-check-report/0.1'
REPO = Path(__file__).resolve().parents[1]
SEVERITY_ORDER = {'reject': 0, 'fix': 1, 'advice': 2}
MATERIAL_MAPPING = REPO / 'profiles/openpbr-preview-mapping.json'   # CC-10a.4: the table is kept apart from the code

# CC-20 role catalogue, the CC-01 file table (Opinion, ConfigLyr) and the section 19 DATA sublayers.
ROLE_CATALOGUE = {
    'GeoLyr': 'CC-20', 'TransLyr': 'CC-20', 'MatLyr': 'CC-20', 'VariLyr': 'CC-20',
    'RigLyr': 'CC-20', 'AnimLyr': 'CC-20', 'EnvLyr': 'CC-20', 'CamLyr': 'CC-20',
    'LightLyr': 'CC-20', 'PhysicsLyr': 'CC-20', 'BehaviorLyr': 'CC-20', 'SimLyr': 'CC-20',
    'DataLyr': 'CC-20', 'RuntimeLyr': 'CC-20', 'PropertiesLyr': 'CC-20', 'PortsLyr': 'CC-20',
    'ConnectionsLyr': 'CC-20', 'RenderLyr': 'CC-20', 'SensorLyr': 'CC-20', 'ReviewLyr': 'CC-20',
    'OpinLYR': 'CC-01', 'ConfigLyr': 'CC-01',
    'IdentityLyr': 'CC-22 (section 19)', 'ContextLyr': 'CC-22 (section 19)', 'UNSMappingLyr': 'CC-22 (section 19)',
}
ROLE_SHAPED = re.compile(r'^(?P<role>[A-Za-z]+?(?:Lyr|LYR))(?:_(?P<suffix>.+))?$')
SCENE_ROOT = re.compile(r'^SceneROOT_[A-Za-z0-9][A-Za-z0-9_]*$')
ASSET_ROOT = re.compile(r'^AssetROOT_[A-Za-z0-9][A-Za-z0-9_]*$')
SOURCE_KEYS = {'sourceAuthority': 'source_id_authority', 'sourceIdKind': 'source_id_kind',
               'sourceIdScope': 'source_id_scope'}   # assetInfo key -> profile ontology key

RULES = []


def rule(rule_id, cc, scope, title):
    """Register a rule. scope: 'scene', 'asset' or 'package'."""
    def wrap(fn):
        RULES.append({'id': rule_id, 'cc': cc, 'scope': scope, 'title': title, 'fn': fn})
        return fn
    return wrap


@dataclass
class Finding:
    rule: str
    cc: list
    severity: str
    prim: str
    layer: str
    message: str
    evidence: dict = field(default_factory=dict)
    fix: dict = None
    entrypoints: list = field(default_factory=list)

    def key(self):
        return (self.rule, self.layer, self.prim, self.message)


class RunError(Exception):
    """A failure of the run itself (exit 2), not a contract finding."""


# ---------------------------------------------------------------- helpers

def rel(path):
    if not path:
        return ''
    p = Path(path)
    try:
        return p.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return 'external:' + p.as_posix()


def layer_file(layer):
    return Path(layer.realPath).resolve() if layer and layer.realPath else None


def sha256(path):
    inside = re.match(r'(.+\.usdz)\[', str(path))   # a file inside a package: the hash of the package
    return hashlib.sha256(Path(inside[1] if inside else path).read_bytes()).hexdigest()


def kind_of(prim):
    from pxr import Usd
    return Usd.ModelAPI(prim).GetKind() if prim and prim.IsValid() else ''


def is_group_kind(kind):
    from pxr import Kind
    return bool(kind) and Kind.Registry.IsA(kind, Kind.Tokens.group)


def list_items(list_op):
    items = []
    for name in ('explicitItems', 'prependedItems', 'appendedItems', 'addedItems'):
        items.extend(getattr(list_op, name, []) or [])
    return items


def iter_prims(stage, root=None):
    """Composed prims below root (default: pseudo-root), pruned at PointInstancers (CC-31/CC-05d)."""
    from pxr import Usd, UsdGeom
    it = iter(Usd.PrimRange(root or stage.GetPseudoRoot()))
    for prim in it:
        if prim.IsPseudoRoot():
            continue
        yield prim
        if prim.IsA(UsdGeom.PointInstancer):
            it.PruneChildren()


def local_layers(stage):
    return {id(l): l for l in stage.GetLayerStack(includeSessionLayers=False)}


def defining_spec(prim, prefer):
    """Strongest `def` spec, preferring layers in `prefer` (the consuming layer stack)."""
    from pxr import Sdf
    specs = [s for s in prim.GetPrimStack() if s.specifier == Sdf.SpecifierDef]
    for s in specs:
        if id(s.layer) in prefer:
            return s
    return specs[0] if specs else None


def unread(stage, kinds=('AssetPath', 'SublayerPath')):
    """Whether files are absent from the composed stage, so that a value or prim can stand in one of them."""
    return any(e.errorType.name.endswith(kinds) for e in stage.GetCompositionErrors())


def role_of(path):
    stem = Path(path).name.split('.')[0]
    m = ROLE_SHAPED.match(stem)
    return (m.group('role'), stem) if m else (None, stem)


def in_package(path, package):
    try:
        Path(path).resolve().relative_to(package)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- context

class Context:
    def __init__(self, package, profile_path, entrypoints, scene_root_policy, max_stages):
        from pxr import Usd
        self.package = package
        self.profile_path = profile_path
        self.profile = json.loads(profile_path.read_text(encoding='utf-8'))
        self.options = dict(self.profile.get('contract_check', {}))
        if scene_root_policy:
            self.options['scene_root_policy'] = scene_root_policy
        self.max_stages = max_stages
        self.scene_paths = entrypoints
        self.stages = {}          # path -> (loaded stage, kind 'scene'|'asset')
        self.unloaded = {}
        self.layer_edges = {}     # layer path -> {'sublayer_of': set, 'arc_from': set, 'arcs': set, 'sublayers': set}
        self.asset_paths = set()
        self.problems = {}        # address -> why it cannot be read, '' when it opens
        self.broken = {}          # layer path -> {(prim, arc, authored path, address, problem)}
        self.external = set()
        self.Usd = Usd

    # metrics and taxonomies declared by the profile
    def declared(self, key):
        for block in ('metrics', 'units'):
            value = self.profile.get(block, {}).get(key)
            if value is not None:
                return value
        return None

    def taxonomies(self):
        tax = self.profile.get('ontology', {}).get('taxonomies')
        return sorted(tax) if isinstance(tax, dict) and tax else None

    def open(self, path, role):
        key = str(path)
        if key in self.stages:
            return self.stages[key][0]
        if len(self.stages) >= self.max_stages:
            raise RunError(f'stage limit {self.max_stages} reached at {rel(path)}; raise --max-stages')
        from pxr import Tf
        try:
            stage = self.Usd.Stage.Open(key, self.Usd.Stage.LoadAll)
        except Tf.ErrorException:
            stage = None
        if not stage:
            raise RunError(f'cannot open stage {rel(path)}: the file is not readable as USD')
        self.stages[key] = (stage, role)
        return stage

    def open_unloaded(self, path):
        key = str(path)
        if key not in self.unloaded:
            self.unloaded[key] = self.Usd.Stage.Open(key, self.Usd.Stage.LoadNone)
        return self.unloaded[key]

    def edge(self, path):
        return self.layer_edges.setdefault(str(path), {
            'sublayer_of': set(), 'arc_from': set(), 'arcs': set(), 'sublayers': set()})

    def problem(self, layer, authored):
        """Why the file that a layer refers to cannot be read, or '' when it opens."""
        from pxr import Ar, Sdf, Tf
        address = layer.ComputeAbsolutePath(authored)
        if address not in self.problems:
            try:
                opens = bool(Sdf.Layer.FindOrOpen(address))
            except Tf.ErrorException:   # there, but damaged or another file type
                opens = False
            self.problems[address] = (
                '' if opens else
                'is on a server and cannot be checked here; run the checker where the server can be reached' if '://' in authored else
                'cannot be opened as USD' if Ar.GetResolver().Resolve(Sdf.Layer.SplitIdentifier(address)[0]) else
                'is missing; put the file there or correct the path')
        return self.problems[address]

    def target(self, layer, authored, arc, prim=''):
        """The file that a layer refers to, or None when it cannot be read; CCK-01 reports that."""
        from pxr import Sdf
        address, problem = layer.ComputeAbsolutePath(authored), self.problem(layer, authored)
        if problem:
            self.broken.setdefault(str(layer_file(layer)), set()).add((prim, arc, authored, address, problem))
            return None
        return Path(Sdf.Layer.SplitIdentifier(address)[0]).resolve()

    def scan_layer_graph(self, stage):
        """Record sublayer and reference/payload edges of every used layer (Sdf only)."""
        from pxr import Sdf
        for layer in stage.GetUsedLayers(includeClipLayers=False):
            if layer.anonymous or not layer.realPath:
                continue
            here = layer_file(layer)
            if not in_package(here, self.package):
                self.external.add(rel(here))
                continue
            node = self.edge(here)
            for sub in filter(None, layer.subLayerPaths):
                target = self.target(layer, sub, 'sublayer')
                node['sublayers'].add(str(target or sub))
                if target:
                    self.edge(target)['sublayer_of'].add(str(here))
            paths = []
            layer.Traverse(Sdf.Path.absoluteRootPath, paths.append)
            for p in paths:
                # A variant can hold arcs of its own, beside those of the prims in it.
                spec = layer.GetPrimAtPath(p) if p.IsPrimVariantSelectionPath() else layer.GetObjectAtPath(p)
                if not isinstance(spec, Sdf.PrimSpec):
                    continue
                for arc, item in [*(('reference', i) for i in list_items(spec.referenceList)),
                                  *(('payload', i) for i in list_items(spec.payloadList))]:
                    if not item.assetPath:
                        continue
                    target = self.target(layer, item.assetPath, arc, str(p))
                    node['arcs'].add(str(target or item.assetPath))
                    if not target:
                        continue
                    self.edge(target)['arc_from'].add(str(here))
                    if p.IsPrimVariantSelectionPath() and p.GetVariantSelection()[0] in SOLVERS:
                        continue   # the values of one solver (CC-10c.3), not an asset with an identity of its own
                    if in_package(target, self.package) and target.suffix.startswith('.usd'):
                        if role_of(target)[0] is None:   # role-shaped targets are internal content layers
                            self.asset_paths.add(str(target))
                        elif ASSET_ROOT.match(target.stem):
                            self.asset_paths.add(str(target))


# ---------------------------------------------------------------- stage rules

def finding(r, severity, prim, layer, message, **kw):
    return Finding(rule=r['id'], cc=list(r['cc']), severity=severity, prim=str(prim),
                   layer=layer, message=message, **kw)


@rule('CCK-01', ('CC-04', 'section 9'), 'both', 'Entrypoint composes without composition errors')
def check_composition_errors(r, ctx, stage, role):
    out, named = [], set()
    for layer in stage.GetUsedLayers(includeClipLayers=False):   # also what the saved variant selection leaves out
        for prim, arc, authored, address, problem in ctx.broken.get(str(layer_file(layer)), ()):
            named.add(f'@{address}@')
            out.append(finding(r, 'reject', prim, rel(layer.realPath), f'{arc} "{authored}" {problem}',
                               evidence={'file': rel(address) if Path(address).is_absolute() else authored}))
    for err in stage.GetCompositionErrors():
        if err.errorType.name.endswith(('AssetPath', 'SublayerPath')) and any(address in str(err) for address in named):
            continue
        out.append(finding(r, 'reject', '', rel(stage.GetRootLayer().realPath),
                           f'composition error: {str(err).strip()}'))
    return out


@rule('CCK-10', ('CC-04',), 'both', 'Default prim is set and valid')
def check_default_prim(r, ctx, stage, role):
    root = stage.GetRootLayer()
    where = rel(root.realPath)
    if root.HasDefaultPrim():
        prim = stage.GetDefaultPrim()
        if prim and prim.IsValid():
            return []
        return [finding(r, 'reject', '/' + root.defaultPrim, where,
                        f'defaultPrim "{root.defaultPrim}" names no composed prim')]
    roots = [p for p in stage.GetPseudoRoot().GetChildren() if p.IsDefined() and not p.IsAbstract()]
    if len(roots) == 1 and not unread(stage, 'SublayerPath'):
        name = roots[0].GetName()
        return [finding(r, 'fix', roots[0].GetPath(), where,
                        f'defaultPrim not set; the only root prim is /{name}',
                        fix={'op': 'set_layer_metadata', 'layer': where, 'field': 'defaultPrim', 'value': name})]
    return [finding(r, 'reject', '', where,
                    f'defaultPrim not set and {len(roots)} root prims exist; the owner must choose',
                    evidence={'root_prims': [str(p.GetPath()) for p in roots]})]


@rule('CCK-11', ('CC-31', 'CC-26'), 'scene', 'Scene root named after the scene (profile convention)')
def check_scene_root_name(r, ctx, stage, role):
    policy = ctx.options.get('scene_root_policy', 'advise')
    prim = stage.GetDefaultPrim()
    if policy == 'off' or not prim or prim.GetName() != 'World':
        return []
    severity = 'reject' if policy == 'require' else 'advice'
    return [finding(r, severity, prim.GetPath(), rel(stage.GetRootLayer().realPath),
                    'scene root is /World; the convention names it after the scene. CC-31 and the CC-01 '
                    'template exception allow /World, so this is a profile convention, not a contract rule. '
                    'A rename is a namespace edit (CC-27): no safe fix',
                    evidence={'policy': policy})]


def _metric(r, ctx, stage, key, authored, fallback, read, close, unit_fix_value):
    where = rel(stage.GetRootLayer().realPath)
    want = ctx.declared(key)
    if not authored:
        if want is None:
            return [finding(r, 'reject', '', where, f'{key} not authored and the profile declares none')]
        if close(want, fallback):
            return [finding(r, 'fix', '', where,
                            f'{key} not authored; the fallback {fallback} equals the profile value, '
                            'so authoring it keeps the interpretation',
                            fix={'op': 'set_layer_metadata', 'layer': where, 'field': key,
                                 'value': unit_fix_value(want)})]
        return [finding(r, 'reject', '', where,
                        f'{key} not authored; fallback {fallback} differs from profile {want}. '
                        'Authoring it would reinterpret every value (section 21): conversion needs a plan')]
    value = read()
    if want is not None and not close(want, value):
        return [finding(r, 'reject', '', where, f'{key} is {value}; the profile declares {want}. '
                        'Changing it alone does not convert geometry (CC-04, section 21)',
                        evidence={'authored': value, 'profile': want})]
    if want is None:
        return [finding(r, 'advice', '', where, f'{key} is {value}; the profile declares none, so no comparison')]
    return []


@rule('CCK-12', ('CC-04',), 'both', 'metersPerUnit authored and equal to the profile')
def check_meters_per_unit(r, ctx, stage, role):
    from pxr import UsdGeom
    return _metric(r, ctx, stage, 'metersPerUnit', UsdGeom.StageHasAuthoredMetersPerUnit(stage),
                   UsdGeom.LinearUnits.centimeters, lambda: UsdGeom.GetStageMetersPerUnit(stage),
                   lambda a, b: math.isclose(float(a), float(b), rel_tol=1e-6), float)


@rule('CCK-13', ('CC-04',), 'both', 'upAxis authored and equal to the profile')
def check_up_axis(r, ctx, stage, role):
    from pxr import UsdGeom
    return _metric(r, ctx, stage, 'upAxis', stage.HasAuthoredMetadata('upAxis'),
                   str(UsdGeom.GetFallbackUpAxis()), lambda: str(UsdGeom.GetStageUpAxis(stage)),
                   lambda a, b: str(a) == str(b), str)


@rule('CCK-20', ('CC-31',), 'scene', 'Top-level scene prim is assembly or group')
def check_scene_kind(r, ctx, stage, role):
    prim = stage.GetDefaultPrim()
    if not prim:
        return []
    kind = kind_of(prim)
    if kind in ('assembly', 'group'):
        return []
    spec = defining_spec(prim, local_layers(stage))
    return [finding(r, 'reject', prim.GetPath(), rel(spec.layer.realPath) if spec else '',
                    f'top-level scene prim has kind "{kind}"; CC-31 needs assembly, or group for a '
                    'never-published working scene. The choice is the scene owner\'s')]


def holds_models(stage, root):
    return [p for p in iter_prims(stage, root) if p != root and kind_of(p) in ('component', 'assembly')]


@rule('CCK-21', ('CC-31',), 'asset', 'Asset root kind: component for a leaf, assembly when it holds models')
def check_asset_kind(r, ctx, stage, role):
    prim = stage.GetDefaultPrim()
    if not prim:
        return []
    kind = kind_of(prim)
    models = holds_models(stage, prim)
    want = 'assembly' if models else 'component'
    if kind == want or not models and unread(stage):   # models can stand in a file that CCK-01 names
        return []
    spec = defining_spec(prim, local_layers(stage))
    where = rel(spec.layer.realPath) if spec else rel(stage.GetRootLayer().realPath)
    if not kind and spec:
        return [finding(r, 'fix', prim.GetPath(), where, f'asset root has no kind; expected "{want}"',
                        evidence={'descendant_models': [str(p.GetPath()) for p in models[:5]]},
                        fix={'op': 'set_prim_metadata', 'layer': where, 'spec_path': str(spec.path),
                             'field': 'kind', 'value': want})]
    return [finding(r, 'reject', prim.GetPath(), where,
                    f'asset root kind is "{kind}", expected "{want}"'
                    + (' (a component contains no further models)' if models else ''),
                    evidence={'descendant_models': [str(p.GetPath()) for p in models[:5]]})]


@rule('CCK-22', ('CC-31',), 'both', 'Contiguous model hierarchy: every parent of a model is group-kind')
def check_contiguous(r, ctx, stage, role):
    out, seen = [], set()
    local = local_layers(stage)
    top = stage.GetDefaultPrim()
    incomplete = unread(stage)
    for prim in iter_prims(stage):
        if kind_of(prim) not in ('component', 'assembly'):
            continue
        parent = prim.GetParent()
        while parent and not parent.IsPseudoRoot():
            path = parent.GetPath()
            kind = kind_of(parent)
            if path in seen or is_group_kind(kind):
                parent = parent.GetParent()
                continue
            seen.add(path)
            if top and parent == top:
                break   # CCK-20 / CCK-21 judge the scene or asset root itself
            spec = defining_spec(parent, local)
            where = rel(spec.layer.realPath) if spec else ''
            # Report at the defining spec, so one defect inside a referenced asset merges into one
            # finding; the composed path and the model below it go to the evidence.
            at = spec.path if spec else path
            evidence = {'composed_path': str(path), 'model_below': str(prim.GetPath())}
            if kind:
                out.append(finding(r, 'reject', at, where,
                                   f'model parent has kind "{kind}"; a component contains no further models '
                                   'and only group/assembly continue the hierarchy', evidence=evidence))
            elif incomplete:
                pass   # the kind can stand in a file that CCK-01 names
            elif parent.GetParent().IsPseudoRoot():
                out.append(finding(r, 'reject', at, where,
                                   'root prim above a model has no kind; assembly or group is the owner\'s choice',
                                   evidence=evidence))
            elif spec and in_package(spec.layer.realPath, ctx.package) and (
                    role_of(spec.layer.realPath)[0] == 'GeoLyr'
                    or Path(spec.layer.realPath).resolve() == Path(stage.GetRootLayer().realPath).resolve()):
                out.append(finding(r, 'fix', at, where,
                                   'model parent has no kind; model traversal skips the models below it',
                                   evidence=evidence,
                                   fix={'op': 'set_prim_metadata', 'layer': where, 'spec_path': str(spec.path),
                                        'field': 'kind', 'value': 'group'}))
            else:
                out.append(finding(r, 'reject', at, where,
                                   'model parent has no kind and is not defined in a GeoLyr or an asset root '
                                   'of this package; the defining owner must decide', evidence=evidence))
            parent = parent.GetParent()
    return out


@rule('CCK-23', ('CC-31',), 'both', 'Consumers do not repeat or override a referenced asset\'s kind')
def check_kind_override(r, ctx, stage, role):
    from pxr import Sdf
    out = []
    local = local_layers(stage)
    top = stage.GetDefaultPrim()
    for prim in iter_prims(stage):
        if role == 'asset' and top and prim == top:
            continue   # an interface wrapper authors its leaf's kind on its own root
        if not prim.HasAuthoredReferences():
            continue
        local_kind = [s for s in prim.GetPrimStack() if id(s.layer) in local and s.HasInfo('kind')]
        if not local_kind:
            continue
        targets, unknown = [], False
        for s in prim.GetPrimStack():
            if id(s.layer) in local:
                for ref in list_items(s.referenceList):
                    if ref.assetPath:
                        unknown = unknown or bool(ctx.problem(s.layer, ref.assetPath))
                        targets.append((Path(s.layer.ComputeAbsolutePath(ref.assetPath)).resolve(), ref.primPath))
        if unknown:
            continue   # CCK-01 names the file; its kind is not known
        asset_kinds = set()
        for path, prim_path in targets:
            asset = ctx.Usd.Stage.Open(str(path), ctx.Usd.Stage.LoadNone)
            target = asset.GetPrimAtPath(prim_path) if prim_path and not prim_path.isEmpty else asset.GetDefaultPrim()
            asset_kinds.add(kind_of(target))
        spec = local_kind[0]
        where = rel(spec.layer.realPath)
        mine = spec.GetInfo('kind')
        if asset_kinds == {mine}:
            out.append(finding(r, 'fix', prim.GetPath(), where,
                               f'consumer repeats the referenced asset\'s kind "{mine}"; it arrives through the reference',
                               fix={'op': 'clear_prim_metadata', 'layer': where, 'spec_path': str(spec.path), 'field': 'kind'}))
        else:
            out.append(finding(r, 'reject', prim.GetPath(), where,
                               f'consumer authors kind "{mine}" over referenced kind {sorted(asset_kinds)}',
                               evidence={'targets': [rel(p) for p, _ in targets]}))
    return out


@rule('CCK-24', ('CC-31', 'CC-05'), 'both', 'Kind readable above a payload while unloaded')
def check_kind_above_payload(r, ctx, stage, role):
    out = []
    unloaded = None
    local = local_layers(stage)
    for prim in iter_prims(stage):
        if not prim.HasAuthoredPayloads():
            continue
        kind = kind_of(prim)
        if not kind:
            continue
        unloaded = unloaded or ctx.open_unloaded(stage.GetRootLayer().realPath)
        # Load every outer payload (only this prim's own stays unloaded): a nested prim can
        # exist through a local spec yet take its kind from inside the outer payload.
        for anc in reversed(list(prim.GetPath().GetAncestorsRange())):
            if anc != prim.GetPath() and stage.GetPrimAtPath(anc).HasAuthoredPayloads():
                unloaded.Load(anc, ctx.Usd.LoadWithoutDescendants)
        before = kind_of(unloaded.GetPrimAtPath(prim.GetPath()))
        if before == kind:
            continue
        # Report at the spec that authors the payload arc: a consumer's copy of the same defect
        # merges into one finding on the asset interface instead of one per occurrence.
        with_payload = [s for s in prim.GetPrimStack() if list_items(s.payloadList)]
        spec = next((s for s in with_payload if id(s.layer) in local), with_payload[0] if with_payload else None)
        where = rel(spec.layer.realPath) if spec else ''
        owned = spec is not None and in_package(spec.layer.realPath, ctx.package)
        out.append(finding(r, 'fix' if owned else 'reject', spec.path if spec else prim.GetPath(), where,
                           f'kind "{kind}" appears only after loading the payload (unloaded: "{before}")',
                           fix={'op': 'set_prim_metadata', 'layer': where, 'spec_path': str(spec.path),
                                'field': 'kind', 'value': kind} if owned else None))
    return out


@rule('CCK-30', ('CC-32',), 'asset', 'Class labels on the asset root in each declared taxonomy')
def check_labels(r, ctx, stage, role):
    from pxr import UsdSemantics
    prim = stage.GetDefaultPrim()
    if not prim:
        return []
    where = rel(stage.GetRootLayer().realPath)
    taxonomies = ctx.taxonomies()
    out = []
    if taxonomies is None:
        taxonomies = ['class']
        out.append(finding(r, 'advice', prim.GetPath(), rel(ctx.profile_path),
                           'profile declares no taxonomies (ontology.taxonomies); checked the teaching taxonomy "class"'))
    for tax in taxonomies:
        if not prim.HasAPI(UsdSemantics.LabelsAPI, tax):
            out.append(finding(r, 'reject', prim.GetPath(), where,
                               f'SemanticsLabelsAPI:{tax} not applied; labels come from the type owner, '
                               'never from filename or geometry (CC-18)'))
            continue
        attr = UsdSemantics.LabelsAPI(prim, tax).GetLabelsAttr()
        terms = list(attr.Get() or []) if attr else []
        if not terms:
            out.append(finding(r, 'reject', prim.GetPath(), where, f'semantics:labels:{tax} is empty'))
            continue
        stack = attr.GetPropertyStack()
        where_attr = rel(stack[0].layer.realPath) if stack else where
        if tax == 'class' and any(t != t.lower() for t in terms):
            out.append(finding(r, 'reject', prim.GetPath(), where_attr,
                               f'class terms must be lowercase: {terms}'))
    return out


@rule('CCK-40', ('CC-27',), 'asset', 'Source identity in assetInfo on the asset root (provisional storage)')
def check_source_id(r, ctx, stage, role):
    prim = stage.GetDefaultPrim()
    if not prim:
        return []
    where = rel(stage.GetRootLayer().realPath)
    info = prim.GetAssetInfo() or {}
    onto = ctx.profile.get('ontology', {})
    source = info.get('sourceId')
    if not isinstance(source, str) or not source.strip():
        return [finding(r, 'reject', prim.GetPath(), where,
                        'assetInfo sourceId missing; import or allocate it under the declared authority, '
                        'never invent it')]
    out = []
    missing = [k for k, pk in SOURCE_KEYS.items() if not info.get(k) and not onto.get(pk)]
    if missing:
        out.append(finding(r, 'reject', prim.GetPath(), where,
                           f'sourceId "{source}" lacks {", ".join(missing)} in assetInfo and in the profile'))
    scope, declared = info.get('sourceIdScope'), onto.get('source_id_scope')
    if scope and declared and scope != declared:
        out.append(finding(r, 'reject', prim.GetPath(), where,
                           f'sourceIdScope "{scope}" differs from profile ontology.source_id_scope "{declared}"'))
    return out


# ---------------------------------------------------------------- materials, physics and sensors
#
# Profile block contract_check:
#   material_exceptions  {material spec path: reason}   declared CC-10a exceptions
#   nonvisual_sensors    true                           CC-10b applies; nonvisual_tokens is the pinned table
#   physics              true                           CC-10c applies
#   sensor_types         [prim type names]              CC-20a applies; sensor_schema names extension and version

NONVISUAL = 'omni:simready:nonvisual:'
NONVISUAL_TYPES = {'base': 'token', 'coating': 'token', 'attributes': 'token[]'}
# Solver variant set (CC-10c.3) -> prefixes of its attributes and applied schemas (SimReady isolation matrix)
SOLVERS = {'PhysX': ('physx', 'Physx'), 'Newton': ('newton:', 'Newton'), 'MuJoCo': ('mjc:', 'Mjc')}


def delivered(stage, ctx, root=None):
    """Prims below the default prim that this package defines, with their defining spec.

    What stands beside the default prim is the direct-open preview (CC-00a, CC-01): no consumer receives it.
    """
    top = root or stage.GetDefaultPrim()
    if not top or not top.IsValid():
        return
    local = local_layers(stage)
    for prim in iter_prims(stage, top):
        spec = defining_spec(prim, local)
        if spec and spec.layer.realPath and in_package(layer_file(spec.layer), ctx.package):
            yield prim, spec


def has_physics_api(prim):
    from pxr import UsdPhysics
    return prim.HasAPI(UsdPhysics.MaterialAPI)


def solver_opinions(spec):
    """Attributes and applied schemas of each solver on one spec: {solver: [names]}."""
    schemas = list_items(spec.GetInfo('apiSchemas')) if spec.HasInfo('apiSchemas') else []
    found = {}
    for solver, (attribute, schema) in SOLVERS.items():
        names = [p.name for p in spec.properties if p.name.startswith(attribute)] + [n for n in schemas if n.startswith(schema)]
        if names:
            found[solver] = sorted(names)
    return found


@contextmanager
def solver_selection(stage, holders, solver=None):
    """Every solver variant set Disabled, except one. Written to the session layer and removed again."""
    from pxr import Sdf, Usd
    session = stage.GetSessionLayer()
    before = Sdf.Layer.CreateAnonymous()
    before.TransferContent(session)
    try:
        with Usd.EditContext(stage, session):
            for path, names in holders.items():
                for name in names:
                    stage.GetPrimAtPath(path).GetVariantSet(name).SetVariantSelection('Enabled' if name == solver else 'Disabled')
        yield
    finally:
        session.TransferContent(before)


def check_solver_sets(r, ctx, stage, role):
    """CC-10c.3: one variant set per solver, Disabled by default, one payload each, at most one solver active."""
    from pxr import UsdShade
    top = stage.GetDefaultPrim()
    if not top or not top.IsValid():
        return []
    out, local = [], local_layers(stage)
    holders = {p.GetPath(): names for p in iter_prims(stage, top)
               if (names := [n for n in p.GetVariantSets().GetNames() if n in SOLVERS])}
    active = {}
    for path, names in holders.items():
        for name in names:
            if stage.GetPrimAtPath(path).GetVariantSet(name).GetVariantSelection() == 'Enabled':
                active.setdefault(name, []).append(str(path))
    if len(active) > 1:
        out.append(finding(r, 'reject', '', rel(stage.GetRootLayer().realPath),
                           f'{len(active)} solvers are active together: {", ".join(sorted(active))}; select at most one', evidence=active))

    if role == 'asset':
        single = ctx.options.get('single_solver', {}).get(str(top.GetPath()), {})
        own = holders.get(top.GetPath(), [])
        excepted = bool(single.get('reason')) and own == [single.get('solver')]
        for path in holders:
            prim = stage.GetPrimAtPath(path)
            for spec in (s for s in prim.GetPrimStack() if id(s.layer) in local):
                for name in (n for n in SOLVERS if n in spec.variantSets):
                    out += solver_set_findings(r, spec, name, prim == top, excepted)
        for name in own:
            if str(top.GetPath()) in active.get(name, []) and not excepted:
                out.append(finding(r, 'reject', str(top.GetPath()), rel(stage.GetRootLayer().realPath),
                                   f'solver variant set "{name}" is Enabled by default; publish the asset with Disabled'))

    materials = [p.GetPath() for p, _ in delivered(stage, ctx) if p.IsA(UsdShade.Material) and has_physics_api(p)]
    base = set()
    def opinions():
        for path in materials:
            for part in stage.GetPrimAtPath(path).GetPrimStack():
                if role == 'scene' and id(part.layer) not in local:
                    continue   # reported once, at the asset that holds it
                for solver, names in solver_opinions(part).items():
                    yield str(path), part, solver, names
    with solver_selection(stage, holders):
        for path, part, solver, names in opinions():
            base.add((path, solver))
            if not any(p.name.startswith('physics:') for p in part.properties):   # else reported as mixed into the base
                out.append(finding(r, 'reject', path, rel(part.layer.realPath),
                                   f'{solver} values {names} are active with no solver selected; put them behind the "{solver}" variant set'))
    for selected in sorted({n for names in holders.values() for n in names}):
        with solver_selection(stage, holders, selected):
            for path, part, solver, names in opinions():
                if solver == selected or (path, solver) in base:
                    continue
                open_case = (selected, solver) == ('MuJoCo', 'Newton')   # the SimReady matrix has no row for material values
                out.append(finding(r, 'advice' if open_case else 'reject', path, rel(part.layer.realPath),
                                   f'{solver} values {names} are active when {selected} is selected'
                                   + ('; confirm that the pinned MuJoCo schema reads them' if open_case else '')))
    return out


def solver_set_findings(r, spec, name, on_default_prim, excepted):
    """The authored shape of one solver variant set."""
    out, where = [], rel(spec.layer.realPath)
    def reject(text):
        out.append(finding(r, 'reject', str(spec.path), where, f'solver variant set "{name}" {text}'))
    variants = spec.variantSets[name].variants
    if not on_default_prim:
        reject('is not on the default prim of the asset')
    if set(variants.keys()) != {'Disabled', 'Enabled'}:
        reject(f'has the options {sorted(variants.keys())}; it needs Disabled and Enabled')
    for option, variant in variants.items():
        body = variant.primSpec
        content = [*(p.name for p in body.properties), *(c.name for c in body.nameChildren), *body.variantSets.keys(),
                   *(k for k in body.ListInfoKeys() if k not in ('specifier', 'typeName', 'payload', 'comment', 'documentation'))]
        payloads = list_items(body.payloadList)
        if option == 'Disabled' and (content or payloads):
            reject('has content in Disabled; leave it empty')
        if option == 'Enabled' and not excepted and (content or len(payloads) != 1 or not payloads[0].assetPath):
            reject('must hold only one payload file in Enabled; inline values need a reason in contract_check.single_solver')
    return out


def terminal_shader(material, context):
    """The shader behind one authored terminal, without the fallback to the universal terminal."""
    from pxr import UsdShade
    output = material.GetSurfaceOutput(context) if context else material.GetSurfaceOutput()
    for attr in (output.GetValueProducingAttributes() if output else []):
        if attr.GetPrim().IsA(UsdShade.Shader):
            return UsdShade.Shader(attr.GetPrim())
    return None


def value_source(shader, name):
    """Where a shader input takes its value from; None when nothing is authored."""
    shader_input = shader.GetInput(name)
    attrs = shader_input.GetValueProducingAttributes() if shader_input else []
    if not attrs or attrs[0].GetPrim() == shader.GetPrim() and not attrs[0].HasAuthoredValue():
        return None
    return attrs[0]


def upstream_files(prim, seen=None):
    """Files that a shader network reads, from this node upwards."""
    from pxr import Sdf, UsdShade
    seen = set() if seen is None else seen
    if prim.GetPath() in seen:
        return set()
    seen.add(prim.GetPath())
    files = set()
    for shader_input in UsdShade.ConnectableAPI(prim).GetInputs():
        for attr in shader_input.GetValueProducingAttributes():
            value = attr.Get()
            if isinstance(value, Sdf.AssetPath) and value.path:
                files.add(value.resolvedPath or value.path)
            elif attr.GetPrim() != prim and attr.GetPrim().IsA(UsdShade.Shader):
                files |= upstream_files(attr.GetPrim(), seen)
    return files


@rule('CCK-60', ('CC-10a',), 'both', 'Look material: OpenPBR in MaterialX plus a UsdPreviewSurface fallback, one set of values')
def check_look_material(r, ctx, stage, role):
    from pxr import UsdShade
    mapping = json.loads(MATERIAL_MAPPING.read_text(encoding='utf-8'))
    exceptions = ctx.options.get('material_exceptions', {})
    out = []
    for prim, spec in delivered(stage, ctx):
        if not prim.IsA(UsdShade.Material):
            continue
        material, where, problems = UsdShade.Material(prim), rel(spec.layer.realPath), []
        openpbr, preview = terminal_shader(material, 'mtlx'), terminal_shader(material, '')
        if has_physics_api(prim) and not openpbr and not preview:
            continue   # a physics material has no look (CC-10c)
        for shader, node, terminal in ((openpbr, mapping['default_node'], 'outputs:mtlx:surface'),
                                       (preview, mapping['fallback_node'], 'outputs:surface')):
            have = shader.GetShaderId() if shader else None
            if have != node:
                problems.append(f'{terminal} leads to {have or "no shader"}; CC-10a needs {node}')
        for name, other in mapping['inputs'].items() if not problems else ():
            a, b = value_source(openpbr, name), value_source(preview, other)
            if a is None and b is None or a and b and a == b and a.GetPrim() == prim:
                continue
            nodes = [x.GetPrim() for x in (a, b) if x and x.GetPrim() not in (prim, openpbr.GetPrim(), preview.GetPrim())]
            if len(nodes) == 2 and upstream_files(nodes[0]) == upstream_files(nodes[1]) != set():
                continue
            problems.append(f'{name} and {other} do not share one source; publish the value once as an input of the '
                            'Material and connect both shaders, or read the same texture')
        reason = exceptions.get(str(spec.path))
        for text in problems:
            out.append(finding(r, 'advice' if reason else 'reject', spec.path, where,
                               f'declared exception ({reason}): {text}' if reason else text))
    return out


@rule('CCK-61', ('CC-10b',), 'both', 'Sensor class on the look material: attribute types, required base, pinned table')
def check_sensor_class(r, ctx, stage, role):
    from pxr import UsdShade
    required, table = ctx.options.get('nonvisual_sensors'), ctx.options.get('nonvisual_tokens')
    out = []
    for prim, spec in delivered(stage, ctx):
        where = rel(spec.layer.realPath)
        attrs = {a.GetName()[len(NONVISUAL):]: a for a in prim.GetAuthoredAttributes() if a.GetName().startswith(NONVISUAL)}
        is_look = prim.IsA(UsdShade.Material) and not (has_physics_api(prim) and not terminal_shader(UsdShade.Material(prim), ''))
        if attrs and not is_look:
            out.append(finding(r, 'reject', spec.path, where, 'sensor class is not on the look Material (CC-10b.1)'))
            continue
        for name, attr in sorted(attrs.items()):
            want = NONVISUAL_TYPES.get(name)
            if not want:
                out.append(finding(r, 'reject', spec.path, where, f'{attr.GetName()} is not a sensor attribute of CC-10b'))
                continue
            if str(attr.GetTypeName()) != want:
                out.append(finding(r, 'reject', spec.path, where, f'{attr.GetName()} has type {attr.GetTypeName()}; it must be {want}'))
                continue
            value = attr.Get()
            words = [str(w) for w in (value or [])] if want.endswith('[]') else [str(value)] if value else []
            unknown = [w for w in words if table and w not in table.get(name, []) and w != 'none']
            if unknown:
                out.append(finding(r, 'reject', spec.path, where, f'{attr.GetName()} {unknown} is not in the table pinned in the profile'))
        if is_look and required:
            base = attrs['base'].Get() if 'base' in attrs else None
            if not base or base == 'none':
                out.append(finding(r, 'reject', spec.path, where, 'no sensor class (base); a sensor reads this material as unlabeled'))
        if attrs and not table:
            out.append(finding(r, 'advice', '', rel(ctx.profile_path),
                               'sensor words were not compared: contract_check.nonvisual_tokens names no pinned table'))
    return out


@rule('CCK-62', ('CC-10c',), 'both', 'Physics material: separate from the look, solver-neutral base, one switchable solver, bound on each collider')
def check_physics_material(r, ctx, stage, role):
    from pxr import UsdPhysics, UsdShade
    out = []
    for prim, spec in delivered(stage, ctx):
        where = rel(spec.layer.realPath)
        if prim.IsA(UsdShade.Material) and has_physics_api(prim):
            material = UsdShade.Material(prim)
            if terminal_shader(material, '') or terminal_shader(material, 'mtlx'):
                out.append(finding(r, 'reject', spec.path, where, 'one Material carries look and contact values; CC-10c needs a separate physics material'))
            for part in prim.GetPrimStack():
                solver = sorted(n for names in solver_opinions(part).values() for n in names)
                if solver and any(p.name.startswith('physics:') for p in part.properties):
                    out.append(finding(r, 'reject', part.path, rel(part.layer.realPath),
                                       f'solver values {solver} stand in the solver-neutral base; give each solver its own contribution'))
        if ctx.options.get('physics') and prim.HasAPI(UsdPhysics.CollisionAPI):
            bound, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial('physics')
            # Without a physics binding OpenUSD returns the look material here.
            if not bound or not has_physics_api(bound.GetPrim()):
                out.append(finding(r, 'reject', spec.path, where, 'collider has no physics material (material:binding:physics)'))
    out += check_solver_sets(r, ctx, stage, role)
    return out


@rule('CCK-63', ('CC-20a',), 'both', 'Sensor prims in SensorLyr, their render products in RenderLyr, schema pinned')
def check_sensor_owner(r, ctx, stage, role):
    from pxr import UsdRender, UsdShade
    types = set(ctx.options.get('sensor_types', []))
    out, sensors = [], []
    for prim, spec in delivered(stage, ctx):
        where = rel(spec.layer.realPath)
        layer_role = role_of(spec.layer.realPath)[0]
        if str(prim.GetTypeName()) in types:
            sensors.append(prim)
            if layer_role not in (None, 'SensorLyr'):
                out.append(finding(r, 'reject', spec.path, where, f'sensor prim is defined in {layer_role}; it belongs to the SensorLyr of its owner'))
        if prim.IsA(UsdShade.Material):
            for part in prim.GetPrimStack():
                if role_of(part.layer.realPath)[0] == 'SensorLyr':
                    out.append(finding(r, 'reject', part.path, rel(part.layer.realPath), 'SensorLyr writes on a material; the class belongs to the material\'s owner (CC-10b)'))
    if sensors and not ctx.options.get('sensor_schema'):
        out.append(finding(r, 'reject', '', rel(ctx.profile_path), 'profile has sensor prims but pins no contract_check.sensor_schema (extension and version)'))
    paths = {p.GetPath() for p in sensors}
    for prim in iter_prims(stage) if sensors else ():   # render products often stand beside the default prim
        if prim.IsA(UsdRender.Product) and paths & set(UsdRender.Product(prim).GetCameraRel().GetForwardedTargets()):
            spec = defining_spec(prim, local_layers(stage))
            if spec and role_of(spec.layer.realPath)[0] not in (None, 'RenderLyr'):
                out.append(finding(r, 'reject', spec.path, rel(spec.layer.realPath), f'render product of a sensor is defined in {role_of(spec.layer.realPath)[0]}; it belongs to RenderLyr'))
    return out


# ---------------------------------------------------------------- package (layer-name) rules

@rule('CCK-50', ('CC-20',), 'package', 'Role layer names come from the role catalogue')
def check_role_names(r, ctx):
    out = []
    extra = ctx.options.get('extra_roles', {})
    resources = set(ctx.options.get('resource_layers', []))
    for path, node in sorted(ctx.layer_edges.items()):
        p = Path(path)
        if not in_package(p, ctx.package) or not p.suffix.startswith('.usd'):
            continue
        role, stem = role_of(p)
        where = rel(p)
        if role:
            if role in ROLE_CATALOGUE or role in extra:
                continue
            out.append(finding(r, 'reject', '', where,
                               f'"{role}" is not in the role catalogue (CC-20 table, CC-01 file table, section 19 DATA); '
                               'declare it in the profile or rename it with its arcs and lock metadata',
                               evidence={'reached_by': sorted(rel(x) for x in node['sublayer_of'] | node['arc_from'])}))
        elif node['sublayer_of'] and where not in resources:
            out.append(finding(r, 'advice', '', where,
                               f'sublayer "{p.name}" has no role name; under CC-25/26 a standalone resource may '
                               'keep its published name. List it in contract_check.resource_layers to accept it',
                               evidence={'sublayer_of': sorted(rel(x) for x in node['sublayer_of'])}))
    return out


@rule('CCK-51', ('CC-26',), 'package', 'Entrypoint file names: SceneROOT_, AssetROOT_ or a plain leaf name')
def check_entry_names(r, ctx):
    out = []
    for path in ctx.scene_paths:
        if not SCENE_ROOT.match(Path(path).stem):
            out.append(finding(r, 'reject', '', rel(path), f'scene entrypoint "{Path(path).name}" is not SceneROOT_<Purpose>.usda'))
    for path in sorted(ctx.asset_paths):
        stem, node = Path(path).stem, ctx.layer_edges.get(path, {})
        if ASSET_ROOT.match(stem):
            if not node.get('arcs') and not node.get('sublayers'):
                out.append(finding(r, 'advice', '', rel(path),
                                   'AssetROOT_ marks a composition boundary, but this layer has no arcs'))
        elif 'ROOT' in stem or stem.startswith('Asset'):
            out.append(finding(r, 'reject', '', rel(path),
                               f'leaf "{Path(path).name}" carries Asset/ROOT; name a simple leaf directly for the asset'))
    return out


# ---------------------------------------------------------------- run

def contract_version():
    text = (REPO / 'CompositionContract.md').read_text(encoding='utf-8')
    m = re.search(r'\*\*Status:\*\* version (\d+\.\d+\.\d+)', text)
    return m.group(1) if m else 'unknown'


def run(package, profile_path=None, entrypoints=None, scene_root_policy=None, max_stages=64):
    from pxr import Usd
    package = Path(package).resolve()
    if not package.is_dir():
        raise RunError(f'package directory not found: {package}')
    profile_path = Path(profile_path).resolve() if profile_path else package / '_contracts/profile.json'
    if not profile_path.is_file():
        raise RunError(f'profile not found: {rel(profile_path)} (pass --profile)')
    if entrypoints:
        scenes = [(package / e).resolve() for e in entrypoints]
        missing = [rel(s) for s in scenes if not s.is_file()]
        if missing:
            raise RunError(f'entrypoint not found: {missing}')
    else:
        scenes = sorted(package.glob('SceneROOT_*.usd*'))
    if not scenes:
        raise RunError(f'no SceneROOT_*.usd* in {rel(package)}; pass --entrypoint')
    ctx = Context(package, profile_path, scenes, scene_root_policy, max_stages)

    for path in scenes:
        ctx.scan_layer_graph(ctx.open(path, 'scene'))
    for path in sorted(ctx.asset_paths):
        ctx.scan_layer_graph(ctx.open(Path(path), 'asset'))

    merged = {}
    def add(items, entry):
        for f in items:
            existing = merged.get(f.key())
            if existing:
                if entry and entry not in existing.entrypoints:
                    existing.entrypoints.append(entry)
            else:
                f.entrypoints = [entry] if entry else []
                merged[f.key()] = f

    for key, (stage, role) in sorted(ctx.stages.items()):
        for r in RULES:
            if r['scope'] in (role, 'both'):
                add(r['fn'](r, ctx, stage, role), rel(key))
    for r in RULES:
        if r['scope'] == 'package':
            add(r['fn'](r, ctx), '')

    findings = sorted(merged.values(), key=lambda f: (SEVERITY_ORDER[f.severity], f.rule, f.layer, f.prim, f.message))
    for f in findings:
        f.entrypoints.sort()
    counts = {s: sum(1 for f in findings if f.severity == s) for s in SEVERITY_ORDER}
    contract = contract_version()
    report = {
        'report_schema': REPORT_SCHEMA,
        'inputs': {
            'checker': {'file': 'tools/contract_check.py', 'version': CHECKER_VERSION, 'sha256': sha256(__file__)},
            'contract': {'file': 'CompositionContract.md', 'version': contract, 'ruleset_pinned_to': RULESET_CONTRACT},
            'usd_version': '.'.join(str(v) for v in Usd.GetVersion()),
            'resolver': 'Ar default resolver, no resolver context; relative package paths',
            'package': rel(package),
            'profile': {'file': rel(profile_path), 'id': ctx.profile.get('id') or ctx.profile.get('profile'),
                        'sha256': sha256(profile_path)},
            'options': {'scene_root_policy': ctx.options.get('scene_root_policy', 'advise'),
                        'extra_roles': sorted(ctx.options.get('extra_roles', {})),
                        'resource_layers': sorted(ctx.options.get('resource_layers', []))},
            'load_rules': 'LoadAll; payload-kind rule also opens LoadNone',
            'variants': 'saved selections only; other variant contexts not evaluated',
            'session_layer': 'none authored', 'time': 'default time only',
            'scene_entrypoints': [{'file': rel(p), 'sha256': sha256(p)} for p in scenes],
            'asset_entrypoints': [{'file': rel(p), 'sha256': sha256(p)} for p in sorted(ctx.asset_paths)],
        },
        'rules': [{'id': r['id'], 'cc': list(r['cc']), 'scope': r['scope'], 'title': r['title']} for r in RULES],
        'summary': {'stages_checked': len(ctx.stages), 'findings': len(findings), **counts,
                    'result': 'fail' if counts['reject'] or counts['fix'] else 'pass'},
        'findings': [asdict(f) for f in findings],
        'not_checked': {
            'layers_outside_package': sorted(ctx.external),
            'rules': ['CC-33 ports and connections', 'occurrence labels contradicting type labels (CC-32)',
                      'cc:role layer metadata versus file name', 'variant contexts other than the saved selections',
                      'materials outside the default prim, normal maps and texture colour space (CC-10a)',
                      'mapping differences recorded with a material (CC-10a.8), sensor family (CC-20a.6)',
                      'Kit or renderer behaviour', 'CC-27 occurrence and physical-instance IDs'],
        },
    }
    if contract != RULESET_CONTRACT:
        report['summary']['warning'] = f'ruleset pinned to contract {RULESET_CONTRACT}; repository contract is {contract}'
    return report


def write_csv(report, path):
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['severity', 'rule', 'cc', 'prim', 'layer', 'message', 'fix', 'entrypoints'])
        for f in report['findings']:
            w.writerow([f['severity'], f['rule'], ' '.join(f['cc']), f['prim'], f['layer'], f['message'],
                        json.dumps(f['fix'], sort_keys=True) if f['fix'] else '', ' '.join(f['entrypoints'])])


def print_summary(report, out=sys.stdout):
    i, s = report['inputs'], report['summary']
    print(f"contract_check {i['checker']['version']}  contract {i['contract']['version']} "
          f"(rules pinned {i['contract']['ruleset_pinned_to']})  USD {i['usd_version']}", file=out)
    print(f"package {i['package']}  profile {i['profile']['id']}  stages {s['stages_checked']} "
          f"({len(i['scene_entrypoints'])} scene, {len(i['asset_entrypoints'])} asset)", file=out)
    for f in report['findings']:
        cc = '/'.join(f['cc'])
        seen = f" [{len(f['entrypoints'])} entrypoints]" if len(f['entrypoints']) > 1 else ''
        print(f"{f['severity'].upper():6} {f['rule']} {cc:14} {f['prim'] or '-'}  {f['layer'] or '-'}{seen}\n"
              f"       {f['message']}", file=out)
    if s.get('warning'):
        print('WARNING ' + s['warning'], file=out)
    print(f"result {s['result'].upper()}: {s['reject']} reject, {s['fix']} fix, {s['advice']} advice", file=out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('package', help='package directory, e.g. examples/01_LayeredScene')
    ap.add_argument('--profile', help='profile JSON (default: <package>/_contracts/profile.json)')
    ap.add_argument('--entrypoint', action='append', help='scene entrypoint relative to the package (repeatable)')
    ap.add_argument('--scene-root-policy', choices=['off', 'advise', 'require'],
                    help='scene root named after the scene instead of /World (default: profile or advise)')
    ap.add_argument('--max-stages', type=int, default=64, help='stage limit; exceeding it fails the run')
    ap.add_argument('--json', help='write the JSON report here')
    ap.add_argument('--csv', help='write the CSV findings here')
    ap.add_argument('--quiet', action='store_true', help='no summary on stdout')
    args = ap.parse_args(argv)
    try:
        report = run(args.package, args.profile, args.entrypoint, args.scene_root_policy, args.max_stages)
        if args.json:
            Path(args.json).write_text(json.dumps(report, indent=2, sort_keys=False) + '\n', encoding='utf-8')
        if args.csv:
            write_csv(report, args.csv)
    except RunError as exc:
        print(f'run failed: {exc}', file=sys.stderr)
        return 2
    except Exception:
        traceback.print_exc()
        print('run failed: unexpected error', file=sys.stderr)
        return 2
    if not args.quiet:
        print_summary(report)
    return 1 if report['summary']['result'] == 'fail' else 0


if __name__ == '__main__':
    sys.exit(main())
