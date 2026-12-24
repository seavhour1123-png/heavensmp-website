"""GearCoins: gold coins with a gear on them. My own block model and colours.
python3 coins.py scene 1200,750,64  -> out/gear.png (big coin in the sky temple)
python3 coins.py one 640,64         -> out/cut_gear.png (one coin, transparent background)"""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import altar as A,bpy,mesh,scene,post
from boxes import *
GEAR=('....###....','.##.###.##.','.#########.','..#######..','####...####','####...####','####...####','..#######..','.#########.','.##.###.##.','....###....')
def L(h):return np.array(lin(h))
RIM,RIM2,FIELD,LINE,GR,GR2,EDGE,EDGE2=map(L,('ffcb36','ffe27c','dd7f0a','b55f04','ffe27a','fff3b8','f7b52a','d98e12'))
def coin(O,u,seed=1,em=.05,c=(0,0,0)):
    """a coin that stands and looks to the front: 19 blocks wide, 5 thick"""
    r=np.random.default_rng(seed);P,C,E=[],[],[];R=9.55
    for i in range(-9,10):
        for j in range(-9,10):
            d=math.hypot(i,j)
            if d>R:continue
            rim=d>7.85;g=abs(i)<6 and abs(j)<6 and GEAR[5-j][i+5]=='#';line=not rim and not g and d>7.0
            for k in range(-2,3):
                if abs(k)==2 and not(rim or g):continue
                n=1+r.normal(0,.028)
                if rim and abs(k)<2 and d>8.4:q=EDGE if (i*3+j*5)%2 else EDGE2                  # small lines on the side
                elif rim:q=RIM2 if j-i>7 else RIM
                elif g and abs(k)==2:q=GR2 if (j-i)>5 else GR
                elif line:q=LINE
                else:q=FIELD if g is False else EDGE
                P.append((i,j,k));C.append(q*n);E.append(em*(2.2 if g and abs(k)==2 else 1))
    A.vox(O,P,(c[0]-u/2,c[1]-u/2,c[2]-u/2),u,C,E)
def gold():
    m=solid();m.name='gold';b=m.node_tree.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=.42;b.inputs['Roughness'].default_value=.30;return m
def lay(m,p,u,seed,turn=0,rot=(-90,0,0)):put(lambda O:coin(O,u,seed),'coin',m,u,p,(rot[0],turn,rot[2]))
def stack(m,x,z,n,u,seed,y=101):
    r=np.random.default_rng(seed)
    for i in range(n):
        put(lambda O:coin(O,u,seed*31+i),'coin',m,u,(x+r.normal(0,.05),y+u*(2.5+5*i),z+r.normal(0,.05)),(-90,r.uniform(0,360),0))
def bank(m,cols=('ffffff','fff3ee','f4f0ff')):
    """a sea of block clouds behind the terrace"""
    O=mesh.Out();r=np.random.default_rng(21);B=[]
    for q in range(46):
        d=r.uniform(38,150);a=r.uniform(-.75,.75);X,Z=math.sin(a)*d,-math.cos(a)*d;s=d/60;top=102+d*.012+r.uniform(-3,5)*s*(.35+abs(a))
        for i in range(r.integers(6,12)):
            f=r.random();w,l,h=(r.uniform(6,14)*(1-f*.6)*s,r.uniform(5,9)*(1-f*.5)*s,r.uniform(1.6,3.4)*s);x,z,y=X+r.uniform(-9,9)*(1-f*.5)*s,Z+r.uniform(-4,4)*s,top-6*s+f*5.5*s
            B.append((x-w/2,y,z-l/2,x+w/2,y+h,z+l/2))
    B=np.array(B,np.float32);c=np.array([lin(cols[k]) for k in r.integers(0,3,len(B))],np.float32);O.add(B,range(6),c,np.zeros((len(B),3),np.float32)+np.array([[.03,0,0]],np.float32));O.mesh('bank',m)
def things():
    m=gold();bank(solid());r=np.random.default_rng(8)
    put(lambda O:coin(O,.262,3,.13),'big',m,.262,(0,104.55,-1.2),(-3,-20,4))                  # the big one
    u=.098
    for x,z,n,s in((-3.7,.4,6,1),(-5.5,-.6,10,2),(-5.2,2.0,3,3),(3.7,.5,4,4),(5.5,-.5,8,5),(5.0,2.3,3,6),(-3.2,2.9,2,7),(2.7,2.9,1,8),(-7.3,1.0,5,9),(7.3,1.2,5,10),(-1.2,-.9,1,11),(1.1,-.7,1,12),(0,-1.2,2,13)):stack(m,x,z,n,u,s)
    for x,y,z,a,t in((-1.55,101.88,2.5,-16,-26),(6.9,101.9,3.3,-15,38)):put(lambda O:coin(O,u,int(x*9)+40),'lean',m,u,(x,y,z),(a,t,0))
    # coins that fall: place, size, how they are turned
    for (x,y,z),s,q in(((-4.1,107.5,-3.),1.,(25,-38,20)),((-7.9,107.9,-6),1.1,(-30,58,35)),((3.8,107.8,-3.4),1.,(-18,34,-12)),((7.5,106.7,-3),1.,(52,-20,30)),((-11.2,107.6,-14),1.2,(10,-72,15)),((8.6,111.0,-12),1.2,(-40,-30,-25)),((.3,110.6,-12),1.2,(68,15,10))):
        put(lambda O:coin(O,u*s,int(abs(x*7+y))),'fall',m,u,(x,y,z),q)
SCENE=dict(A.SCENE,cam=(-1.5,103.0,18.4),at=(0,104.7,0),fov=42,sky=('ffb072','7f78d0','152f86'),below='c08a98',mcol='ffc67a',moon=(-17,8),key=(226,30,4.4,'ffd9a6'),fog=('x',900,60),skyk=.48,gl=.8,ex=.98,bloom=.6,rays=.7,sat=1.22,stars=.5,
    lamps=[((8,107,-7),900,'8fb4ff',3),((0,103.4,5),120,'ffe2ac',1.5)],dof=(19.4,.30),part=(150,['fff3c4','ffe08a','ffffff'],2.0,.05,(6,30),4))
def cut(px,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m=gold();put(lambda O:coin(O,.1,3,.05),'coin',m,.1,(0,0,0),(0,-24,0))
    lamp((1.6,1.6,2.4),26,'fff4d8',.6);setup(px,px,spp,2.05,(0,0,0),az=0,el=8);return save('cut_gear')
if __name__=='__main__':
    a=list(map(int,sys.argv[2].split(',')))
    if sys.argv[1]=='one':cut(*a)
    else:
        A.build([],things,((-13,-9,9),(14,-10,8)));s=dict(SCENE);scene.setup(s,*a);scene.render(s,'gear',*a,A.OUT);post.go('gear',dr=A.OUT)
