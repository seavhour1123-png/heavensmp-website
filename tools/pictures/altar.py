"""Five keys (4 candles + star) on a sky temple terrace at dusk. My own block models and colours."""
import sys,os,math,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mesh,post,scene
from colors import lin
from mathutils import Vector
mc=scene.mc;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out');os.makedirs(OUT,exist_ok=True)
CAN=dict(avatar=('e23be0','f48cf2','9c1f9c'),warrior=('eef1f2','ffffff','b9c2c6'),tevada=('ff7a10','ffb060','c04c00'),arktitep=('ffc928','ffe68c','d8920e'))
def wax(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;b=N['Principled BSDF']
    a=N.new('ShaderNodeAttribute');a.attribute_name='Col';L.new(a.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.38
    b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Scale'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(1,.7,.5)
    k=N.new('ShaderNodeAttribute');k.attribute_name='Mat';s=N.new('ShaderNodeSeparateXYZ');L.new(k.outputs['Vector'],s.inputs[0]);L.new(a.outputs['Color'],b.inputs['Emission Color']);L.new(s.outputs[0],b.inputs['Emission Strength']);return m
def vox(O,P,p,u,col,em):
    """P: list of voxel cells (n,3) ints; p: corner in block coords; only outer faces"""
    st={tuple(c) for c in P};D=mesh.DIR;
    for d in range(6):
        ix=[i for i,c in enumerate(P) if (c[0]+D[d][0],c[1]+D[d][1],c[2]+D[d][2]) not in st]
        if ix:
            q=np.array([P[i] for i in ix],np.float32)*u+np.array(p,np.float32);O.add(np.c_[q,q+u],[d],np.array([col[i] for i in ix],np.float32),np.c_[np.array([em[i] for i in ix],np.float32),np.zeros((len(ix),2),np.float32)])
def candle(O,kind,x,y,z,u=1/6,lit=True,seed=1,fl=1):
    r=np.random.default_rng(seed);base,hi,lo=(np.array(lin(h)) for h in CAN[kind]);P,C,E=[],[],[];n,h=6,12
    drip={(0,2):3,(3,5):4,(5,1):5,(5,4):2,(2,0):3,(4,0):5,(0,4):2,(1,5):3}
    for i in range(n):
        for k in range(n):
            for j in range(h):
                if (i in(0,n-1)) and (k in(0,n-1)) and (j==h-1):continue
                if j==h-1 and 0<i<n-1 and 0<k<n-1:continue            # hollow top
                e=.0;t=j/(h-1);c=lo*(1-t)*.55+base*(1-(1-t)*.55)
                if j>=h-2:c=c*.45+hi*.55
                P.append((i,j,k));C.append(c*(1+r.normal(0,.035)));E.append((.55*max(0,t-.45)**1.6*(1 if lit else .15)))
    for (i,k),ln in drip.items():
        a,b=(i-1 if i==0 else i+1 if i==n-1 else i),(k-1 if k==0 else k+1 if k==n-1 else k)
        for j in range(h-1-ln,h-1):P.append((a,j,b));C.append(hi*.6+base*.4);E.append(.12)
    w=lin('3a2c4c')
    for j in(h-1,h,h+1):P.append((2,j,3));C.append(np.array(w)*(1 if j<h+1 else .6));E.append(0)
    vox(O,P,(x-u*n/2,y,z-u*n/2),u,C,E)
    if lit:
        F=[];fc=[];fe=[]
        q=(x-u*n/2+2.5*u,y+u*(h+1.4),z-u*n/2+3.5*u)
        for w_,y0,h_,co,em in((.62,0,.9,'ffb040',14),(.42,.75,.8,'ffd070',20),(.22,1.45,.7,'fff0b8',26)):
            b=np.array([[q[0]-w_*u,q[1]+y0*u,q[2]-w_*u,q[0]+w_*u,q[1]+(y0+h_)*u,q[2]+w_*u]],np.float32);O.add(b,range(6),np.array([lin(co)],np.float32),np.array([[em*fl,0,0]],np.float32))
def star(O,x,y,z,u=1/6,k=1):
    P,C,E=[],[],[]
    core,mid,out=(np.array(lin(h)) for h in('fff27a','f2fbf4','a9d6d6'))
    for i in range(-8,9):
        for j in range(-8,9):
            a,b=abs(i),abs(j);m,M=min(a,b),max(a,b)
            w=3 if M<=2 else 2 if M<=4 else 1 if M<=6 else 0
            if m>w:continue
            ax=m==0;th=2 if M<=2 else 1 if (M<=5 and m<w) or ax and M<7 else 0
            for d in range(-th,th+1):
                if ax and M<=6:c,e=core,1.9
                elif m<w:c,e=mid,.8
                else:c,e=out,.42
                P.append((i,j,d));C.append(c);E.append(e*k)
    vox(O,P,(x-u/2,y-u/2,z-u/2),u,C,E)
def boxes(L,O):
    from colors import col
    for b,n,*e in L:O.add(np.array([b],np.float32),range(6),np.array([col(n)],np.float32),np.array([[e[0] if e else 0,*mesh.matv(n)[1:]]],np.float32))
SPOT=[('warrior',-5.1,1.3,.3),('arktitep',-2.75,1.9,-.25),('star',0,2.5,-.7),('tevada',2.75,1.9,-.25),('avatar',5.1,1.3,.3)]
def build(spot=SPOT,more=None,trees=((16,-10,8),(18,2,6))):
    """spot: stands with keys on them. more(): draws other things in place of the keys, the columns and the ring"""
    bpy.ops.wm.read_factory_settings(use_empty=True);M=mesh.materials();scene.M=M
    names=['air','quartz_block','calcite','gold_block','dark_prismarine','smooth_quartz','lantern','cherry_log','cherry_leaves','grass_block','stone','dirt','white_concrete','quartz_bricks','sea_lantern','light_blue_concrete','moss_block','pink_concrete','blue_concrete']
    I={n:i for i,n in enumerate(names)};x0,x1,z0,z1,Y0=-46,46,-52,16,84;H=48;W=np.zeros((H,z1-z0,x1-x0),np.int16);rg=np.random.default_rng(5)
    def st(x,y,z,n):
        if x0<=x<x1 and z0<=z<z1 and Y0<=y<Y0+H:W[y-Y0,z-z0,x-x0]=I[n]
    for x in range(-13,13):
        for z in range(-9,13):
            e=x in(-13,12) or z in(-9,12);st(x,100,z,'dark_prismarine' if e else 'gold_block' if x in(-9,8) and z%4!=0 else 'quartz_block' if (x+z)%2 else 'calcite')
    # floating island under the terrace
    for x in range(-22,22):
        for z in range(-22,16):
            r=math.hypot(x/20,(z+2)/17);n=.08*math.sin(x*.7)+.09*math.cos(z*.9+x*.3)
            if r+n<1:
                top=99
                if W[100-Y0,z-z0,x-x0]==0:st(x,99,z,'grass_block')
                for y in range(max(Y0,int(99-(1-r-n)*22)),99):st(x,y,z,'dirt' if y>95 else 'stone')
    # columns with lanterns
    for sx in() if more else(10,):
        for z in((-7,-1,5) if sx>0 else (-7,)):
            for y in range(101,108 if z==-7 else 105):st(sx,y,z,'quartz_block')
            t=108 if z==-7 else 105;st(sx,t,z,'gold_block');st(sx,t+1,z,'sea_lantern' if z==-7 else 'lantern')
    # cherry trees
    for tx,tz,th in trees:
        for y in range(100,100+th):st(tx,y,tz,'cherry_log')
        for x in range(-5,6):
            for y in range(-2,4):
                for z in range(-5,6):
                    if (x/4.6)**2+(y/2.6)**2+(z/4.4)**2+rg.random()*.35<1:st(tx+x,100+th+y,tz+z,'cherry_leaves')
    mesh.city(W,names,x0,x1,z0,z1,Y0,M,pre=True)
    O=mesh.Out();L=[]
    for k,x,h,z in spot:
        y=101.;c=k=='star';w=.92 if c else .74
        L+=[((x-w-.22,y,z-w-.22,x+w+.22,y+.3,z+w+.22),'dark_prismarine'),((x-w,y+.3,z-w,x+w,y+h-.32,z+w),'quartz_block'),((x-w-.16,y+h-.32,z-w-.16,x+w+.16,y+h,z+w+.16),'gold_block')]
    cy,R,g=105.35,4.1,.4
    for i in range(-14,15):
        for j in range(-14,15):
            q=math.hypot(i*g,j*g)
            if abs(q-R)<g*.62 and not more:L.append(((i*g-g/2,cy+j*g-g/2,-4.3,i*g+g/2,cy+j*g+g/2,-3.8),'gold_block'))
    for t in() if more else range(0,360,45):
        c,d=math.cos(math.radians(t))*(R+.75),math.sin(math.radians(t))*(R+.75);L.append(((c-.22,cy+d-.22,-4.25,c+.22,cy+d+.22,-3.85),'gold_block'))
    if L:boxes(L,O);O.mesh('ped',M[0])
    if more:more()
    else:
        Wx=wax('wax');K=mesh.Out()
        for i,(k,x,h,z) in enumerate(spot):
            if k=='star':star(K,x,101+h+1.85,z,1/6.2)
            else:candle(K,k,x,101+h,z,seed=i)
        K.mesh('keys',Wx)
    # blocky clouds
    Cc=mesh.Out();cl=np.array([lin('ffffff')],np.float32)
    for q in range(70):
        a=rg.uniform(-2.2,2.2);d=rg.uniform(90,420);cx,cz=math.sin(a)*d,-math.cos(a)*d;y=rg.uniform(62,88) if q<54 else rg.uniform(118,150)
        for _ in range(rg.integers(2,6)):
            w,l,h=rg.uniform(10,34),rg.uniform(8,20),rg.uniform(3,7);X=cx+rg.uniform(-16,16);Z=cz+rg.uniform(-10,10);Y=y+rg.uniform(-3,3);Cc.add(np.array([[X-w/2,Y,Z-l/2,X+w/2,Y+h,Z+l/2]],np.float32),range(6),cl,np.array([[0,3.9,0]],np.float32)*0)
    Cc.mesh('clouds',M[0])
    for o in bpy.context.scene.objects:o['keep']=1
SCENE=dict(cam=(-3.7,104.9,20.9),at=(-3.1,105.0,0),fov=54,sky=('f59a6e','6a5fb0','141f4e'),below='7a5f9c',mcol='ffd9a0',moon=(-26,5),msize=.0001,mk=0,key=(38,24,2.6,'ffd9a8'),fog=('x',620,60),skyk=.62,gl=.55,ex=1.0,bloom=.5,rays=.5,sat=1.12,stars=.55,
    lamps=[((-9,109,12),900,'cfe0ff',4),((4,106,8),260,'ffd9b0',2)],dof=(20.6,1.8),part=(150,['ffd0e4','ffb0cf','ffe9b0'],1.2,.07,(5,34),3))
def go(name,W,H,spp,**kw):
    s=dict(SCENE);s.update(kw);scene.setup(s,W,H,spp);scene.render(s,name,W,H,spp,OUT);post.go(name,dr=OUT)
if __name__=='__main__':
    build();go(sys.argv[1],*map(int,sys.argv[2].split(',')))
