"""Writes the block figures of the shop (pets, keys, coin, rank boxes) as short texts for the live 3D view on the website.
python3 figures.py            -> writes the line "const D3=..." in index.html
python3 figures.py out.json   -> writes only this file
One part = [palette, box, text]. The text goes through the box x first, then z, then y, and says how many blocks have the same colour."""
import sys,os,json,math
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np
import pets,boxes,coins,altar as A
from colors import lin
D=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
CH='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/-_.,:;!?*=()[]{}<>@#$%^&|~'      # one letter for one colour
# the wings and rings of a pet are parts of their own, so they can move
class Rec(pets.Fig):
    def __init__(s):super().__init__();s.parts=[]
    def rec(s,kind,f,a,k,**m):
        b=dict(s.v);f(*a,**k);n={p for p in s.v if s.v[p] is not b.get(p)};s.parts.append(dict(m,kind=kind,cells=n,under={p:b[p] for p in n if p in b}))
    def wing(s,rows,x0,y1,z0,*a,**k):s.rec('wing',super().wing,(rows,x0,y1,z0)+a,k,x0=x0,y=y1-len(rows)/2,z=z0,n=len(rows))
    def ring(s,y,r,*a,**k):s.rec('ring',super().ring,(y,r)+a,k,y=y,x0=0,z=k.get('z',0))
pets.Fig=Rec
def cut_out(F,cells):
    c={p:F.v[p] for p in cells if p in F.v}
    for p in c:del F.v[p]
    return c
def srgb(c):
    a=np.clip(np.array(c,float),0,1);a=np.where(a<.0031,a*12.92,1.055*a**(1/2.4)-.055);return ''.join(f'{int(round(v*255)):02x}' for v in a)
def quant(cells,step=9):
    """near colours become one, so the text is short"""
    P=[];o={}
    for p,(c,e) in cells.items():
        v=np.array([int(c[i:i+2],16) for i in(0,2,4)]);k=None
        for i,(q,ee,n) in enumerate(P):
            if ee==e and abs(q-v).max()<=step:k=i;break
        if k is None:P.append([v.astype(float),e,1]);k=len(P)-1
        o[p]=k
    # the middle of every group
    for i in range(len(P)):
        m=[np.array([int(cells[p][0][j:j+2],16) for j in(0,2,4)]) for p,k in o.items() if k==i]
        if m:P[i][0]=np.mean(m,0)
    return o,[(''.join(f'{int(round(x)):02x}' for x in q),e) for q,e,n in P]
def same(vis,like):
    """the same groups of blocks as in another figure, with the colours of this one"""
    o,_=quant({p:c for p,c in like.items() if p in vis});n=max(o.values())+1
    return o,[(''.join(f'{int(round(np.mean([int(vis[p][0][j:j+2],16) for p,k in o.items() if k==i]))):02x}' for j in(0,2,4)),_[i][1]) for i in range(n)]
def part(cells,pv=(0,0,0),like=None):
    """cells {(x,y,z):(hex,light)} -> short text"""
    vis={p:c for p,c in cells.items() if any((p[0]+d[0],p[1]+d[1],p[2]+d[2]) not in cells for d in D)};o,pal=quant(vis) if like is None else same(vis,like)
    a=np.array(list(cells));lo=a.min(0);hi=a.max(0);s=[];last=None;n=0
    def put():
        nonlocal n
        if last is None:return
        s.append((str(n) if n>1 else '')+(CH[last+1] if last>=0 else 'A' if last==-1 else '\''))
    for y in range(lo[1],hi[1]+1):
        for z in range(lo[2],hi[2]+1):
            for x in range(lo[0],hi[0]+1):
                p=(x,y,z);v=o[p] if p in o else -2 if p in cells else -1       # -1 is air, -2 is a block nobody sees
                if v==-2 and last is not None and last>=0:v=last               # it may have any colour
                if v!=last:put();last=v;n=0
                n+=1
    put();t=''.join(s)
    return dict(p=''.join(c for c,e in pal),e=[round(e,2) for c,e in pal],b=[int(v) for v in(*lo,*(hi-lo+1))],o=[round(float(v),2) for v in pv],t=t)
OUT={}
def rig(k):
    """-> body, and a list of (blocks, turning point, kind of motion, numbers for it)"""
    F=pets.PETS[k]();size=F.size();P=[];W=[q for q in F.parts if q['kind']=='wing'];R=[q for q in F.parts if q['kind']=='ring'];cut=lambda f:cut_out(F,[p for p in F.v if f(*p)])
    if k=='archangel':W=W[1:]
    for i,q in enumerate(W):
        c=cut_out(F,q['cells'])
        for p,v in q['under'].items():F.v.setdefault(p,v)
        n,am,ro={'bee':(5,16,14),'allay':(1.6,24,10),'knight':(.8,17,7),'seraph':(.8,15,8),'archangel':(.8,15,9)}[k]
        for sg in(1,-1):P.append(({p:v for p,v in c.items() if p[0]*sg>0},(sg*(q['x0']-.5),q['y'],q['z']+.5),'w',[sg,n,am,ro,round(-.7*i,1)]))
    for q in R:
        if k=='breeze' and q['y']<12:i=int(q['y'])//2;P.append((cut_out(F,q['cells']),(0,q['y'],0),'s',[i]))
        else:P.append((cut_out(F,q['cells']),(0,q['y'],q['z']),'h',[]))
    if k=='parrot':
        for sg in(1,-1):P.append((cut(lambda x,y,z:x*sg>=6 and 3<=y<=12 and -7<=z<=2),(sg*5.5,12,-1),'p',[sg]))
    if k=='wolf':P.append((cut(lambda x,y,z:z<=-11),(0,7,-10.5),'a',[]))
    if k=='fox':P.append((cut(lambda x,y,z:z<=-9 and x>=5 and not(x<=6 and y<=5 and z>=-10)),(5.5,4,-9),'b',[]))
    if k=='axolotl':
        P.append((cut(lambda x,y,z:z<=-16),(0,7,-15.5),'c',[]))
        for sg in(1,-1):P.append((cut(lambda x,y,z:8<=x*sg<=14 and z in(1,2) and y<=16),(sg*7.5,9,1.5),'g',[sg]))
        P.append((cut(lambda x,y,z:abs(x)>=11 and y>=15 and z>=0),(0,18,2),'u',[]))
    if k=='breeze':P.append((cut(lambda x,y,z:abs(x)<=8 and y>=13),(0,18,0),'f',[]))
    return F,P,size
def pet(k):
    F,P,(a,b)=rig(k);L=[part(F.v)]
    for cells,pv,kd,num in P:
        if cells:L.append(dict(part(cells,pv),m=kd,n=num))
    return dict(parts=L,lo=[round(float(v),1) for v in a],hi=[round(float(v),1) for v in b])
def lists(P,C,E):return {tuple(int(v) for v in p):(srgb(c),round(float(e),2)) for p,c,e in zip(P,C,E)}
class Grab:
    """takes the blocks out of the drawing functions of the keys"""
    def __init__(s):s.c={};s.f=[]
    def add(s,b,*a):s.f.append((np.array(b)[0],a[1][0],a[2][0]))
def grab(fn):
    g=Grab();old=A.vox
    def vox(O,P,p,u,col,em):
        for q,c,e in zip(P,col,em):g.c[tuple(int(v) for v in q)]=(srgb(c),round(float(e),1))
    A.vox=vox;fn(g);A.vox=old;return g
if __name__=='__main__':
    for k in pets.PETS:OUT[k]=pet(k)
    np.random.seed(0);real=np.random.default_rng
    class Calm:                                              # no colour noise: the page makes it itself
        def __init__(s,*a):s.r=real(*a)
        def normal(s,m=0,d=1,size=None):return np.full(size,m,float) if size is not None else m
        def __getattr__(s,n):return getattr(s.r,n)
    np.random.default_rng=lambda *a:Calm(*a)
    g=grab(lambda O:A.star(O,0,0,0,1,1));OUT['star']=dict(parts=[part(g.c)])
    for k in('avatar','warrior','tevada','arktitep'):
        g=grab(lambda O:A.candle(O,k,0,0,0,1,seed=3,fl=1));like=like if k!='avatar' else g.c;OUT['c_'+k]=dict(parts=[part(g.c,like=like)],flame=[[round(float(v),2) for v in(*b,)]+[srgb(c)] for b,c,e in g.f])
    P,C,E=[],[],[]
    def vox(O,P_,p,u,col,em):P.extend(P_);C.extend(col);E.extend(em)
    old=coins.A.vox;coins.A.vox=vox;coins.coin(None,1,3,.05);coins.A.vox=old;OUT['coin']=dict(parts=[part(lists(P,C,[round(e,2) for e in E]))])
    G=None
    for k in boxes.TONE:
        q=[part(lists(*boxes.base(k,1))),part(lists(*boxes.lid(k,2)))]
        if G is None:G=[x['t'] for x in q];OUT['box']=dict(parts=q,skin={})
        assert [x['t'] for x in q]==G,k                    # the four boxes have the same blocks, only other colours
        OUT['box']['skin'][k]=[x['p'] for x in q]
    C={k:OUT.pop('c_'+k) for k in('avatar','warrior','tevada','arktitep')};a=C['avatar'];assert all(c['parts'][0]['t']==a['parts'][0]['t'] and c['flame']==a['flame'] for c in C.values())
    OUT['candle']=dict(a,skin={k:[c['parts'][0]['p']] for k,c in C.items()})
    t=json.dumps(OUT,separators=(',',':'))
    if len(sys.argv)>1:open(sys.argv[1],'w').write(t)
    else:
        f=os.path.join(HERE,'..','..','index.html');h=open(f,encoding='utf-8').read();i=h.index('\nconst D3=')+1;j=h.index(';\n',i);open(f,'w',encoding='utf-8').write(h[:i]+'const D3='+t+h[j:])
    tot=0
    for k,v in OUT.items():
        n=len(json.dumps(v,separators=(',',':')));tot+=n;print(k,len(v['parts']),'parts',n,'letters, colours',[len(q['p'])//6 for q in v['parts']])
    print('all',tot)
