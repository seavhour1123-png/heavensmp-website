"""Pack pictures: gift box, five keys, key chest, falling keys. My own block models and colours. Transparent background."""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import boxes as B
from boxes import *
def cells3(fn,nx,ny,nz):
    P=[];C=[];E=[]
    for x in range(nx):
        for y in range(ny):
            for z in range(nz):
                q=fn(x,y,z)
                if q is not None:P.append((x,y,z));C.append(q[0]);E.append(q[1])
    return P,C,E
def L(h):return np.array(lin(h))
def noise(seed,a=.03,b=.04):
    r=np.random.default_rng(seed);return r.normal(0,a,(30,30,30))+np.repeat(np.repeat(np.repeat(r.normal(0,b,(10,10,10)),3,0),3,1),3,2)
GLOW=(L('ffdf9a'),3.2)
def show(c,name,mat,u,loc,rot,off):put(lambda O:vox(O,c[0],off,u,c[1],c[2]),name,mat,u,loc,rot)
def key(kind,mat,p,u=.056,rot=(0,0,0),seed=3,fl=.075):
    if kind=='heaven':put(lambda O:A.star(O,0,0,0,u*.72,.36),'key',mat,u,p,rot)
    else:put(lambda O:A.candle(O,kind,0,0,0,u,seed=seed,fl=fl),'key',mat,u,p,rot)
# ---------- gift box ----------
G,GH,GL=L('35b765'),L('66dc8e'),L('1c7d43');R1,R2,R3=L('ffc62b'),L('ffe07a'),L('d08e08')
def gbase(x,y,z):
    m=min(x,15-x,z,15-z);k=1+N1[x,y,z];rib=6<=x<=9 or 6<=z<=9
    if y>=2 and m>=3:return None
    if y==1 and m>=3:return GLOW
    if m==0:return (R1*k,0) if rib and y<10 else None
    if y==0:return GL*k,0
    return (GH*k*.92,0) if y==9 else (G*k*(1 if m<3 else .7),0)
def glid(x,y,z):
    m=min(x,17-x,z,17-z);k=1+N2[x,y,z];rib=7<=x<=10 or 7<=z<=10
    if y==4:return (R2*k,0) if rib and m>=0 else None
    if m==0:return (R1*k,0) if rib and y<4 else None
    if y<2 and m>=3:return None
    if y==0:return GL*k*1.1,0
    return (GH*k,0) if y==3 else (G*k,0)
def bow():
    P=set();ring=[(1,0),(2,1),(3,2),(4,3),(5,3),(6,2),(6,1),(5,0),(4,0),(3,0),(2,0)]
    for s in(-1,1):
        for a,b in ring:
            for z in(-1,0,1):P.add((s*a,b,z))
    for x in(-1,0,1):
        for y in(0,1,2):
            for z in(-1,0,1):P.add((x,y,z))
    P=sorted(P);r=np.random.default_rng(5);return P,[(R2 if y>1 else R1)*(1+r.normal(0,.05)) for _,y,_ in P],[0]*len(P)
def start(px,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax');u=1/16
    show(cells3(gbase,16,10,16),'gb',m,u,(0,0,0),(0,0,0),(-8*u,0,-8*u))
    q=((-.10,1.30,-.50),(-40,0,6))
    show(cells3(glid,18,5,18),'gl',m,u,*q,(-9*u,0,-9*u))
    put(lambda O:vox(O,(b:=bow())[0],(-.5*u,5*u,-.5*u),u*1.15,b[1],b[2]),'bow',m,u,*q)
    key('warrior',w,(-.25,.22,.10),rot=(0,0,-10),seed=3);key('avatar',w,(.25,.20,.10),rot=(0,14,10),seed=5);key('heaven',w,(.02,1.02,.20),u=.082,rot=(0,-20,0))
    lamp((0,.4,0),7,'ffd08a',.12);sparks(18,4,1,m,['ffe9a8','ffd36a','fff6d8']);setup(px,px,spp,2.36,(-.08,.90,-.06),az=-26,el=18);return save('pk_start')
# ---------- one of each key on a cloud ----------
def cloud(seed):
    """soft block cloud: many round balls together"""
    r=np.random.default_rng(seed);g=.105;Q=[(-1.30,-.20,.02,.40,.24,.34),(-.95,-.16,.16,.50,.32,.42),(-.42,-.20,-.10,.58,.36,.46),(-.30,-.22,.34,.46,.30,.36),(.18,-.18,.10,.60,.38,.50),(.62,-.18,.28,.54,.34,.42),(.95,-.18,-.02,.46,.30,.40),(1.34,-.22,.08,.38,.24,.32),(.05,-.34,.05,.90,.30,.46)]
    P=[]
    for i in range(-18,19):
        for y in range(-9,4):
            for k in range(-9,10):
                x,h,z=i*g,y*g,k*g
                if any(((x-a)/A_)**2+((h-b)/B_)**2+((z-c)/C_)**2<1 for a,b,c,A_,B_,C_ in Q):P.append((i,y,k))
    n=r.normal(0,.02,len(P));return P,[(L('ffffff')*(1-t)+L('c4dcfa')*t)*(1+q) for (_,y,_),q in zip(P,n) for t in[min(1,max(0,-y/7))]],[.16]*len(P),g
def five(px,py,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax');P,C,E,g=cloud(4)
    put(lambda O:vox(O,P,(-g/2,-g/2,-g/2),g,C,E),'cloud',m,g)
    for k,x,z,s,t in(('warrior',-1.22,.04,.92,10),('arktitep',-.58,.26,1.02,4),('tevada',.62,.26,1.02,-4),('avatar',1.24,.06,.92,-10)):key(k,w,(x,-.02,z),u=.078*s,rot=(0,t,0),seed=len(k))
    key('heaven',w,(0,1.30,-.12),u=.128,rot=(0,-4,0));lamp((0,1.3,.5),8,'fff0c0',.3)
    sparks(30,9,1.75,m,['ffe9a8','ffd36a','fff6d8']);setup(px,py,spp,3.7,(0,.72,0),az=-6,el=12);return save('pk_set')
# ---------- key chest ----------
W1,W2,W3=L('1f438f'),L('3565c4'),L('122a5e');NX,NY,NZ=24,11,16
def cbase(x,y,z):
    a,c=min(x,NX-1-x),min(z,NZ-1-z);m=min(a,c);k=1+N1[x,y,z]
    lock=z==NZ-1 and abs(x-NX/2+.5)<2.6 and y>=NY-5
    if m==0:                                        # outer skin: only the gold parts stick out
        if lock:return (L('5a3a00')*k,0) if abs(x-NX/2+.5)<1 and NY-4<=y<=NY-3 else (R2*k,0)
        if y in(0,NY-1) or (a<3 and c<3) or x in(6,7,NX-8,NX-7):return (R2 if y==NY-1 else R1)*k,0
        return None
    if y>=2 and m>=3:return None
    if y==1 and m>=3:return GLOW
    p=y//3;return (W1*(1+.10*((p*7+x//6)%3-1))*k*(.72 if y%3==0 else 1)*(1 if m<3 else .6),0)
def clid(x,y,z):                                     # z 0 = the hinge
    ins=[0,0,0,1,2,4,6][y];c=min(z,NZ-1-z);a=min(x,NX-1-x);k=1+N2[x,y,z]
    if c<ins:return None
    q=c-ins;edge=a==0 or q==0 or y==6;band=a<3 or x in(6,7,NX-8,NX-7)
    inner=a>=2 and q>=2 and y<5
    if inner:return None
    if y==0 and (a==0 or q==0):return R2*k,0
    if band and edge:return R1*k,0
    if a==0 or (q==0 and y<3):return None if y else (R2*k,0)
    return (W2*.86+W1*.14)*k*(.75 if (z//3)%2 and z%3==0 else 1),0
def chest(px,py,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax');u=1/14
    show(cells3(cbase,NX,NY,NZ),'cb',m,u,(0,0,0),(0,0,0),(-NX/2*u,0,-NZ/2*u))
    show(cells3(clid,NX,7,NZ),'cl',m,u,(0,NY*u,-NZ/2*u),(-104,0,0),(-NX/2*u,0,0))
    r=np.random.default_rng(6);ks=['warrior','tevada','avatar','arktitep']
    for i,(x,y,z,a,b) in enumerate([(-.50,.46,-.20,-7,0),(-.17,.52,-.24,4,0),(.20,.54,-.22,-4,0),(.52,.47,-.18,7,0),(-.44,.32,.10,-9,8),(-.14,.36,.16,-4,8),(.20,.33,.15,6,8),(.47,.30,.10,10,8)]):
        key(ks[(i*(1 if i<4 else 3)+(i//4)*2)%4],w,(x,y,z),u=.060,rot=(b,r.uniform(-20,20),a),seed=i+2)
    key('heaven',w,(0,1.62,-.10),u=.105,rot=(0,0,0));key('heaven',w,(-.50,1.33,.02),u=.062,rot=(0,20,18));key('heaven',w,(.52,1.36,.02),u=.062,rot=(0,-16,-14))
    lamp((0,.55,.1),16,'ffd08a',.2);lamp((0,1.5,.7),6,'fff0c0',.3);sparks(34,7,1.6,m,['ffe9a8','ffd36a','fff6d8']);setup(px,py,spp,3.15,(0,1.02,-.12),az=-22,el=17);return save('pk_chest')
# ---------- keys that fall from the sky ----------
def fall(px,py,spp,n=50):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax');r=np.random.default_rng(12)
    ks=['heaven','arktitep','tevada','warrior','avatar'];D=9.;f=math.tan(math.radians(25));asp=py/px;done=[]
    tries=0
    while len(done)<n and tries<6000:
        tries+=1;d=(r.uniform(3.6,5) if len(done)<4 else r.uniform(6,24));X=r.uniform(-1.02,1.02);Y=r.uniform(-1,1.02);s=.62/d                 # screen place and size
        if len(done)<4 and abs(X)<.62:continue
        if Y<-.30 and r.random()<.86:continue
        if any(math.hypot(X-a,(Y-b)*asp)<(s+t)*.92 for a,b,t in done):continue
        done.append((X,Y,s));p=(X*f*d,Y*f*d*asp,D-d);k=ks[(len(done)*3+int(r.integers(0,2)))%5]
        key(k,w,p,u=.078 if k!='heaven' else .10,rot=(r.uniform(-30,30),r.uniform(0,360),r.uniform(-34,34)),seed=len(done),fl=.09)
    P=[]
    for i in range(230):
        d=r.uniform(3,17);X,Y=r.uniform(-1,1),r.uniform(-1,1);z=r.uniform(.016,.034);P.append((X*f*d,Y*f*d*asp,D-d,z,z*r.uniform(.4,1),z))
    spark(P,m,['ffc62b','ff7ac8','6fd0ff','ffffff','ff9438','8df0a8'],em=1.7)
    setup(px,py,spp,1,(0,0,0),az=0,el=0);sc=bpy.context.scene
    b=sc.world.node_tree.nodes['Background'];b.inputs[0].default_value=(*lin('b59ad8'),1);b.inputs[1].default_value=.36
    for o,(e,h) in zip([o for o in sc.objects if o.type=='LIGHT'],((2.1,'ffb27a'),(.5,'8fa0ff'))):o.data.energy=e;o.data.color=lin(h)
    c=sc.camera;c.location=mc((0,0,D));c.rotation_euler=(math.radians(90),0,0);c.data.angle=math.radians(50);c.data.dof.use_dof=True;c.data.dof.focus_distance=11;c.data.dof.aperture_fstop=.8
    return save('pk_fall')
N1,N2=noise(1),noise(2)
if __name__=='__main__':
    q=int(sys.argv[1]);spp=int(sys.argv[2])
    for k in sys.argv[3:]:
        dict(start=lambda:start(q,spp),set=lambda:five(int(q*1.3),q,spp),chest=lambda:chest(int(q*1.2),q,spp),fall=lambda:fall(int(q*1.6),q,spp))[k]()
