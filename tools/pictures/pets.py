"""The 10 Heaven pets as small block figures. My own design and colours.
python3 pets.py one 440,48            -> out/pet_<name>.png (every pet alone, transparent background; add names to make only some)
python3 pets.py all 1600,900,60       -> out/pets.png (all of them in the sky temple)
python3 pets.py pack 1200,675,60      -> out/petpack.png (all of them in and around a big gift box)"""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import altar as A,bpy,mesh,scene,post
from boxes import *
LC={}
def L(h):
    if h not in LC:LC[h]=np.array(lin(h))
    return LC[h]
def mix(a,b,t):
    q=[int(a[i:i+2],16) for i in(0,2,4)];r=[int(b[i:i+2],16) for i in(0,2,4)];return''.join(f'{round(x+(y-x)*max(0,min(1,t))):02x}' for x,y in zip(q,r))
GOLD,GOLD2='ffcb36','e39a17'
class Fig:
    def __init__(s):s.v={}
    def dot(s,x,y,z,c,em=0,sym=False):
        s.v[(x,y,z)]=(c,em)
        if sym:s.v[(-x,y,z)]=(c,em)
    def box(s,x0,x1,y0,y1,z0,z1,c,em=0,rd=0,sym=False):
        lim=rd*rd+(1 if rd>1 else 0)
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    if rd and sum(max(0,rd-min(a,b))**2 for a,b in((x-x0,x1-x),(y-y0,y1-y),(z-z0,z1-z)))>lim:continue
                    s.dot(x,y,z,c(x,y,z) if callable(c) else c,em,sym)
    def ring(s,y,r,c=GOLD,em=1.1,z=0,x=0,h=1,w=.62,gap=None,tilt=0):
        for i in range(-int(r)-2,int(r)+3):
            for k in range(-int(r)-2,int(r)+3):
                if abs(math.hypot(i,k)-r)>w:continue
                a=math.degrees(math.atan2(k,i))%360
                if gap and any(g0<=a<=g1 for g0,g1 in gap):continue
                for j in range(h):s.dot(x+i,y+j+round(-k*tilt),z+k,c if not callable(c) else c(i,j,k),em)
    def wing(s,rows,x0,y1,z0,cm,sweep=.3,rise=0,deep=1,sym=True,em=None):
        """rows: right wing from the front, first letter is next to the body"""
        for r,row in enumerate(rows):
            for q,ch in enumerate(row):
                if ch=='.':continue
                for d in range(deep):s.dot(x0+q,y1-r+int(q*rise),z0-int(q*sweep)-d,cm[ch],(em or {}).get(ch,0),sym)
    def draw(s,O,u,seed=1):
        r=np.random.default_rng(seed);D=mesh.DIR;P=[p for p in s.v if any((p[0]+d[0],p[1]+d[1],p[2]+d[2]) not in s.v for d in D)];st=s.v
        C=[L(st[p][0])*(1+r.normal(0,.035)) for p in P];E=[st[p][1] for p in P]
        # inner cells are kept as empty names, so no hidden faces are drawn
        full=set(st)
        for d in range(6):
            ix=[i for i,c in enumerate(P) if (c[0]+D[d][0],c[1]+D[d][1],c[2]+D[d][2]) not in full]
            if ix:q=np.array([P[i] for i in ix],np.float32)*u-u/2;O.add(np.c_[q,q+u],[d],np.array([C[i] for i in ix],np.float32),np.c_[np.array([E[i] for i in ix],np.float32),np.zeros((len(ix),2),np.float32)])
    def size(s):
        a=np.array(list(s.v));return a.min(0)-.5,a.max(0)+.5
SMALL=('...###.','..#####','.######','#######','#####+.','####+..','.##+...')
BIG=('........###...','......#######.','....##########','..############','.#############','##############','#############+','############+.','############+.','.##########+..','.#########+...','..#######+....','...#####+.....','....##+.......')
def eyes(F,x,y,z,c='1b2444',w=2,h=3,hi='ffffff'):
    F.box(x,x+w-1,y,y+h-1,z,z,c,sym=True);F.dot(x+w-1,y+h-1,z,hi,.3);F.dot(-x,y+h-1,z,hi,.3)
def allay():
    F=Fig();W,B,D='f6fcff','c3e6ff','5fb2f5';g=lambda a,b:(lambda x,y,z:mix(D,W,(y-a)/(b-a)))
    F.box(-1,1,0,2,-1,0,D);F.box(-2,2,2,5,-1,1,g(-2,10),rd=1);F.box(-3,3,5,9,-2,2,g(-1,12),rd=1)
    F.box(-6,6,8,18,-5,5,g(4,20),rd=3)
    for x,y,z,w,h in((-6,16,-3,4,3),(-2,17,-4,5,4),(3,16,-2,4,3),(-4,18,-1,4,2)):F.box(x,x+w-1,y,y+h-1,z,z+4,W,rd=1)
    eyes(F,2,12,5,'20407c');F.box(4,5,10,10,4,4,'ffb0cd',sym=True);F.box(-1,1,10,10,5,5,'5f8fd0');F.box(4,7,6,8,-1,2,g(0,15),sym=True);F.box(7,8,7,9,0,2,g(0,13),sym=True)
    F.wing(SMALL,5,16,-4,{'#':'eaf6ff','+':'a8d6fb'},.4,em={'#':.12});F.ring(24,5,tilt=.18);return F
def parrot():
    F=Fig();B,B2,Y,W='2f9df5','1566cb','ffd23f','ffffff'
    F.box(-3,-1,0,0,0,4,'e8951a',sym=True);F.box(-5,5,1,13,-5,4,B,rd=2);F.box(-3,3,2,11,4,5,'dff1ff',rd=1)
    F.box(-6,6,11,21,-5,6,B,rd=3);F.box(2,4,14,18,6,6,W,sym=True);eyes(F,3,15,6,'16223f',2,2)
    F.box(-1,1,14,16,6,9,Y);F.box(-1,1,12,14,8,9,'f0a01e')
    for i,(h,z) in enumerate(((5,-1),(6,-3),(4,-5))):F.box(0,0,21,21+h-1,z,z+1,Y if i%2 else 'ffe98a')
    F.box(-1,1,20,22,-3,1,B2);F.box(6,7,4,12,-4,2,B2,rd=1,sym=True);F.box(6,7,3,5,-7,-3,Y,sym=True);F.box(6,7,6,7,-6,-4,'ffffff',sym=True)
    F.box(-2,2,1,3,-10,-5,B2);F.box(-1,1,0,2,-14,-9,Y);F.ring(28,5,z=-1,tilt=.18);return F
def bee():
    F=Fig();Y,K='ffc92e','3a2a20';st=lambda x,y,z:Y if z>0 or (z//3)%2==0 else K
    F.box(-6,6,3,14,-12,6,st,rd=3);F.box(-4,4,3,3,-9,3,'ffe59a')
    eyes(F,3,7,6,'2a1b14',2,4);F.box(4,5,5,5,5,5,'ff9a78',sym=True);F.box(-1,1,5,5,6,6,'9b5a1c')
    F.box(2,2,14,17,4,4,K,sym=True);F.box(2,3,18,19,4,5,GOLD,.4,sym=True);F.box(0,0,8,9,-15,-13,K)
    F.wing(('..#####..','.#######.','#########','########.','.####+...'),2,19,-2,{'#':'eef8ff','+':'b9dcfb'},.25,rise=.45,deep=1,em={'#':.18,'+':.1})
    F.wing(('.####.','######','.####.'),2,17,-7,{'#':'d9efff'},.25,rise=.35,em={'#':.12})
    for z in(-7,-3,1):F.box(3,3,0,2,z,z+1,K,sym=True)
    F.ring(24,4.4,z=1,tilt=.18);return F
def beast(fur,fur2,pale,leg,ear,eye,nose,tail,collar):
    F=Fig();g=lambda x,y,z:mix(fur2,fur,(y-1)/12)
    F.box(-5,5,2,12,-10,2,g,rd=2);F.box(-3,3,3,11,2,3,pale,rd=1);F.box(2,4,0,5,0,3,leg,sym=True);F.box(4,6,0,5,-10,-5,g,rd=1,sym=True);F.box(4,6,0,1,-5,-3,leg,sym=True)
    if collar:F.box(-5,5,10,11,-5,4,GOLD,.1,rd=1);F.box(-1,1,7,9,4,4,'59c8ff',1.1);F.dot(0,6,4,'59c8ff',1.1)
    F.box(-7,7,11,21,-5,5,lambda x,y,z:mix(fur2,fur,(y-9)/8),rd=3);F.box(4,7,11,14,0,5,pale,rd=1,sym=True);F.box(-3,3,11,14,5,8,pale,rd=1);F.box(-1,1,13,14,8,8,nose);F.dot(0,12,8,mix(pale,nose,.5))
    eyes(F,3,15,5,eye,2,3)
    for i,(a,b) in enumerate(((3,7),(4,7),(5,7),(6,7))):F.box(a,b,20+i*2-(i>0),21+i*2-(i>0),-2,0,ear if i>1 else g(0,14,0),sym=True)
    F.box(5,5,20,22,0,0,'ffb7c0',sym=True)
    if tail=='up':
        for i in range(8):F.box(-2+(i>4),2-(i>4),6+i,8+i,-13-i//2,-10-i//3,mix(fur2,fur,i/7),rd=1)
    else:
        for i in range(9):
            w=[1,2,2,3,3,3,2,2,1][i];F.box(6+i-1,6+i+1,2+i-w+2,2+i+w+1,-12-w+2,-12+w,pale if i>5 else fur,rd=1)
    return F
def wolf():F=beast('ffffff','bcc9e0','ffffff','e4ebf7','aebcd8','2f6fd8','39405c','up',True);F.ring(29,5.4,z=-1,tilt=.18);return F
def fox():F=beast('ff9a35','dc6a17','fff4e2','4a2c1f','4a2c1f','2b1a12','2b1a12','bushy',False);F.ring(30,7,z=-1,tilt=.18,h=1,w=.95);return F
def axolotl():
    F=Fig();P,P2,G='fbeaff','d9c2f7','ff7fb8';g=lambda x,y,z:mix(P2,P,(y-1)/9)
    F.box(-5,5,2,9,-15,1,g,rd=2);F.box(-8,8,2,13,-1,9,g,rd=3)
    for y,n in((13,4),(9,6),(5,4)):
        for i in range(n):F.box(8+i,8+i,y+i//2-1,y+i//2,1,2,mix(G,'ffc3dc',i/n),.12,sym=True);F.dot(8+i,y+i//2+1,1,mix('ff5fa3',G,i/n),.12,True)
    F.box(0,0,9,12,-15,-3,G,.05);F.box(0,0,3,12,-23,-15,lambda x,y,z:mix(G,'ffc3dc',(-15-z)/8),.05)
    eyes(F,5,7,9,'33224d',2,3);F.box(-2,2,5,5,9,9,'c668a6');F.dot(3,6,9,'c668a6',0,True);F.box(6,7,5,5,8,8,'ffb0cd',sym=True)
    F.box(5,7,0,2,-3,1,P2,sym=True);F.box(5,7,0,2,-13,-10,P2,sym=True)
    F.ring(18,5.4,z=3,tilt=.18)
    for x,y,z,w in((-12,16,4,2),(-14,20,2,1),(13,17,0,1),(12,21,3,2)):F.box(x,x+w-1,y,y+w-1,z,z+w-1,'7fd6ff',.35)
    return F
def breeze():
    F=Fig();C,C2='d8f6ff','6cc4ff';g=lambda x,y,z:mix(C2,C,(y-12)/9)
    F.box(-6,6,13,23,-5,5,g,rd=3);F.box(-4,3,23,24,-3,2,C,rd=1);F.box(-1,5,25,26,-3,0,'ffffff',rd=1);F.box(4,6,27,28,-3,-1,'ffffff')
    F.box(2,3,16,18,5,5,'ffffff',2.2,sym=True);F.box(-1,1,14,14,5,5,'3f8fe0')
    for y,r,a,c in((10,8.4,20,'ffffff'),(8,7.4,140,C),(6,6,260,'ffffff'),(4,4.6,40,C),(2,3.2,180,'ffffff'),(0,1.8,300,C)):F.ring(y,r,lambda i,j,k,c=c:c if (i+k)%3 else C2,.22,h=1,w=1.05,gap=[(a,a+64)])
    F.box(-1,1,1,12,-1,1,'bfeaff',.5)
    for x,y,z in((-10,14,4),(10,20,2),(9,7,6),(-9,24,0)):F.dot(x,y,z,'fff0a6',2);[F.dot(x+a,y+b,z,GOLD,1.2) for a,b in((1,0),(-1,0),(0,1),(0,-1))]
    F.ring(31,5.4,tilt=.18);return F
def person(robe,arm,trim,boot):
    F=Fig();F.box(1,4,0,6,-2,2,arm,sym=True);F.box(1,4,0,2,-2,3,boot,sym=True);F.box(-5,5,6,14,-3,3,robe,rd=1);F.box(-5,5,7,8,-3,3,trim);return F
def sword(F,x,z,y0,blade,em,gold,up=True):
    s=1 if up else -1
    F.box(x,x+1,y0,y0+3,z,z,'5a3a1c');F.box(x-2,x+3,*sorted((y0+(4 if up else -1),y0+(5 if up else 0))),z,z,gold);a=y0+(6 if up else -2)
    for i in range(16):F.box(x,x+1,a+i*s,a+i*s,z,z,blade,em)
    F.dot(x if up else x+1,a+16*s,z,blade,em)
def knight():
    S,D,R='525c78','2c3246','c8322c';F=person(lambda x,y,z:mix(D,S,(y-4)/10),S,GOLD2,D);F.box(-3,3,9,13,4,4,mix(S,'ffffff',.15))
    F.box(6,8,7,13,-2,2,S,rd=1,sym=True);F.box(5,9,12,15,-3,3,D,rd=1,sym=True);F.box(6,8,12,12,3,3,GOLD2,sym=True)
    F.box(-6,6,15,26,-6,6,lambda x,y,z:mix(D,mix(S,'ffffff',.12),(y-14)/12),rd=3);F.box(-4,4,19,20,6,6,'140d14');F.box(2,3,19,20,6,6,'ff5a2e',2.6,sym=True);F.box(0,0,15,26,6,7,GOLD2);F.box(-5,5,22,22,6,6,GOLD2)
    F.box(-1,1,26,29,-5,3,R,rd=1);F.box(-1,1,24,28,-8,-5,mix(R,'000000',.25),rd=1)
    F.wing(BIG,5,21,-4,{'#':'2f3347','+':'171925'},.35,rise=.25,deep=2);[F.v.pop(p,None) for p in list(F.v) if abs(p[0])>13 and p[2]<-4 and (p[0]*7+p[1]*3)%11==0]
    F.box(2,6,10,12,3,7,D,sym=True);F.box(1,3,10,12,6,9,S,sym=True)
    F.box(-1,1,0,7,8,8,'c4d3ea',.08);F.box(0,0,0,7,9,9,'e9f1ff',.12);F.box(-4,4,8,9,8,8,GOLD2);F.box(0,0,10,13,8,8,'5a3a1c');F.box(-1,1,13,14,7,9,GOLD2);F.dot(0,14,9,'ff5a2e',2)
    F.ring(33,6,'a8791f',.25,z=-1,tilt=.18,gap=[(15,95)]);return F
def seraph():
    W,O='fff8ee','ffa53a';F=Fig();F.box(-6,6,0,5,-4,4,lambda x,y,z:GOLD if y<1 else mix('ffc98a',W,y/9),rd=1);F.box(-5,5,5,14,-3,3,lambda x,y,z:mix('ffd9a8',W,(y-2)/9),rd=1);F.box(-5,5,8,9,-3,3,GOLD,.1);F.box(-1,1,10,13,4,4,'ff8a2a',1.4)
    F.box(6,8,6,13,-2,2,lambda x,y,z:'ffdca8' if y<8 else W,rd=1,sym=True)
    F.box(-6,6,14,25,-6,5,W,rd=3);F.box(-4,4,16,22,5,6,'ffd873',.05,rd=1);F.box(2,3,18,20,6,6,'ff7a1f',2.4,sym=True);F.box(0,0,22,25,5,6,GOLD,.2)
    c={'#':W,'+':O};e={'+':.7,'#':.05}
    F.wing(BIG,4,24,-5,c,.3,rise=.5,deep=2,em=e);F.wing(('..########..','.##########.','###########+','.#########+.','...#####++..'),5,14,-5,c,.3,rise=.1,deep=2,em=e);F.wing(('###...','#####.','#####+','.####+','..##++','...++.'),5,8,-5,c,.3,deep=2,em=e)
    F.ring(31,6.6,GOLD,1.25,z=-1,tilt=.18,w=.95);return F
def archangel():
    W,B='ffffff','3f8df0';F=person(lambda x,y,z:mix(GOLD2,'ffd95a',(y-5)/9),W,W,GOLD);F.box(-1,1,10,12,4,4,'4fd0ff',1.8);F.box(-2,2,0,6,3,4,B);F.box(-2,2,0,0,3,4,GOLD);F.box(-3,3,13,13,4,4,W)
    F.box(6,8,6,13,-2,2,W,rd=1,sym=True);F.box(6,8,6,8,-2,2,GOLD,rd=0,sym=True);F.box(5,10,12,16,-3,3,'ffd95a',.05,rd=1,sym=True);F.box(7,9,16,17,-1,1,W,sym=True)
    F.box(-6,6,15,26,-6,6,lambda x,y,z:mix(GOLD2,'ffe27a',(y-14)/11),rd=3);F.box(-4,4,19,21,6,6,'122050');F.box(0,0,16,21,6,6,'122050');F.box(2,3,19,20,6,6,'9deaff',3,sym=True);F.box(-1,1,22,28,4,7,W,rd=1);F.dot(0,24,8,'4fd0ff',2)
    F.wing(('..##','.###','###.','##..','#...'),7,27,0,{'#':W},.4)
    c={'#':W,'+':'8fc4ff'};G=('...........####..','........#########','.....############','...##############')+tuple(r+'###' if r[-1]!='.' else r+'...' for r in BIG[3:7])+tuple(r+'...' for r in BIG[7:])
    F.wing([r.replace('#','G',1) if i<4 else r for i,r in enumerate(G)],4,26,-5,{**c,'G':GOLD},.3,rise=.5,deep=2,em={'#':.10,'+':.25,'G':.2})
    sword(F,-10,5,5,'b5e8ff',1.25,GOLD);F.ring(33,6.6,GOLD,1.3,z=-1,tilt=.18,w=.95)
    for a in range(0,360,45):
        x,k=round(math.cos(math.radians(a))*9),round(math.sin(math.radians(a))*9);F.dot(x,33+round(-k*.18),-1+k,GOLD,1.3)
    return F
PETS=dict(allay=allay,parrot=parrot,bee=bee,wolf=wolf,fox=fox,axolotl=axolotl,breeze=breeze,knight=knight,seraph=seraph,archangel=archangel)
def one(k,px,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m=solid();F=PETS[k]();a,b=F.size();u=.1;put(lambda O:F.draw(O,u,len(k)),k,m,u)
    c=(a+b)/2*u;s=b-a;az,el=-27,12;w=s[0]*math.cos(math.radians(az))+s[2]*abs(math.sin(math.radians(az)));h=s[1]*math.cos(math.radians(el))+s[2]*math.sin(math.radians(el))*.8
    setup(px,px,spp,max(w,h)*u*1.10,tuple(c),az=az,el=el);lamp((-2.5,c[1]+1.6,3.2),62,'fff4e0',.8);return save('pet_'+k)
ROW=(('archangel',0,3.9,-4.6,.150,-3),('seraph',-3.9,2.1,-2.0,.122,12),('knight',3.9,2.1,-2.0,.122,-14),('breeze',-7.6,1.0,-.9,.112,20),('parrot',7.6,1.0,-.9,.115,-20),
     ('allay',-4.9,0,2.7,.100,16),('wolf',-2.4,0,3.2,.102,9),('axolotl',.1,0,3.4,.100,-5),('fox',2.6,0,3.2,.102,-12),('bee',5.1,0,2.7,.100,-20))
def things():
    m=solid()
    from coins import bank
    bank(m);S=mesh.Out();B=[]
    for x,w,z0,z1,h in((0,9.4,-3.2,.4,1.0),(0,5.9,-4.4,-.7,2.1),(0,2.5,-7.0,-3.0,3.9)):
        y=101 if h==1.0 else 102.0 if h==2.1 else 103.1;B+=[((x-w,y,z0,x+w,101+h-.22,z1),'quartz_block'),((x-w-.1,101+h-.22,z0,x+w+.1,101+h,z1+.12),'gold_block')]
    A.boxes(B,S);S.mesh('steps',scene.M[0])
    for k,x,y,z,u,t in ROW:
        F=PETS[k]();a,b=F.size();lift={'allay':.35,'breeze':.2,'bee':.45,'seraph':.15,'archangel':.15}.get(k,0);put(lambda O:F.draw(O,u,len(k)),k,m,u,(x,101+y-a[1]*u+lift,z),(0,t,0))
def gift():
    """open gift box, 21 wide, 9 high, 15 deep"""
    B,B2,D,R='2c5fd6','79a5f7','1a3d9c','dd9413';F=Fig();wall=lambda x,y,z:B2 if y==8 else D if y==0 else mix(B,B2,.30) if (x*2+z*2+y*5)%13==0 else B
    F.box(-10,10,0,0,-7,7,D);F.box(-10,10,0,8,7,7,wall);F.box(-10,10,0,8,-7,-7,wall);F.box(10,10,0,8,-7,7,wall,sym=True);F.box(-9,9,5,5,-6,6,'ffdf9a',2.2)
    F.box(-1,1,0,8,8,8,R);F.box(-1,1,8,8,7,7,R);F.box(11,11,0,8,-1,1,R,sym=True);F.box(10,10,8,8,-1,1,R,sym=True);return F
def bow():
    F=Fig()
    for a,b in((1,0),(2,1),(3,2),(4,3),(5,4),(6,4),(7,3),(8,2),(8,1),(8,0),(7,-1),(6,-1),(5,-1),(4,0),(3,0),(2,0)):F.box(a,a,b,b,0,3,'ffe07a' if b>2 else GOLD,.06,sym=True)
    for i,(a,b) in enumerate(((1,-2),(2,-3),(2,-4),(3,-5),(4,-6),(4,-7),(5,-8))):F.box(a,a+1,b,b,1,2,GOLD2 if i>4 else GOLD,.05,sym=True)
    F.box(-1,1,-1,2,1,4,'ffe07a',.08,rd=1);return F
# name, place, size, how it is turned
FAN=(('archangel',0,104.75,-1.5,.155,-3),('wolf',-2.55,103.5,1.6,.110,8),('fox',2.55,103.5,1.6,.110,-9),('seraph',-6.6,103.4,-1.2,.124,14),('knight',6.6,103.3,-1.2,.124,-14),
     ('allay',-8.1,107.75,-2.6,.116,24),('parrot',8.1,107.55,-2.6,.114,-24),('axolotl',-5.2,101,3.3,.120,12),('bee',3.75,101.75,4.5,.105,-14),('breeze',6.85,101.15,3.0,.110,-18))
def surprise():
    m=solid()
    from coins import bank
    bank(m,('9dbdf5','b4cdf9','8aaeee'));u=.40;put(lambda O:gift().draw(O,u,4),'gift',m,u,(0,101+u/2,0));put(lambda O:bow().draw(O,.17,5),'bow',m,.17,(0,103.0,3.42))
    for k,x,y,z,u,t in FAN:
        F=PETS[k]();a,b=F.size();put(lambda O:F.draw(O,u,len(k)),k,m,u,(x,y-a[1]*u,z),(0,t,0))
    r=np.random.default_rng(11);spark([(x,y,z,s,s*q,s) for x,y,z,s,q in zip(r.uniform(-10,10,70),r.uniform(102,112,70),r.uniform(-5,4,70),r.uniform(.03,.075,70),r.uniform(.4,1,70))],m,['ffcb36','79a5f7','ff9ecb','ffffff','ffa53a'],em=.9)
    lamp((0,105.6,.3),60,'ffd98a',.8)
PACKED=dict(cam=(0,106.6,21.6),at=(0,105.25,0),sky=('ffd9a0','5b8fe6','173f9e'),below='8fb0ea',skyk=.55,stars=.2,part=(110,['fff3c4','ffe08a','ffffff'],1.4,.05,(6,30),9))
SCENE=dict(A.SCENE,cam=(-1.0,107.2,21.6),at=(0,104.95,0),fov=50,sky=('ffc08a','8092e0','1c44a8'),below='c79aa8',mcol='ffd191',moon=(-17,8),key=(222,38,3.9,'ffe2bd'),fog=('x',900,60),skyk=.62,gl=.8,ex=.96,bloom=.5,rays=.6,sat=1.16,stars=.4,
    lamps=[((-7,109,12),900,'fff0d8',4),((8,108,9),340,'bcd4ff',3)],dof=(21.8,.32),part=(130,['fff3c4','ffe08a','ffffff'],1.6,.05,(6,30),4))
if __name__=='__main__':
    n=list(map(int,sys.argv[2].split(',')))
    if sys.argv[1]=='one':
        for k in sys.argv[3:] or PETS:one(k,*n)
    else:
        f,s,fn=('petpack',{**SCENE,**PACKED},surprise) if sys.argv[1]=='pack' else ('pets',SCENE,things)
        A.build([],fn,((-14,-9,9),(15,-10,8)));scene.setup(s,*n);scene.render(s,f,*n,A.OUT);post.go(f,dr=A.OUT)
