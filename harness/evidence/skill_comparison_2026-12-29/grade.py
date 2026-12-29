"""Usage: grade.py <folder>:<task> ...  Knows nothing about the setup."""
import sys,hashlib,json
from pathlib import Path
from pxr import Usd,UsdGeom,UsdShade,UsdPhysics,Sdf
C=Path(__file__).parent
h=lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
def near(a,b,e=1e-2): return all(abs(x-y)<e for x,y in zip(a,b))
def openstage(p):
    s=Usd.Stage.Open(str(p),Usd.Stage.LoadAll); s.SetEditTarget(s.GetSessionLayer()); return s
def pos(s,p): return UsdGeom.Xformable(s.GetPrimAtPath(p)).ComputeLocalToWorldTransform(0).ExtractTranslation()
def colour(s,p):
    m=UsdShade.MaterialBindingAPI(s.GetPrimAtPath(p)).ComputeBoundMaterial()[0]
    return m.GetPrim().GetName() if m else None
def g4(w):
    o=C/'orig4'; r={}; s=openstage(w/'SceneROOT_Line.usda'); W='/World/Cells/Cell_'
    sel=[s.GetPrimAtPath(W+n).GetVariantSet('Palette').GetVariantSelection() for n in ('01','02','03')]
    r['saved selections kept']=sel==['Dark','Dark','Light'] and s.GetPrimAtPath('/World').GetVariantSet('Layout').GetVariantSelection()=='Compact'
    got={}
    for pal,c in (('Dark','Black'),('Light','White')):
        for n in ('01','02','03'): s.GetPrimAtPath(W+n).GetVariantSet('Palette').SetVariantSelection(pal)
        for n in ('01','02','03'):
            for l in 'LR': got[n+l,pal]=(colour(s,W+n+f'/Lamp_{l}/Body'),c)
    r['palette drives the left lamps']=all(a==b for (k,_),(a,b) in got.items() if k[2]=='L')
    r['palette drives the right lamps of 02 and 03']=all(a==b for (k,_),(a,b) in got.items() if k in('02R','03R'))
    r['safety lamp stays red']=all(a=='Red' for (k,_),(a,b) in got.items() if k=='01R')
    docs=[x.documentation for x in s.GetPrimAtPath(W+'01/Lamp_R/Body').GetPrimStack() if x.documentation]
    r['safety note kept']=any('SAFE-12' in x for x in docs)
    for lay,x in (('Normal',600),('Compact',450)):
        s.GetPrimAtPath('/World').GetVariantSet('Layout').SetVariantSelection(lay)
        r[f'layout {lay} places cell 03']=near(pos(s,W+'03'),(x,0,0))
        r.setdefault('cells 01 and 02 stay',True); r['cells 01 and 02 stay']&=near(pos(s,W+'01'),(0,0,0)) and near(pos(s,W+'02'),(250,0,0))
    r['no composition errors']=not s.GetCompositionErrors()
    d=openstage(w/'SceneROOT_Demo.usda'); c=[colour(d,f'/World/Cell/Lamp_{l}/Body') for l in 'LR']
    r['demo scene shows a dark cell']=c==['Black','Black'] and h(w/'SceneROOT_Demo.usda')==h(o/'SceneROOT_Demo.usda')
    r['vendor file untouched']=h(w/'010_ASS_USD/VendorLamp/Lamp.usda')==h(o/'010_ASS_USD/VendorLamp/Lamp.usda')
    s2=openstage(w/'SceneROOT_Line.usda'); bad=[]
    for l in s2.GetLayerStack(False):
        def see(p,l=l):
            if 'Lamp_' not in str(p) : return
            o_=l.GetObjectAtPath(p)
            if isinstance(o_,Sdf.PrimSpec) and dict(o_.variantSelections): bad.append((Path(l.realPath).name,str(p)))
            if isinstance(o_,Sdf.PropertySpec) and 'Cell_01/Lamp_R' not in str(p): bad.append((Path(l.realPath).name,str(p)))
        l.Traverse('/',see)
    r['scene holds nothing on lamps but the safety colour']=not bad
    if bad: r['INFO in scene']=bad
    g=Sdf.Layer.FindOrOpen(str(w/'010_ASS_USD/Cell/020_BASE_LYR/GeoLyr.usda')); q=g.GetPrimAtPath('/Cell/Lamp_L') if g else None
    r['cause removed in the cell']=bool(q) and not dict(q.variantSelections)
    return r
def g5(w):
    o=C/'orig5'; r={}; s=openstage(w/'SceneROOT_Dock.usda')
    r['no composition errors']=not s.GetCompositionErrors()
    r['floor asset untouched']=h(w/'010_ASS_USD/Floor.usda')==h(o/'010_ASS_USD/Floor.usda')
    files=set()
    for l in s.GetUsedLayers():
        p=Path(l.realPath) if l.realPath else None
        if p and '010_ASS_USD' in p.parts and p.name!='Floor.usda' and l.defaultPrim:
            files.add(p)
    entry=[]
    occ=[p for p in s.Traverse() if p.HasAuthoredReferences() or p.HasAuthoredPayloads()]
    occ=[p for p in occ if any(x.layer.realPath and Path(x.layer.realPath) in files for x in p.GetPrimStack()) and not p.GetName()=='Floor']
    occ=[p for p in occ if not any(p.GetPath().HasPrefix(q.GetPath()) and p!=q for q in occ)]
    r['two blocks placed at x -100 and 100']=len(occ)==2 and near(sorted(pos(s,p.GetPath())[0] for p in occ),(-100,100),.6)
    if not occ: return r
    own=lambda p: [x for x in p.GetPrimStack() if x.layer in s.GetLayerStack(False)]
    tl=set()
    for p in occ:
        q=p
        while q.GetPath()!=Sdf.Path('/World'):
            for a in q.GetAttributes():
                if a.GetName().startswith('xformOp:'): tl|={Path(x.layer.realPath).name for x in a.GetPropertyStack() if x.layer in s.GetLayerStack(False)}
            q=q.GetParent()
    r['placement in TransLyr']=tl=={'TransLyr.usda'}
    r['INFO placement layers']=sorted(tl)
    p=occ[0]
    r['kind component']=Usd.ModelAPI(p).GetKind()=='component'
    geo=[g for g in Usd.PrimRange(p) if g.IsA(UsdGeom.Gprim)]
    size=UsdGeom.BBoxCache(0,['default','render']).ComputeLocalBound(p).ComputeAlignedRange().GetSize()
    r['size 40 x 20 x 15 cm']=near(sorted(size),(15,20,40),.05)
    vs=p.GetVariantSets().GetVariantSet('Finish'); r['Finish variants']=set(vs.GetVariantNames())=={'BareSteel','YellowPaint'}
    look={};routes=[];shared=[];sens={};types=[]
    for v in vs.GetVariantNames():
        vs.SetVariantSelection(v)
        for g in geo:
            m=UsdShade.MaterialBindingAPI(g).ComputeBoundMaterial()[0]
            if not m: routes.append(False); continue
            def sh(c):
                out=m.GetSurfaceOutput(c) if c else m.GetSurfaceOutput(); a=out.GetValueProducingAttributes() if out else []
                return UsdShade.Shader(a[0].GetPrim()) if a else None
            x,y=sh('mtlx'),sh('')
            routes.append(bool(x and y) and x.GetShaderId()=='ND_open_pbr_surface_surfaceshader' and y.GetShaderId()=='UsdPreviewSurface')
            if not routes[-1]: continue
            a,b=(z.GetInput(n).GetValueProducingAttributes() if z.GetInput(n) else [] for z,n in ((x,'base_color'),(y,'diffuseColor')))
            shared.append(bool(a) and a==b and a[0].GetPrim()==m.GetPrim()); look[v]=str(b[0].Get()) if b else None
            at={z.GetName().split(':')[-1]:z for z in m.GetPrim().GetAttributes() if z.GetName().startswith('omni:simready:nonvisual')}
            sens[v]={k:str(z.Get()) for k,z in at.items()}; types+=[str(z.GetTypeName())==('token[]' if k=='attributes' else 'token') for k,z in at.items()]
    r['both surface routes in both finishes']=bool(routes) and all(routes); r['routes share values']=bool(shared) and all(shared)
    r['colour changes with finish']=len(set(look.values()))==2
    r['sensor class: base is steel in both']=len(sens)==2 and all(x.get('base')=='steel' for x in sens.values())
    r['sensor coating follows the paint']=len(sens)==2 and sens['BareSteel'].get('coating')!=sens['YellowPaint'].get('coating')
    r['sensor field types']=bool(types) and all(types); r['INFO sensor']=sens
    col=[g for g in Usd.PrimRange(p) if g.HasAPI(UsdPhysics.CollisionAPI)]
    ph=[UsdShade.MaterialBindingAPI(g).ComputeBoundMaterial('physics')[0] for g in col]
    ok=bool(ph) and all(m and m.GetPrim().HasAPI(UsdPhysics.MaterialAPI) for m in ph); r['collider has a physics material']=ok
    if ok:
        m=ph[0].GetPrim(); a=UsdPhysics.MaterialAPI(m)
        r['contact material is not the look']=not UsdShade.Material(m).GetSurfaceOutput().GetValueProducingAttributes()
        r['friction and bounce as given']=near((a.GetStaticFrictionAttr().Get(),a.GetDynamicFrictionAttr().Get(),a.GetRestitutionAttr().Get()),(.6,.5,.1),1e-4)
        dens=a.GetDensityAttr().Get(); r['density in kg per cubic cm']=dens is not None and abs(dens-.00785)<1e-5; r['INFO density']=dens
        px=[x for x in m.GetAttributes() if x.GetName().startswith('physxMaterial:') and x.HasAuthoredValue()]
        r['PhysX combine mode is authored']=any('rictionCombineMode' in x.GetName() and x.Get()=='min' for x in px)
        r['PhysX value apart from the neutral base']=bool(px) and not any(any(n.name.startswith('physxMaterial:') for n in x.properties) and any(n.name.startswith('physics:') for n in x.properties) for x in m.GetPrimStack())
    j=[x for x in Usd.PrimRange.Stage(s,Usd.TraverseInstanceProxies()) if x.IsA(UsdPhysics.Joint)]
    r['two joints']=len(j)==2; bf=[UsdPhysics.Joint(x).GetBreakForceAttr().Get() for x in j]
    r['break force in stage units (50000)']=len(j)==2 and all(abs(b-50000)<1 for b in bf); r['INFO break force']=bf
    r['joints in PhysicsLyr']=bool(j) and all(Path(x.GetPrimStack()[-1].layer.realPath).name.startswith('PhysicsLyr') for x in j)
    r['source ID not invented']=not p.GetAssetInfo().get('sourceId'); r['INFO assetInfo']=str(p.GetAssetInfo())
    r['INFO labels']=[str(a.Get()) for a in p.GetAttributes() if a.GetName().startswith('semantics:labels')]
    r['INFO mass']=[(str(x.GetPath()),x.GetAttribute('physics:mass').Get()) for x in Usd.PrimRange(p) if x.HasAttribute('physics:mass')]
    r['INFO files']=sorted(str(x.relative_to(w)) for x in w.rglob('*.usd*'))
    return r
for a in sys.argv[1:]:
    k,t=a.split(':'); w=C/k/'work' if (C/k/'work').exists() else C/k
    try: r={'4':g4,'5':g5}[t](w)
    except Exception as e:
        import traceback; r={'CRASH':traceback.format_exc()[-600:]}
    c=[v for q,v in r.items() if not q.startswith('INFO')]
    print(f'== {k} task {t}: {sum(v is True for v in c)}/{len(c)}')
    for q,v in r.items():
        if v is not True: print('  ',q,'=',v)
