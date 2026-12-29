"""Bounded adoption of CC-10a in the locally authored materials of the two maintained examples.

Each material in MATERIALS keeps its UsdPreviewSurface shader as the fallback and gains an
OpenPBR node on `outputs:mtlx:surface`. The values that the fallback holds today move
unchanged to inputs of the Material, and both shaders read them from there. Which input
matches which is read from profiles/openpbr-preview-mapping.json. Bindings, variants and
prim paths stay as they are; the OmniPBR ground of the Omniverse template is not touched.

Dry run by default; `--apply` writes. A second run finds nothing to change. After writing it
compares each resolved fallback value with the value before. No Kit or renderer run.
"""
import argparse
import json
from pathlib import Path

from pxr import Sdf, Usd, UsdShade

from adopt_ontology_fields import REPO, rel, write_layer

MAPPING = json.loads((REPO / 'profiles/openpbr-preview-mapping.json').read_text(encoding='utf-8'))
ONE, TWO = 'examples/01_LayeredScene/', 'examples/02_USDEssentials_Minimal/'
MATERIALS = {
    ONE + '010_ASS_USD/Cube.usda': ('/Cube/Looks', ('Red', 'Blue', 'Yellow')),
    ONE + '010_ASS_USD/Cone.usda': ('/Cone/Looks', ('Red', 'Blue', 'Yellow')),
    TWO + '010_ASS_USD/Cube_ColorVariants.usda': ('/Asset/Looks', ('Red', 'Blue')),
    TWO + '010_ASS_USD/Cone_ColorVariants.usda': ('/Asset/Looks', ('Red', 'Blue', 'Yellow', 'Green')),
    TWO + '020_BASE_LYR/MatLyr.usda': ('/World/Looks', ('Red', 'Blue', 'Yellow', 'Green')),
}
DIFFERENCE = ('No OpenPBR feature outside the mapping is used. OpenPBR and UsdPreviewSurface are different '
              'shading models, so the two need not look identical.')


def fallback_values(stage, looks, names):
    values = {}
    for name in names:
        shader = UsdShade.Material(stage.GetPrimAtPath(f'{looks}/{name}')).ComputeSurfaceSource()[0]
        for shader_input in shader.GetInputs():
            values[name, shader_input.GetBaseName()] = shader_input.GetValueProducingAttributes()[0].Get()
    return values


def adopt(stage, path):
    """Rewrite one material; False when it already has a MaterialX terminal."""
    material = UsdShade.Material(stage.GetPrimAtPath(path))
    if not material:
        raise RuntimeError(f'{rel(stage.GetRootLayer().realPath)}: no Material at {path}')
    if material.GetSurfaceOutput('mtlx'):
        return False
    fallback = material.ComputeSurfaceSource()[0]
    if fallback.GetShaderId() != MAPPING['fallback_node']:
        raise RuntimeError(f'{path}: surface is {fallback.GetShaderId()}; resolve by hand')
    back = {preview: openpbr for openpbr, preview in MAPPING['inputs'].items()}
    unmapped = [i.GetBaseName() for i in fallback.GetInputs() if i.GetBaseName() not in back or i.HasConnectedSource()]
    if unmapped:
        raise RuntimeError(f'{path}: {unmapped} have no mapping; resolve by hand')
    surface = UsdShade.Shader.Define(stage, f'{path}/OpenPBR')
    surface.CreateIdAttr(MAPPING['default_node'])
    for old in fallback.GetInputs():
        name = back[old.GetBaseName()]
        shared = material.CreateInput(name, old.GetTypeName())
        shared.Set(old.Get())
        old.GetAttr().Clear()
        old.ConnectToSource(shared)
        surface.CreateInput(name, old.GetTypeName()).ConnectToSource(shared)
    material.CreateSurfaceOutput('mtlx').ConnectToSource(surface.CreateOutput('out', Sdf.ValueTypeNames.Token))
    material.GetPrim().SetCustomDataByKey('cc:materialMapping', f"{MAPPING['id']}/{MAPPING['revision']}")
    material.GetPrim().SetCustomDataByKey('cc:fallbackDifference', DIFFERENCE)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--apply', action='store_true', help='Write the planned changes.')
    args = parser.parse_args()
    planned = 0
    for file, (looks, names) in MATERIALS.items():
        stage = Usd.Stage.Open(str(REPO / file), Usd.Stage.LoadNone)
        before = fallback_values(stage, looks, names)
        changed = [name for name in names if adopt(stage, f'{looks}/{name}')]
        planned += len(changed)
        print(f'{file}: {", ".join(changed) or "nothing to change"}')
        if changed and args.apply:
            write_layer(stage.GetRootLayer())
            after = fallback_values(Usd.Stage.Open(str(REPO / file), Usd.Stage.LoadNone), looks, names)
            if before != after:
                raise SystemExit(f'{file}: fallback values changed: {before} -> {after}')
    print(f'{planned} materials ' + ('written; fallback values unchanged' if args.apply else 'planned. Dry run: use --apply'))


if __name__ == '__main__':
    main()
