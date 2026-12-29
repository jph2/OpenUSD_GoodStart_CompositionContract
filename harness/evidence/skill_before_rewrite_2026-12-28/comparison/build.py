import shutil,json,struct,zlib,hashlib
from pathlib import Path
from pxr import Usd
R=Path('C:/Users/jhalu/9999_LocalRepo/OpenUSD_GoodStart_CompositionContract'); C=Path(__file__).parent
def w(p,s): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding='utf-8',newline='\n')
def png(p,rgb):
    p.parent.mkdir(parents=True,exist_ok=True)
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    p.write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',4,4,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+bytes(rgb)*4)*4))+ch(b'IEND',b''))
META='''    defaultPrim = "%s"
    metersPerUnit = 0.01
    upAxis = "Y"
'''
def t1(d):
    sizes=''.join(f'''        "{n}" {{
            float3 xformOp:scale = ({s}, {s}, {s})
            uniform token[] xformOpOrder = ["xformOp:scale"]
        }}
''' for n,s in (('Small',0.5),('Medium',1),('Large',2)))
    w(d/'010_ASS_USD/Crate.usda',f'''#usda 1.0
(
{META%'Crate'})

def Xform "Crate" (
    kind = "component"
    variants = {{
        string Size = "Medium"
    }}
    prepend variantSets = "Size"
)
{{
    def Cube "Body"
    {{
        double size = 100
        double3 xformOp:translate = (0, 50, 0)
        uniform token[] xformOpOrder = ["xformOp:translate"]
    }}
    variantSet "Size" = {{
{sizes}    }}
}}
''')
    def slot(n,rot,extra=''):
        return f'''        def Xform "Slot_{n}" (
            kind = "group"
        )
        {{
            def Xform "Crate" (
                prepend references = @../010_ASS_USD/Crate.usda@</Crate>
            )
            {{
                double3 xformOp:rotateXYZ = (0, {rot}, 0)
                double3 xformOp:scale = (1, 1, 1)
                double3 xformOp:translate = (0, 0, 0)
                uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:rotateXYZ", "xformOp:scale"]
{extra}            }}
        }}
'''
    w(d/'020_BASE_LYR/GeoLyr.usda','#usda 1.0\n(\n'+META%'World'+''')

def Xform "World" (
    kind = "assembly"
)
{
    def Scope "Crates" (
        kind = "group"
    )
    {
'''+slot('A',0)+slot('B',30)+slot('C',0,'                token visibility = "invisible"\n')+'    }\n}\n')
    w(d/'020_BASE_LYR/TransLyr.usda','#usda 1.0\n(\n'+META%'World'+')\n\nover "World"\n{\n    over "Crates"\n    {\n'+''.join(f'''        over "Slot_{n}"
        {{
            double3 xformOp:translate = ({x}, 0, 0)
            uniform token[] xformOpOrder = ["xformOp:translate"]
        }}
''' for n,x in (('A',0),('B',300),('C',600)))+'    }\n}\n')
    w(d/'050_OPINION_LYR/OpinLYR_SceneYard.usda','#usda 1.0\n(\n'+META%'World'+')\n\nover "World"\n{\n    over "Crates"\n    {\n'+''.join(f'''        over "Slot_{n}"
        {{
            over "Crate" (
                variants = {{
                    string Size = "{v}"
                }}
            )
            {{
            }}
        }}
''' for n,v in (('A','Large'),('B','Small'),('C','Large')))+'    }\n}\n')
    w(d/'SceneROOT_Yard.usda','#usda 1.0\n(\n'+META%'World'+'''    subLayers = [
        @./050_OPINION_LYR/OpinLYR_SceneYard.usda@,
        @./020_BASE_LYR/TransLyr.usda@,
        @./020_BASE_LYR/GeoLyr.usda@
    ]
)
''')
    w(d/'SceneROOT_Storage.usda','#usda 1.0\n(\n'+META%'World'+''')

def Xform "World" (
    kind = "assembly"
)
{
    def Xform "Shelf" (
        kind = "group"
    )
    {
        double3 xformOp:translate = (0, 80, 0)
        uniform token[] xformOpOrder = ["xformOp:translate"]

        def Xform "Crate" (
            prepend references = @./010_ASS_USD/Crate.usda@</Crate>
        )
        {
        }
    }
}
''')
def t2(d):
    a=d/'010_ASS_USD'
    for n,c in (('wood',(120,80,40)),('oak',(160,110,60)),('metal',(90,90,95)),('oak_normal',(128,128,255)),('sticker',(200,20,20)),('test_render',(1,2,3))): png(a/'img'/f'{n}.png',c)
    def mat(n,f,cs='sRGB',extra=''):
        return f'''    def Material "{n}"
    {{
        token outputs:surface.connect = </Looks/{n}/Surface.outputs:surface>

        def Shader "Surface"
        {{
            uniform token info:id = "UsdPreviewSurface"
            color3f inputs:diffuseColor.connect = </Looks/{n}/Tex.outputs:rgb>
            token outputs:surface
        }}

        def Shader "Tex"
        {{
            uniform token info:id = "UsdUVTexture"
            asset inputs:file = @../img/{f}.png@
            token inputs:sourceColorSpace = "{cs}"
            float3 outputs:rgb
        }}
{extra}    }}
'''
    pbr='''
        def Shader "Normal"
        {
            uniform token info:id = "UsdUVTexture"
            asset inputs:file = @../img/oak_normal.png@
            token inputs:sourceColorSpace = "raw"
            float3 outputs:rgb
        }
'''
    mdl='''
        token outputs:mdl:surface.connect = </Looks/Metal/Omni.outputs:out>

        def Shader "Omni"
        {
            uniform token info:implementationSource = "sourceAsset"
            uniform asset info:mdl:sourceAsset = @OmniPBR.mdl@
            uniform token info:mdl:sourceAsset:subIdentifier = "OmniPBR"
            asset inputs:diffuse_texture = @../img/metal.png@
            token outputs:out
        }
'''
    h='#usda 1.0\n(\n'+META%'Looks'+')\n\ndef Scope "Looks"\n{\n'
    w(a/'materials_old/BenchMats.usda',h+mat('Wood','wood')+mat('Metal','metal',extra=mdl)+'}\n')
    w(a/'materials_old/OakMats.usda',h+mat('Oak','oak',extra=pbr)+'}\n')
    w(a/'materials_old/StickerMats.usda',h+mat('Sticker','sticker')+'}\n')
    w(a/'materials_old/BenchMats_backup.usda',h+mat('Wood','wood')+'}\n')
    w(a/'Bench.usda','#usda 1.0\n(\n    customLayerData = {\n        string contact = "assets@example.test"\n        dictionary omni_layer = {\n            dictionary locked = {\n                bool "./materials_old/BenchMats.usda" = 1\n                bool "./materials_old/OakMats.usda" = 1\n            }\n        }\n    }\n'+META%'Bench'+''')

def Xform "Bench" (
    kind = "component"
    variants = {
        string Finish = "Wood"
    }
    prepend variantSets = "Finish"
)
{
    def Cube "Seat" (
        prepend apiSchemas = ["MaterialBindingAPI"]
    )
    {
        double size = 100
    }

    def Cube "Legs" (
        prepend apiSchemas = ["MaterialBindingAPI"]
    )
    {
        double size = 40
        rel material:binding = </Bench/Looks/Metal>
    }

    def Scope "Looks" (
        customData = {
            string source = "mail lib@example.test"
        }
        prepend references = @./materials_old/BenchMats.usda@</Looks>
    )
    {
    }
    variantSet "Finish" = {
        "Oak" {
            over "Seat"
            {
                rel material:binding = </Bench/Looks/Oak>
            }
            over "Looks" (
                customData = {
                    string reviewer = "oak@example.test"
                }
                prepend references = @./materials_old/OakMats.usda@</Looks>
            )
            {
            }
        }
        "Wood" {
            over "Seat"
            {
                rel material:binding = </Bench/Looks/Wood>
            }
        }
    }
}
''')
    for sc,extra in (('Park',''),('Shop','''
        def Scope "Looks" (
            prepend payload = @./010_ASS_USD/materials_old/StickerMats.usda@</Looks>
        )
        {
        }
''')):
        w(d/f'SceneROOT_{sc}.usda','#usda 1.0\n(\n'+META%'World'+f''')

def Xform "World" (
    kind = "assembly"
)
{{
    def Xform "Bench_01" (
        prepend references = @./010_ASS_USD/Bench.usda@</Bench>
    )
    {{
    }}
    def Scope "Extras" (
        kind = "group"
    )
    {{{extra}
    }}
}}
''')
def t3(d): (d/'010_ASS_USD').mkdir(parents=True)
T={1:t1,2:t2,3:t3}
# neutral folder names; order mixed so the name says nothing
runs={'k1':(1,'new'),'k2':(2,'none'),'k3':(3,'old'),'k4':(1,'none'),'k5':(2,'old'),'k6':(3,'new'),'k7':(1,'old'),'k8':(2,'new'),'k9':(3,'none')}
sk=R/'skills/openusd-composition-contract'
for k,(t,arm) in runs.items():
    d=C/k
    if d.exists(): raise SystemExit(f'{d} exists')
    T[t](d/'work')
    cr=d/'contract_repo'; (cr/'tools').mkdir(parents=True)
    shutil.copy(R/'CompositionContract.md',cr)
    for n in ('contract_check.py','asset_definition.py'): shutil.copy(R/'tools'/n,cr/'tools')
    shutil.copytree(R/'profiles',cr/'profiles')
    if arm!='none':
        shutil.copytree(sk/'references',d/'skill/references')
        shutil.copy(sk/'SKILL.md' if arm=='new' else R/'harness/evidence/skill_before_rewrite_2026-12-28/SKILL_before.md',d/'skill/SKILL.md')
for t in (1,2,3): 
    if not (C/f'orig{t}').exists(): T[t](C/f'orig{t}')
json.dump({k:list(v) for k,v in runs.items()},open(C/'runs.json','w'))
for p in C.glob('orig*/SceneROOT*.usda'):
    s=Usd.Stage.Open(str(p)); print(p.name,s.GetCompositionErrors(),[x.GetPath().pathString for x in s.Traverse()][:9])
