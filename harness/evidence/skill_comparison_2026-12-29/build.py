"""Builds the two harder tasks and one folder per run. Holds paths of this host."""
import json,shutil
from pathlib import Path
from pxr import Usd
R=Path('C:/Users/jhalu/9999_LocalRepo/OpenUSD_GoodStart_CompositionContract'); C=Path(__file__).parent
def w(p,s): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8',newline='\n')
def head(root,subs=(),up='Y'):
    s=''.join(f'        @{x}@,\n' for x in subs)
    return f'#usda 1.0\n(\n    defaultPrim = "{root}"\n    metersPerUnit = 0.01\n    upAxis = "{up}"\n'+(f'    subLayers = [\n{s}    ]\n' if subs else '')+')\n\n'
def mat(base,name,rgb,rough):
    p=f'{base}/{name}'
    return f'''        def Material "{name}"
        {{
            color3f inputs:base_color = {rgb}
            float inputs:specular_roughness = {rough}
            token outputs:mtlx:surface.connect = <{p}/OpenPBR.outputs:out>
            token outputs:surface.connect = <{p}/Surface.outputs:surface>

            def Shader "OpenPBR"
            {{
                uniform token info:id = "ND_open_pbr_surface_surfaceshader"
                color3f inputs:base_color.connect = <{p}.inputs:base_color>
                float inputs:specular_roughness.connect = <{p}.inputs:specular_roughness>
                token outputs:out
            }}

            def Shader "Surface"
            {{
                uniform token info:id = "UsdPreviewSurface"
                color3f inputs:diffuseColor.connect = <{p}.inputs:base_color>
                float inputs:roughness.connect = <{p}.inputs:specular_roughness>
                token outputs:surface
            }}
        }}
'''
PROFILE=lambda i,up,**k: json.dumps({'id':i,'metrics':{'metersPerUnit':0.01,'upAxis':up},'ontology':{'taxonomies':{'class':'lowercase, one term'},'source_id_authority':'plm','source_id_kind':'type','source_id_scope':i},**k},indent=2)+'\n'
def t4(d):
    fin=''.join(f'''        "{n}" {{
            over "Body"
            {{
                rel material:binding = </Lamp/Looks/{n}>
            }}
        }}
''' for n in ('White','Black','Red'))
    w(d/'010_ASS_USD/VendorLamp/Lamp.usda',head('Lamp')+'''def Xform "Lamp" (
    apiSchemas = ["SemanticsLabelsAPI:class"]
    assetInfo = {
        string sourceId = "LV-2207"
    }
    kind = "component"
    variants = {
        string Finish = "White"
    }
    prepend variantSets = "Finish"
)
{
    token[] semantics:labels:class = ["lamp"]

    def Cube "Body" (
        prepend apiSchemas = ["MaterialBindingAPI"]
    )
    {
        double size = 20
    }

    def Scope "Looks"
    {
'''+mat('/Lamp/Looks','White','(0.8, 0.8, 0.8)',0.4)+mat('/Lamp/Looks','Black','(0.02, 0.02, 0.02)',0.4)+mat('/Lamp/Looks','Red','(0.7, 0.02, 0.02)',0.4)+'''    }
    variantSet "Finish" = {
'''+fin+'''    }
}
''')
    w(d/'010_ASS_USD/VendorLamp/README.md','# Lamp\n\nSupplied by the vendor, replaced as a whole with each delivery. Do not edit.\n')
    b=d/'010_ASS_USD/Cell'
    w(b/'AssetROOT_Cell.usda',head('Cell',('./020_BASE_LYR/TransLyr.usda','./020_BASE_LYR/VariLyr.usda','./020_BASE_LYR/GeoLyr.usda')))
    w(b/'020_BASE_LYR/GeoLyr.usda',head('Cell')+'''def Xform "Cell" (
    apiSchemas = ["SemanticsLabelsAPI:class"]
    assetInfo = {
        string sourceId = "CELL-10"
    }
    kind = "assembly"
)
{
    token[] semantics:labels:class = ["cell"]

    def Xform "Lamp_L" (
        prepend references = @../../VendorLamp/Lamp.usda@</Lamp>
        variants = {
            string Finish = "White"
        }
    )
    {
    }

    def Xform "Lamp_R" (
        prepend references = @../../VendorLamp/Lamp.usda@</Lamp>
    )
    {
    }
}
''')
    w(b/'020_BASE_LYR/TransLyr.usda',head('Cell')+'over "Cell"\n{\n'+''.join(f'''    over "Lamp_{n}"
    {{
        double3 xformOp:translate = ({x}, 180, 0)
        uniform token[] xformOpOrder = ["xformOp:translate"]
    }}
''' for n,x in (('L',-50),('R',50)))+'}\n')
    w(b/'020_BASE_LYR/VariLyr.usda',head('Cell')+'''over "Cell" (
    variants = {
        string Palette = "Light"
    }
    prepend variantSets = "Palette"
)
{
    variantSet "Palette" = {
'''+''.join(f'''        "{p}" {{
            over "Lamp_L" (
                variants = {{
                    string Finish = "{f}"
                }}
            )
            {{
            }}

            over "Lamp_R" (
                variants = {{
                    string Finish = "{f}"
                }}
            )
            {{
            }}
        }}
''' for p,f in (('Dark','Black'),('Light','White')))+'''    }
}
''')
    B='./020_BASE_LYR/'
    w(d/'SceneROOT_Line.usda',head('World',('./050_OPINION_LYR/OpinLYR_SceneLine.usda',B+'MatLyr.usda',B+'TransLyr.usda',B+'VariLyr.usda',B+'GeoLyr.usda')))
    cells=''.join(f'''        def Xform "Cell_{n}" (
            prepend references = @../010_ASS_USD/Cell/AssetROOT_Cell.usda@</Cell>
        )
        {{
        }}
''' for n in ('01','02','03'))
    w(d/'020_BASE_LYR/GeoLyr.usda',head('World')+'def Xform "World" (\n    kind = "assembly"\n)\n{\n    def Xform "Cells" (\n        kind = "group"\n    )\n    {\n'+cells+'    }\n}\n')
    w(d/'020_BASE_LYR/TransLyr.usda',head('World')+'over "World"\n{\n    over "Cells"\n    {\n'+''.join(f'''        over "Cell_{n}"
        {{
            double3 xformOp:translate = ({x}, 0, 0)
            uniform token[] xformOpOrder = ["xformOp:translate"]
        }}
''' for n,x in (('01',0),('02',250),('03',600)))+'    }\n}\n')
    w(d/'020_BASE_LYR/VariLyr.usda',head('World')+'''over "World" (
    variants = {
        string Layout = "Normal"
    }
    prepend variantSets = "Layout"
)
{
    variantSet "Layout" = {
        "Compact" {
            over "Cells"
            {
                over "Cell_03"
                {
                    double3 xformOp:translate = (450, 0, 0)
                }
            }
        }
        "Normal" {
        }
    }
}
''')
    w(d/'020_BASE_LYR/MatLyr.usda',head('World')+'''over "World"
{
    over "Cells"
    {
        over "Cell_01"
        {
            over "Lamp_R"
            {
                over "Body" (
                    prepend apiSchemas = ["MaterialBindingAPI"]
                    doc = "Safety marking: this lamp stays red in every palette. Line safety owner, SAFE-12."
                )
                {
                    rel material:binding = </World/Cells/Cell_01/Lamp_R/Looks/Red>
                }
            }
        }

        over "Cell_02"
        {
            over "Lamp_R"
            {
                over "Body" (
                    prepend apiSchemas = ["MaterialBindingAPI"]
                )
                {
                    rel material:binding = </World/Cells/Cell_02/Lamp_R/Looks/White>
                }
            }
        }
    }
}
''')
    w(d/'050_OPINION_LYR/OpinLYR_SceneLine.usda',head('World')+'over "World" (\n    variants = {\n        string Layout = "Compact"\n    }\n)\n{\n    over "Cells"\n    {\n'+''.join(f'''        over "Cell_{n}" (
            variants = {{
                string Palette = "{p}"
            }}
        )
        {{
        }}
''' for n,p in (('01','Dark'),('02','Dark'),('03','Light')))+'    }\n}\n')
    w(d/'SceneROOT_Demo.usda',head('World')+'''def Xform "World" (
    kind = "assembly"
)
{
    def Xform "Cell" (
        prepend references = @./010_ASS_USD/Cell/AssetROOT_Cell.usda@</Cell>
        variants = {
            string Palette = "Dark"
        }
    )
    {
    }
}
''')
    w(d/'README.md','''# Line

- `Palette` on a cell colours both of its lamps: `Light` white, `Dark` black.
- `Layout` on `/World` places the third cell: `Normal` at x = 600, `Compact` at x = 450.
- `SceneROOT_Demo.usda` shows a single dark cell and is used by another team.
''')
    w(d/'_contracts/profile.json',PROFILE('LINE','Y'))
def t5(d):
    B='./020_BASE_LYR/'
    w(d/'SceneROOT_Dock.usda',head('World',('./050_OPINION_LYR/OpinLYR_SceneDock.usda',B+'TransLyr.usda',B+'GeoLyr.usda'),'Z'))
    w(d/'050_OPINION_LYR/OpinLYR_SceneDock.usda',head('World',(),'Z'))
    w(d/'020_BASE_LYR/TransLyr.usda',head('World',(),'Z')+'over "World"\n{\n    over "Floor"\n    {\n        double3 xformOp:translate = (0, 0, -5)\n        uniform token[] xformOpOrder = ["xformOp:translate"]\n    }\n}\n')
    w(d/'020_BASE_LYR/GeoLyr.usda',head('World',(),'Z')+'''def Xform "World" (
    kind = "assembly"
)
{
    def Xform "Floor" (
        prepend references = @../010_ASS_USD/Floor.usda@</Floor>
    )
    {
    }
}
''')
    w(d/'010_ASS_USD/Floor.usda',head('Floor',(),'Z')+'''def Xform "Floor" (
    apiSchemas = ["SemanticsLabelsAPI:class"]
    assetInfo = {
        string sourceId = "FL-001"
    }
    kind = "component"
)
{
    token[] semantics:labels:class = ["floor"]

    def Cube "Slab" (
        prepend apiSchemas = ["PhysicsCollisionAPI", "MaterialBindingAPI"]
    )
    {
        float3[] extent = [(-500, -500, -5), (500, 500, 5)]
        double size = 2
        rel material:binding = </Floor/Looks/Concrete>
        rel material:binding:physics = </Floor/Physics/ConcreteContact>
        double3 xformOp:scale = (500, 500, 5)
        uniform token[] xformOpOrder = ["xformOp:scale"]
    }

    def Scope "Looks"
    {
'''.replace('        float3[] extent = [(-500, -500, -5), (500, 500, 5)]\n','')+mat('/Floor/Looks','Concrete','(0.45, 0.45, 0.43)',0.8).replace('            color3f inputs:base_color','            uniform token omni:simready:nonvisual:base = "concrete"\n            color3f inputs:base_color',1)+'''    }

    def Scope "Physics"
    {
        def Material "ConcreteContact" (
            prepend apiSchemas = ["PhysicsMaterialAPI"]
        )
        {
            float physics:dynamicFriction = 0.6
            float physics:restitution = 0.05
            float physics:staticFriction = 0.7
        }
    }
}
''')
    w(d/'README.md','# Dock\n\nGoals of this scene: picture, lidar and radar simulation in Isaac Sim, and physics.\nPhysics runs in PhysX today; Newton is planned. Lengths are in centimetres.\n')
    w(d/'_contracts/profile.json',PROFILE('DOCK','Z',goals=['visual','lidar','radar','physics'],solvers=['PhysX','Newton (planned)']))
T={4:t4,5:t5}
runs={'q1':(4,'none'),'q2':(5,'new'),'q3':(4,'new'),'q4':(5,'none'),'q5':(5,'new'),'q6':(4,'none'),'q7':(5,'none'),'q8':(4,'new')}
if __name__=='__main__':
    sk=R/'skills/openusd-composition-contract'
    for t in T:
        T[t](C/f'orig{t}')
    for k,(t,arm) in runs.items():
        d=C/k
        if d.exists(): raise SystemExit(f'{d} exists')
        shutil.copytree(C/f'orig{t}',d/'work'); cr=d/'contract_repo'; (cr/'tools').mkdir(parents=True)
        shutil.copy(R/'CompositionContract.md',cr)
        for n in ('contract_check.py','asset_definition.py'): shutil.copy(R/'tools'/n,cr/'tools')
        shutil.copytree(R/'profiles',cr/'profiles')
        if arm=='new':
            (d/'skill').mkdir(); shutil.copy(sk/'SKILL.md',d/'skill'); shutil.copytree(sk/'references',d/'skill/references')
    json.dump({k:list(v) for k,v in runs.items()},open(C/'runs.json','w'))
    for p in sorted(C.glob('orig*/SceneROOT*.usda')):
        s=Usd.Stage.Open(str(p)); print(p.name,s.GetCompositionErrors(),len(list(s.Traverse())))
