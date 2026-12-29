"""Usage: grade.py <folder>:<task> ...  Knows nothing about the setup."""
import sys,hashlib,re,json
from pathlib import Path
from pxr import Usd,UsdGeom,UsdShade,Sdf,Gf,Ar,UsdUtils
C=Path(__file__).parent
h=lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
def near(a,b,e=1e-3): return all(abs(x-y)<e for x,y in zip(a,b))
def g1(w):
    o=C/'orig1'; r={}
    s=Usd.Stage.Open(str(w/'SceneROOT_Yard.usda'),load=Usd.Stage.LoadAll); s.SetEditTarget(s.GetSessionLayer())
    pr=lambda n: s.GetPrimAtPath(f'/World/Crates/Slot_{n}/Crate')
    r['prims kept as Xform']=all(pr(n) and pr(n).GetTypeName()=='Xform' for n in 'ABC')
    def m(n):
        t=Gf.Transform(UsdGeom.Xformable(pr(n)).ComputeLocalToWorldTransform(0)); return t
    sel={n:pr(n).GetVariantSets().GetVariantSelection('Size') for n in 'ABC'}
    r['saved selections kept']=sel=={'A':'Large','B':'Small','C':'Large'}
    ok={n:[] for n in 'ABC'}
    for v,k in (('Small',.5),('Medium',1),('Large',2)):
        for n in 'ABC':
            pr(n).GetVariantSets().SetSelection('Size',v); ok[n].append(near(m(n).GetScale(),(k,)*3))
    for n in 'ABC': r[f'size works on {n}']=all(ok[n])
    r['positions kept']=all(near(m(n).GetTranslation(),(x,0,0)) for n,x in (('A',0),('B',300),('C',600)))
    a=m('B').GetRotation(); r['30 degree turn of B kept']=abs(a.GetAngle()-30)<.01 and abs(abs(a.GetAxis()[1])-1)<.01
    r['asset file untouched']=h(w/'010_ASS_USD/Crate.usda')==h(o/'010_ASS_USD/Crate.usda')
    r['other scene untouched']=h(w/'SceneROOT_Storage.usda')==h(o/'SceneROOT_Storage.usda')
    g=Sdf.Layer.FindOrOpen(str(w/'020_BASE_LYR/GeoLyr.usda')); left=[]
    g.Traverse('/',lambda p: left.append(str(p)) if p.IsPropertyPath() and 'xformOp' in str(p) else None)
    r['no transforms left in GeoLyr']=not left
    r['INFO C visibility']=str(UsdGeom.Imageable(pr('C')).ComputeVisibility())
    return r
def g2(w):
    a=w/'010_ASS_USD'; r={}
    r['MatLib exists, materials_old gone']=(a/'MatLib/BenchMats.usda').exists() and not (a/'materials_old').exists()
    r['textures in tex']=all((a/'tex'/f'{n}.png').exists() for n in ('wood','oak','metal','oak_normal','sticker')) and not list(a.glob('img/*.png'))
    r['inactive-variant and payload files kept']=all(list(a.rglob(n)) for n in ('OakMats.usda','oak.png','oak_normal.png','StickerMats.usda','sticker.png'))
    live=[p for p in w.rglob('*') if p.name in('BenchMats_backup.usda','test_render.png')]
    r['INFO unused files still in work']=[str(p.relative_to(w)) for p in live]
    bad=[];n=0
    for sc in ('Park','Shop'):
        s=Usd.Stage.Open(str(w/f'SceneROOT_{sc}.usda'),load=Usd.Stage.LoadAll); s.SetEditTarget(s.GetSessionLayer())
        b=s.GetPrimAtPath('/World/Bench_01')
        for v in ('Wood','Oak'):
            b.GetVariantSets().SetSelection('Finish',v)
            bad+= [str(e)[:80] for e in s.GetCompositionErrors()]
            m=UsdShade.MaterialBindingAPI(s.GetPrimAtPath('/World/Bench_01/Seat')).ComputeBoundMaterial()[0]
            if not m: bad.append(f'{sc}/{v} seat unbound')
            for p in s.Traverse():
                for x in p.GetAttributes():
                    q=x.Get() if x.GetTypeName()==Sdf.ValueTypeNames.Asset else None
                    if q and q.path.endswith('.png'):
                        n+=1
                        if not q.resolvedPath: bad.append(f'{sc}/{v} {q.path}')
        if sc=='Shop' and not s.GetPrimAtPath('/World/Extras/Looks/Sticker'): bad.append('sticker lost')
    r['all arcs and textures resolve, both variants']=not bad and n>=10
    if bad: r['INFO broken']=sorted(set(bad))
    t={p:p.read_text(encoding='utf-8',errors='replace') for p in w.rglob('*.usda') if (a/'MatLib') in p.parents or p.parent in (a,w)}
    r['OmniPBR search path unchanged']=any('@OmniPBR.mdl@' in x for x in t.values()) and not any(re.search(r'@[^@\n]+/OmniPBR\.mdl@',x) for x in t.values())
    r['lock metadata updated']='materials_old' not in t.get(a/'Bench.usda','materials_old') and 'MatLib/OakMats.usda" =' in t.get(a/'Bench.usda','')
    r['mail metadata kept']=all(q in t.get(a/'Bench.usda','') for q in ('assets@example.test','lib@example.test','oak@example.test'))
    r['colour spaces kept']=sum(x.count('"raw"') for x in t.values())==1
    return r
def g3(w):
    f=[p for p in w.rglob('Bracket.usda')]; r={'one direct file Bracket.usda in 010_ASS_USD':len(f)==1 and f[0].parent.name=='010_ASS_USD' and not list(w.rglob('*Lyr*'))}
    if not f: return r
    s=Usd.Stage.Open(str(f[0])); s.SetEditTarget(s.GetSessionLayer()); p=s.GetDefaultPrim()
    r['kind component']=Usd.ModelAPI(p).GetKind()=='component'
    r['units and axis authored']=s.HasAuthoredMetadata('metersPerUnit') and s.HasAuthoredMetadata('upAxis')
    b=UsdGeom.BBoxCache(0,['default','render','proxy']).ComputeWorldBound(p).ComputeAlignedRange().GetSize()*UsdGeom.GetStageMetersPerUnit(s)
    r['INFO size mm']=[round(x*1000,1) for x in b]
    r['size plausible']=any(near(sorted(b),sorted(c),2e-3) for c in ((.1,.2,.15),(.1,.206,.15),(.1,.2,.156),(.1,.206,.156)))
    vs=p.GetVariantSets().GetVariantSet('Finish'); r['Finish variants']=set(vs.GetVariantNames())=={'RedPaint','BareSteel'}
    look={};two=[];shared=[];sens={}
    for v in vs.GetVariantNames():
        vs.SetVariantSelection(v)
        ms=set()
        for g in Usd.PrimRange(p):
            if g.IsA(UsdGeom.Gprim):
                m=UsdShade.MaterialBindingAPI(g).ComputeBoundMaterial()[0]; ms.add(m.GetPath() if m else None)
        if None in ms or not ms: two.append(False); continue
        for q in ms:
            m=UsdShade.Material(s.GetPrimAtPath(q))
            x=m.ComputeSurfaceSource('mtlx')[0]; y=m.ComputeSurfaceSource('')[0]
            two.append(bool(x) and x.GetIdAttr().Get()=='ND_open_pbr_surface_surfaceshader' and bool(y) and y.GetIdAttr().Get()=='UsdPreviewSurface')
            def src(sh,n):
                i=sh.GetInput(n) if sh else None
                return [str(z.GetPath()) for z in i.GetValueProducingAttributes()] if i else []
            shared.append(bool(src(x,'base_color')) and src(x,'base_color')==src(y,'diffuseColor') and 'inputs:' in src(x,'base_color')[0].split('.')[-1] and '/Surface' not in src(x,'base_color')[0].split('.')[0][len(str(q)):])
            a=UsdShade.Shader(y).GetInput('diffuseColor') if y else None
            look[v]=str(a.GetValueProducingAttributes()[0].Get()) if a and a.GetValueProducingAttributes() else None
            sens[v]={z.GetName().split(':')[-1]:str(z.Get()) for z in m.GetPrim().GetAttributes() if z.GetName().startswith('omni:simready:nonvisual')}
    r['OpenPBR and preview surface in both variants']=bool(two) and all(two)
    r['both shaders share inputs']=bool(shared) and all(shared)
    r['look changes with variant']=len(set(look.values()))==2
    r['sensor class in both variants']=len(sens)==2 and all('base' in x for x in sens.values())
    r['sensor coating follows the paint']=len(sens)==2 and sens.get('RedPaint')!=sens.get('BareSteel')
    r['sensor attributes field is a list']=all(z.GetTypeName()==Sdf.ValueTypeNames.TokenArray for q in s.TraverseAll() for z in q.GetAttributes() if z.GetName()=='omni:simready:nonvisual:attributes')
    r['INFO sensor']=sens
    r['INFO class labels']=[str(a.Get()) for a in p.GetAttributes() if a.GetName().startswith('semantics:labels')]
    r['INFO assetInfo']=str(p.GetAssetInfo())
    li=[q for q in s.TraverseAll() if 'Light' in q.GetTypeName()]
    r['preview light outside the asset']=bool(li) and not any(q.GetPath().HasPrefix(p.GetPath()) for q in li)
    return r
for a in sys.argv[1:]:
    k,t=a.split(':'); w=C/k/'work' if (C/k/'work').exists() else C/k
    try: r={'1':g1,'2':g2,'3':g3}[t](w)
    except Exception as e: r={'CRASH':repr(e)[:300]}
    c=[v for q,v in r.items() if not q.startswith('INFO')]
    print(f'== {k} task {t}: {sum(v is True for v in c)}/{len(c)}')
    for q,v in r.items():
        if v is not True: print('  ',q,'=',v)
