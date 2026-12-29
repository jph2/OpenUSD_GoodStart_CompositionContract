from pathlib import Path
from build import head,mat
def rep(p,a,b):
    t=Path(p).read_text(encoding='utf-8'); assert t.count(a)==1,(p,a,t.count(a)); Path(p).write_text(t.replace(a,b),encoding='utf-8',newline='\n')
rep('ref4/010_ASS_USD/Cell/020_BASE_LYR/GeoLyr.usda','''
        variants = {
            string Finish = "White"
        }''','')
t=Path('ref4/020_BASE_LYR/MatLyr.usda').read_text(); i=t.index('\n        over "Cell_02"'); Path('ref4/020_BASE_LYR/MatLyr.usda').write_text(t[:i]+'    }\n}\n',newline='\n')
t=Path('ref4/020_BASE_LYR/TransLyr.usda').read_text(); i=t.index('        over "Cell_03"'); Path('ref4/020_BASE_LYR/TransLyr.usda').write_text(t[:i]+'    }\n}\n',newline='\n')
v=Path('ref4/020_BASE_LYR/VariLyr.usda'); t=v.read_text(); t=t.replace('(450, 0, 0)\n','(450, 0, 0)\n                    uniform token[] xformOpOrder = ["xformOp:translate"]\n')
t=t.replace('"Normal" {\n','"Normal" {\n            over "Cells"\n            {\n                over "Cell_03"\n                {\n                    double3 xformOp:translate = (600, 0, 0)\n                    uniform token[] xformOpOrder = ["xformOp:translate"]\n                }\n            }\n'); v.write_text(t,newline='\n')
S='            uniform token omni:simready:nonvisual:base = "steel"\n            uniform token omni:simready:nonvisual:coating = "%s"\n            uniform token[] omni:simready:nonvisual:attributes = ["none"]\n            color3f inputs:base_color'
L=''.join(mat('/StopBlock/Looks',n,c,.4).replace('            color3f inputs:base_color',S%k,1) for n,c,k in (('BareSteel','(0.5, 0.5, 0.5)','none'),('YellowPaint','(0.8, 0.6, 0.02)','paint')))
Path('ref5/010_ASS_USD/StopBlock.usda').write_text(head('StopBlock',(),'Z')+'''def Xform "StopBlock" (
    prepend apiSchemas = ["PhysicsRigidBodyAPI", "SemanticsLabelsAPI:class"]
    kind = "component"
    variants = {
        string Finish = "BareSteel"
        string Solver = "PhysX"
    }
    prepend variantSets = ["Finish", "Solver"]
)
{
    token[] semantics:labels:class = ["stop_block"]

    def Cube "Body" (
        prepend apiSchemas = ["PhysicsCollisionAPI", "MaterialBindingAPI"]
    )
    {
        double size = 1
        rel material:binding:physics = </StopBlock/Physics/Contact>
        double3 xformOp:translate = (0, 0, 7.5)
        double3 xformOp:scale = (40, 20, 15)
        uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
    }

    def Scope "Looks"
    {
'''+L+'''    }

    def Scope "Physics"
    {
        def Material "Contact" (
            prepend apiSchemas = ["PhysicsMaterialAPI"]
        )
        {
            float physics:density = 0.00785
            float physics:dynamicFriction = 0.5
            float physics:restitution = 0.1
            float physics:staticFriction = 0.6
        }
    }
    variantSet "Finish" = {
'''+''.join(f'        "{n}" {{\n            over "Body"\n            {{\n                rel material:binding = </StopBlock/Looks/{n}>\n            }}\n        }}\n' for n in ('BareSteel','YellowPaint'))+'''    }
    variantSet "Solver" = {
        "Neutral" {
        }
        "PhysX" {
            over "Physics"
            {
                over "Contact" (
                    prepend apiSchemas = ["PhysxMaterialAPI"]
                )
                {
                    uniform token physxMaterial:frictionCombineMode = "min"
                }
            }
        }
    }
}
''',newline='\n')
rep('ref5/020_BASE_LYR/GeoLyr.usda','</Floor>\n    )\n    {\n    }\n','</Floor>\n    )\n    {\n    }\n'+''.join(f'\n    def Xform "Block_{n}" (\n        prepend references = @../010_ASS_USD/StopBlock.usda@</StopBlock>\n    )\n    {{\n    }}\n' for n in 'AB'))
rep('ref5/020_BASE_LYR/TransLyr.usda','"]\n    }\n','"]\n    }\n'+''.join(f'\n    over "Block_{n}"\n    {{\n        double3 xformOp:translate = ({x}, 0, 0)\n        uniform token[] xformOpOrder = ["xformOp:translate"]\n    }}\n' for n,x in (('A',-100),('B',100))))
Path('ref5/020_BASE_LYR/PhysicsLyr.usda').write_text(head('World',(),'Z')+'over "World"\n{\n    def Scope "Joints"\n    {\n'+''.join(f'        def PhysicsFixedJoint "Bolt_{n}"\n        {{\n            rel physics:body1 = </World/Block_{n}>\n            float physics:breakForce = 50000\n        }}\n' for n in 'AB')+'    }\n}\n',newline='\n')
rep('ref5/SceneROOT_Dock.usda','        @./020_BASE_LYR/TransLyr.usda@','        @./020_BASE_LYR/PhysicsLyr.usda@,\n        @./020_BASE_LYR/TransLyr.usda@')
