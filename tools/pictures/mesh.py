"""Blocks -> Blender mesh, block materials, fog."""
import numpy as np,re,bpy
from colors import *
# box list per state, in block coords x0,y0,z0,x1,y1,z1 (y up)
CROSS=re.compile('short_grass|^fern|tulip$|azure|allium|oxeye|poppy|dandelion|cornflower|orchid|lily_of|wheat|carrots|potatoes|beetroots|_stem\\[age|pumpkin_stem|sweet_berry|sugar_cane|cobweb')
SKIP=re.compile('^light\\[|^light$|pressure_plate|button|ladder|tripwire')
def P(s):return dict(p.split('=') for p in s[s.index('[')+1:-1].split(',')) if '[' in s else {}
F={'north':(0,0,1,.5),'south':(0,.5,1,1),'west':(0,0,.5,1),'east':(.5,0,1,1)}
def shape(s):
    n=s.split('[')[0];p=P(s)
    if SKIP.search(s):return 'skip',None
    if n=='water':return 'water',None
    if n=='cobweb':
        b=[(0,.47,.47,1,.53,.53),(.47,0,.47,.53,1,.53),(.47,.47,0,.53,.53,1)]
        for r in(.2,.36):
            for a in(.5-r,.5+r):b+=[(.5-r,.48,a-.02,.5+r,.52,a+.02),(a-.02,.48,.5-r,a+.02,.52,.5+r),(.5-r,a-.02,.48,.5+r,a+.02,.52)]
        return 'box',b
    if n in('fire','soul_fire'):return 'box',[(.12,0,.14,.32,.85,.34),(.4,0,.36,.62,1.3,.6),(.68,0,.18,.88,.75,.4),(.2,0,.66,.42,.65,.88),(.62,0,.64,.86,1.0,.86)]
    if n=='iron_bars':return 'box',[(.43,0,.43,.57,1,.57)]
    if n.endswith('_fence'):return 'box',[(.375,0,.375,.625,1,.625)]
    if n.endswith('_wall'):return 'box',[(.25,0,.25,.75,1,.75)]
    if CROSS.search(s):return 'plant',None
    if n.endswith('_slab') and p.get('type')!='double':
        return 'box',[(0,.5,0,1,1,1) if p.get('type')=='top' else (0,0,0,1,.5,1)]
    if n.endswith('_stairs'):
        t=p.get('half')=='top';f=F[p.get('facing','north')];b=(0,.5,0,1,1,1) if t else (0,0,0,1,.5,1);y=(0,.5) if t else (.5,1)
        sh=p.get('shape','straight');x0,z0,x1,z1=f
        if sh.startswith('outer'):
            L={'north':'west','west':'south','south':'east','east':'north'};R={v:k for k,v in L.items()}
            g=F[(L if 'left' in sh else R)[p['facing']]];x0,z0,x1,z1=max(x0,g[0]),max(z0,g[1]),min(x1,g[2]),min(z1,g[3])
        return 'box',[b,(x0,y[0],z0,x1,y[1],z1)]
    if 'carpet' in n:return 'box',[(0,0,0,1,.07,1)]
    if n=='lily_pad':return 'box',[(.08,0,.08,.92,.04,.92)]
    if n.endswith('_trapdoor'):
        if p.get('open')=='true':
            return 'box',[dict(north=(0,0,.82,1,1,1),south=(0,0,0,1,1,.18),west=(.82,0,0,1,1,1),east=(0,0,0,.18,1,1))[p.get('facing','north')]]
        return 'box',[(0,.82,0,1,1,1) if p.get('half')=='top' else (0,0,0,1,.18,1)]
    if n.endswith('_door'):return 'box',[dict(north=(0,0,.82,1,1,1),south=(0,0,0,1,1,.18),west=(.82,0,0,1,1,1),east=(0,0,0,.18,1,1))[p.get('facing','north')]]
    if n.endswith('_wall') :return 'conn',.25
    if n.endswith('_fence') or n=='iron_bars':return 'conn',.14 if 'fence' in n else .06
    if n.endswith('_pane'):return 'pane',None
    if 'lantern' in n and n!='sea_lantern':
        y=.35 if p.get('hanging')=='true' else 0;return 'box',[(.3,y,.3,.7,y+.5,.7)]
    if n in('end_rod','lightning_rod','iron_chain','candle') :
        a=p.get('facing','up') if 'rod' in n else dict(x='east',z='north').get(p.get('axis'),'up')
        w=.1 if n!='iron_chain' else .06
        if n=='candle':return 'box',[(.4,0,.4,.6,.5,.6)]
        return 'box',[(0,.5-w,.5-w,1,.5+w,.5+w) if a in('east','west') else (.5-w,.5-w,0,.5+w,.5+w,1) if a in('north','south') else (.5-w,0,.5-w,.5+w,1,.5+w)]
    if n.startswith('potted') or n=='flower_pot':return 'box',[(.32,0,.32,.68,.38,.68)]
    if n.endswith('_bed'):return 'box',[(0,.15,0,1,.56,1)]
    if 'banner' in n:return 'box',[dict(north=(.1,-.8,.9,.9,.9,1),south=(.1,-.8,0,.9,.9,.1),west=(.9,-.8,.1,1,.9,.9),east=(0,-.8,.1,.1,.9,.9))[p.get('facing','north')]]
    if n=='decorated_pot':return 'box',[(.08,0,.08,.92,.9,.92),(.3,.9,.3,.7,1.15,.7)]
    if n in('azalea','flowering_azalea'):return 'box',[(0,.45,0,1,1,1),(.42,0,.42,.58,.45,.58)]
    if n in('anvil','lectern','brewing_stand','bell','cake','campfire'):return 'box',[(.12,0,.12,.88,.6,.88)]
    if n in('dirt_path','farmland'):return 'box',[(0,0,0,1,.94,1)]
    if n.endswith('glass'):return 'glass',None
    return 'full',None
DIR=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)] # x,y,z (mc)
# corner idx per dir (ccw seen from outside in blender space X=x,Y=-z,Z=y)
def corners(b,d):
    x0,y0,z0,x1,y1,z1=[b[:,i] for i in range(6)]
    q={0:[(x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1)],1:[(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],2:[(x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0)],3:[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],4:[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],5:[(x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0)]}[d]
    return np.stack([np.stack([p[0],-p[2],p[1]],-1) for p in q],1)
class Out:
    def __init__(s):s.v=[];s.c=[];s.m=[]
    def add(s,b,dirs,c,m):
        for d in dirs:s.v.append(corners(b,d).astype(np.float32));s.c.append(c.astype(np.float32));s.m.append(m.astype(np.float32))
    def mesh(s,name,mat):
        v=np.concatenate(s.v).reshape(-1,3);c=np.concatenate(s.c);m=np.concatenate(s.m);n=len(c)
        me=bpy.data.meshes.new(name);me.vertices.add(n*4);me.vertices.foreach_set('co',v.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',np.arange(n*4,dtype=np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*4,4,dtype=np.int32))
        a=me.attributes.new('Col','FLOAT_COLOR','FACE');a.data.foreach_set('color',np.c_[c,np.ones(n,np.float32)].ravel())
        a=me.attributes.new('Mat','FLOAT_VECTOR','FACE');a.data.foreach_set('vector',m.ravel())
        me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(mat);print(name,n,flush=True);return o
def matv(n):
    em=LIT.get(n,0);k=0
    if re.search('gold_block|raw_gold|light_weighted',n):k=1
    elif re.search('polished|quartz|glazed|smooth_stone|prismarine|copper|deepslate_tile|obsidian|_ice|amethyst|iron_block|netherite|emerald|diamond|redstone_block|concrete|purpur',n):k=2
    elif re.search('leaves|moss|azalea',n):k=3
    pat=1 if 'plank' in n else 2 if re.search('brick|_tile',n) else 0
    return em,k,pat
def city(A,names,x0,x1,z0,z1,Y0,mats,mask=None,pre=False):
    """A[y,z,x]; region in world coords"""
    R=A if pre else np.array(A[:,z0+800:z1+800,x0+800:x1+800]);H=R.shape[0]
    if mask is not None:R[:,~mask]=0
    sh=[('skip',None)]+[shape(s) for s in names[1:]];kind=np.array([k for k,_ in sh])
    cols=np.array([(0,0,0)]+[col(s.split('[')[0]) for s in names[1:]],np.float32);mv=np.array([(0,0,0)]+[matv(s.split('[')[0]) for s in names[1:]],np.float32)
    K=lambda k:np.isin(R,np.flatnonzero(kind==k))
    full=K('full');glass=K('glass');water=K('water')
    pad=lambda M,v:np.pad(M,1,constant_values=v)
    fp=pad(full,True);fp[-1]=False;gp=pad(glass,False);wp=pad(water,True);wp[-1]=False
    O,G,Wt=Out(),Out(),Out();rng=np.random.default_rng(4)
    top=np.array(lincol('8a6238'),np.float32)
    def nb(M,d):
        dx,dy,dz=DIR[d];return M[1+dy:1+dy+H,1+dz:1+dz+R.shape[1],1+dx:1+dx+R.shape[2]]
    def pos(ix):return np.c_[ix[2]+x0,ix[0]+Y0,ix[1]+z0].astype(np.float32)
    jit=lambda n:(1+rng.normal(0,.045,(n,1))).clip(.85,1.15)
    gi=[i for i,s in enumerate(names) if s.startswith('grass_block')]
    for d in range(6):
        ix=np.nonzero(full&~nb(fp,d))
        if len(ix[0]):
            p=pos(ix);t=R[ix];c=cols[t]*jit(len(t))
            if d not in(2,):c[np.isin(t,gi)]=top
            O.add(np.c_[p,p+1],[d],c,mv[t])
        ix=np.nonzero(glass&~nb(gp,d)&~nb(fp,d))
        if len(ix[0]):p=pos(ix);t=R[ix];G.add(np.c_[p,p+1],[d],cols[t],mv[t])
        ix=np.nonzero(water&~nb(wp,d)&~nb(fp,d))
        if len(ix[0]) and d==2:
            p=pos(ix);b=np.c_[p,p+1];b[:,4]-=.12;Wt.add(b,[d],cols[R[ix]],mv[R[ix]])
    occ=np.pad(R>0,1)
    sol=np.pad(full|glass|K('conn')|K('pane'),1)
    ids=np.unique(R)
    for i in ids:
        k,a=sh[i]
        if k in('box','conn','pane','plant'):
            ix=np.nonzero(R==i);p=pos(ix);n=len(p);c=np.repeat(cols[i][None],n,0)*jit(n);m=np.repeat(mv[i][None],n,0);T=G if k=='pane' else O
            def put(b,c=c,sel=None):
                b=np.asarray(b,np.float32);bb=np.c_[p+b[:3],p+b[3:]];cc,mm=c,m
                if sel is not None:bb,cc,mm=bb[sel],cc[sel],mm[sel]
                if len(bb):T.add(bb,[0,1,2,3,4,5],cc,mm)
            if k=='box':
                for b in a:put(b)
                if names[i].startswith('potted'):put((.38,.38,.38,.62,.95,.62),np.repeat(np.array(lincol('5a9838'),np.float32)[None],n,0))
            elif k in('conn','pane'):
                w=a if k=='conn' else .07;h=1 if 'fence' in names[i] or w<.2 else .95
                put((.5-w,0,.5-w,.5+w,1,.5+w))
                for d,b in((0,(.5+w,0,.5-w*.7,1,h,.5+w*.7)),(1,(0,0,.5-w*.7,.5-w,h,.5+w*.7)),(4,(.5-w*.7,0,.5+w,.5+w*.7,h,1)),(5,(.5-w*.7,0,0,.5+w*.7,h,.5-w))):
                    s=nb(sol,d)[ix]&False
                    if 'fence' in names[i]:
                        for y in(.35,.72):bb=list(b);bb[1],bb[4]=y,y+.18;put(bb,sel=s)
                    else:put(b,sel=s)
            else:
                nm=names[i].split('[')[0];g=np.repeat(np.array(lincol('5f9a3c'),np.float32)[None],n,0)*jit(n)
                fl=re.search('tulip|azure|allium|oxeye|poppy|dandelion|cornflower|orchid|lily_of',nm)
                if fl:put((.47,0,.47,.53,.55,.53),g);put((.34,.5,.34,.66,.78,.66));put((.2,0,.44,.44,.25,.5),g)
                else:
                    hh=1 if re.search('cane|wheat',nm) else .7
                    for q in((.12,.2),(.45,.1),(.75,.3),(.2,.62),(.55,.5),(.8,.8)):
                        f=.65+.35*((q[0]*7+q[1]*13)%1);put((q[0],0,q[1],q[0]+.09,hh*f,q[1]+.09))
    O.mesh('solid',mats[0]);
    if G.v:G.mesh('glass',mats[1])
    if Wt.v:Wt.mesh('water',mats[2])
def lincol(h):return lin(h)
def materials():
    def new(n):
        m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;return m,nt,nt.nodes,nt.links,nt.nodes['Principled BSDF']
    m,nt,N,L,b=new('solid')
    def math(op,a,c=None,cl=False):
        x=N.new('ShaderNodeMath');x.operation=op;x.use_clamp=cl
        for i,v in enumerate((a,c)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    at=N.new('ShaderNodeAttribute');at.attribute_name='Col';am=N.new('ShaderNodeAttribute');am.attribute_name='Mat'
    sp=N.new('ShaderNodeSeparateXYZ');L.new(am.outputs['Vector'],sp.inputs[0]);em,kind,pat=sp.outputs
    geo=N.new('ShaderNodeNewGeometry')
    def vm(op,a,c):
        x=N.new('ShaderNodeVectorMath');x.operation=op;L.new(a,x.inputs[0])
        if isinstance(c,tuple):x.inputs[1].default_value=c
        else:L.new(c,x.inputs[1])
        return x.outputs[0]
    ins=vm('SUBTRACT',geo.outputs['Position'],vm('MULTIPLY',geo.outputs['True Normal'],(.02,)*3))
    px=vm('FLOOR',vm('MULTIPLY',ins,(8,)*3),(0,)*3);wn=N.new('ShaderNodeTexWhiteNoise');L.new(px,wn.inputs[0])
    px2=vm('FLOOR',vm('MULTIPLY',ins,(4,)*3),(0,)*3);wn2=N.new('ShaderNodeTexWhiteNoise');L.new(px2,wn2.inputs[0])
    leaf=math('COMPARE',kind,3);N[-1].inputs[2].default_value=.1
    amp=math('ADD',math('MULTIPLY',leaf,.4),.26)
    g=math('ADD',math('MULTIPLY',math('SUBTRACT',wn.outputs[0],.5),amp),math('MULTIPLY',math('SUBTRACT',wn2.outputs[0],.5),.12))
    s2=N.new('ShaderNodeSeparateXYZ');L.new(ins,s2.inputs[0])
    row=math('LESS_THAN',math('FRACT',math('MULTIPLY',s2.outputs[2],4)),.12)
    line=math('MULTIPLY',row,math('MINIMUM',pat,1))
    # thin dark line on every block edge, so walls read as blocks
    fc=vm('FRACTION',ins,(0,)*3);inv=vm('SUBTRACT',vm('MULTIPLY',fc,(-1,)*3),(-1,)*3);mn=vm('MINIMUM',fc,inv);nn=N.new('ShaderNodeVectorMath');nn.operation='ABSOLUTE';L.new(geo.outputs['True Normal'],nn.inputs[0])
    s3=N.new('ShaderNodeSeparateXYZ');L.new(vm('ADD',mn,nn.outputs[0]),s3.inputs[0]);edge=math('LESS_THAN',math('MINIMUM',math('MINIMUM',s3.outputs[0],s3.outputs[1]),s3.outputs[2]),.032)
    val=math('SUBTRACT',math('SUBTRACT',math('ADD',1,g),math('MULTIPLY',line,.28)),math('MULTIPLY',edge,.3))
    mul=vm('MULTIPLY',at.outputs['Color'],(1,1,1));sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';L.new(at.outputs['Color'],sc.inputs[0]);L.new(val,sc.inputs['Scale'])
    L.new(sc.outputs[0],b.inputs['Base Color'])
    met=math('COMPARE',kind,1);N[-1].inputs[2].default_value=.1
    pol=math('COMPARE',kind,2);N[-1].inputs[2].default_value=.1
    L.new(math('MULTIPLY',met,.75),b.inputs['Metallic'])
    ro=math('SUBTRACT',.85,math('ADD',math('MULTIPLY',met,.5),math('MULTIPLY',pol,.45)));L.new(math('ADD',ro,math('MULTIPLY',g,.4)),b.inputs['Roughness'])
    L.new(at.outputs['Color'],b.inputs['Emission Color'])
    e=N.new('ShaderNodeValue');e.name='EM';e.outputs[0].default_value=1;L.new(math('MULTIPLY',em,e.outputs[0]),b.inputs['Emission Strength'])
    m2,nt,N,L,b=new('glass');at=N.new('ShaderNodeAttribute');at.attribute_name='Col'
    tr=N.new('ShaderNodeBsdfTransparent');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.04;mx=N.new('ShaderNodeMixShader');fr=N.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.6
    mc=N.new('ShaderNodeMix');mc.data_type='RGBA';mc.inputs['Factor'].default_value=.45;mc.inputs[6].default_value=(1,1,1,1);L.new(at.outputs['Color'],mc.inputs[7]);L.new(mc.outputs[2],tr.inputs[0]);df=N.new('ShaderNodeBsdfDiffuse');L.new(at.outputs['Color'],df.inputs[0]);tl=N.new('ShaderNodeBsdfTranslucent');L.new(at.outputs['Color'],tl.inputs[0]);m4=N.new('ShaderNodeMixShader');m4.inputs[0].default_value=.4;L.new(df.outputs[0],m4.inputs[1]);L.new(tl.outputs[0],m4.inputs[2]);m5=N.new('ShaderNodeMixShader');m5.inputs[0].default_value=.5;L.new(tr.outputs[0],m5.inputs[1]);L.new(m4.outputs[0],m5.inputs[2]);L.new(fr.outputs[0],mx.inputs[0]);L.new(m5.outputs[0],mx.inputs[1]);L.new(gl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['Material Output'].inputs[0])
    m3,nt,N,L,b=new('water');b.inputs['Base Color'].default_value=(.012,.07,.11,1);b.inputs['Roughness'].default_value=.05;b.inputs['IOR'].default_value=1.45
    no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.1;no.inputs['Detail'].default_value=3;geo=N.new('ShaderNodeNewGeometry');L.new(geo.outputs['Position'],no.inputs['Vector']);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.16;bu.inputs['Distance'].default_value=.35;L.new(no.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],b.inputs['Normal'])
    for q in(m,m2,m3):fog(q)
    return m,m2,m3

FOG={}
def sunglow(N,L,dirsock,sign):
    d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';d.name='SUNDIR';L.new(dirsock,d.inputs[0]);mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=sign;L.new(d.outputs['Value'],mm.inputs[0])
    mx=N.new('ShaderNodeMath');mx.operation='MAXIMUM';mx.inputs[1].default_value=0;L.new(mm.outputs[0],mx.inputs[0]);out=None
    for pw,k in((6,.45),(60,.6)):
        a=N.new('ShaderNodeMath');a.operation='POWER';a.inputs[1].default_value=pw;L.new(mx.outputs[0],a.inputs[0]);b=N.new('ShaderNodeMath');b.operation='MULTIPLY';b.inputs[1].default_value=k;L.new(a.outputs[0],b.inputs[0])
        if out is None:out=b.outputs[0]
        else:c=N.new('ShaderNodeMath');c.operation='ADD';L.new(out,c.inputs[0]);L.new(b.outputs[0],c.inputs[1]);out=c.outputs[0]
    return out,mm.outputs[0]
def fog(m):
    N,L=m.node_tree.nodes,m.node_tree.links;o=N['Material Output'];src=o.inputs[0].links[0].from_socket
    geo=N.new('ShaderNodeNewGeometry');gl,_=sunglow(N,L,geo.outputs['Incoming'],-1)
    sc=N.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.name='SUNC';L.new(gl,sc.inputs['Scale']);ad=N.new('ShaderNodeVectorMath');ad.name='FOGC';L.new(sc.outputs[0],ad.inputs[0])
    em=N.new('ShaderNodeEmission');L.new(ad.outputs[0],em.inputs[0]);cd=N.new('ShaderNodeCameraData');lp=N.new('ShaderNodeLightPath')
    def M(op,a,b,nm=''):
        x=N.new('ShaderNodeMath');x.operation=op;x.name=nm or x.name
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    d=M('MAXIMUM',M('SUBTRACT',cd.outputs['View Distance'],50,'FOG0'),0);f=M('SUBTRACT',1,M('POWER',2.71828,M('MULTIPLY',M('DIVIDE',d,900,'FOGL'),-1)));f=M('MULTIPLY',f,lp.outputs['Is Camera Ray'])
    mx=N.new('ShaderNodeMixShader');L.new(f,mx.inputs[0]);L.new(src,mx.inputs[1]);L.new(em.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
def setfog(mats,s,d):
    for m in mats:
        N=m.node_tree.nodes;N['SUNDIR'].inputs[1].default_value=d;N['SUNC'].inputs[0].default_value=[c*s.get('gl',.6) for c in lin(s['sun'][3])];N['FOGC'].inputs[1].default_value=[c*s.get('skyk',1) for c in lin(s['sky'][0])];N['FOG0'].inputs[1].default_value=s['fog'][2];N['FOGL'].inputs[1].default_value=s['fog'][1]

def lod(A,names,hi,cone,cam,Y0,mats):
    """2-block voxels for everything in view beyond the detailed part"""
    B=np.array(A[::2,::2,::2]);keep=cone[::2,::2]&~hi[::2,::2];B[:,~keep]=0
    nm=[n.split('[')[0] for n in names];kd=[None]+[shape(n)[0] for n in names[1:]]
    ok=np.array([False]+[kd[i] in('full','glass') or bool(re.search('_(slab|stairs|wall)$',nm[i])) or nm[i] in LIT for i in range(1,len(nm))])
    cols=np.array([(0,0,0)]+[col(n) if n!='light' else (0,0,0) for n in nm[1:]],np.float32);mv=np.array([(0,0,0)]+[matv(n) for n in nm[1:]],np.float32);mv[:,0]*=.55
    wa=np.array([k=='water' for k in kd]);S=ok[B];Wm=wa[B];P=np.pad(S,1);PW=np.pad(Wm,1);H,D,W=B.shape;rng=np.random.default_rng(2);O,T=Out(),Out()
    for d in(2,0,1,4,5):
        dx,dy,dz=DIR[d];nb=lambda M:M[1+dy:1+dy+H,1+dz:1+dz+D,1+dx:1+dx+W]
        ix=np.nonzero(S&~nb(P));p=np.c_[ix[2]*2-800,ix[0]*2+Y0-1,ix[1]*2-800].astype(np.float32);t=B[ix]
        v={0:p[:,0]+2<cam[0],1:p[:,0]>cam[0],2:p[:,1]+2<cam[1],4:p[:,2]+2<cam[2],5:p[:,2]>cam[2]}[d];p,t=p[v],t[v]
        if len(p):O.add(np.c_[p,p+2],[d],cols[t]*(1+rng.normal(0,.06,(len(t),1))),mv[t])
    ix=np.nonzero(Wm&~PW[2:,1:-1,1:-1]&~P[2:,1:-1,1:-1])
    if len(ix[0]):
        p=np.c_[ix[2]*2-800,ix[0]*2+Y0-1,ix[1]*2-800].astype(np.float32);b=np.c_[p,p+2];b[:,4]-=.12;T.add(b,[2],cols[B[ix]],mv[B[ix]]);T.mesh('water2',mats[2])
    if O.v:O.mesh('lod',mats[0])
