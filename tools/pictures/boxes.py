"""Rank boxes, open, with the keys coming out. My own block model and colours. Transparent background."""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import altar as A,bpy,mesh
from altar import *
from mathutils import Vector,Euler
from PIL import Image
TONE=dict(avatar=('b53ac6','d86be6','6f1d7c'),warrior=('dfe6ee','ffffff','8f9db3'),tevada=('f5811f','ffa95c','a24a06'),arktitep=('f3b81c','ffd95e','9c6a05'))
def cells(fn,n=16):
    P=[];C=[];E=[]
    for x in range(n):
        for y in range(n):
            for z in range(n):
                q=fn(x,y,z)
                if q is not None:P.append((x,y,z));C.append(q[0]);E.append(q[1])
    return P,C,E
def tones(kind,seed):
    r=np.random.default_rng(seed);b,h,l=(np.array(lin(c)) for c in TONE[kind]);N=r.normal(0,.035,(18,18,18))+np.repeat(np.repeat(np.repeat(r.normal(0,.045,(6,6,6)),3,0),3,1),3,2)
    return b,h,l,N
def base(kind,seed=1):
    b,h,l,N=tones(kind,seed);glow=np.array(lin('ffdf9a'))
    def f(x,y,z):
        a=min(x,15-x);c=min(z,15-z);m=min(a,c)
        if y>8 or m<1:return None
        if y>=2 and m>=3:return None                         # hollow
        k=1+N[x,y,z]
        if y==1 and m>=3:return glow,3.2                      # light at the bottom of the box
        if y==8:return h*k*.92,0                             # rim
        if m==1 and y in(3,4) and not(a<3 and c<3):return l*k*1.15,0
        if m==1 and y<2:return l*k*.85,0
        return (b*.86 if m<3 else b*.7)*k,0
    return cells(f)
def lid(kind,seed=2):
    b,h,l,N=tones(kind,seed)
    def f(x,y,z):
        a=min(x,15-x);c=min(z,15-z);m=min(a,c);cor=a<3 and c<3
        # y 0..11: legs 0..2, walls 3..8, top 9..10, corner posts 11
        if y<3:return ((l*.55+b*.45)*(1+N[x,y,z]),0) if a<4 and c<4 and m<2 else None
        if y<9:
            if m>=2:return None
            k=1+N[x,y,z]
            if y==3 and not(a<4 and c<4):return l*k,0
            if y==8 or cor:return (b*.6+h*.4)*k,0
            return b*k,0
        if y==9:return (b*.45+h*.55)*(1+N[x,y,z]),0
        if y==10:
            if cor:return h*(1+N[x,y,z]),0
            if 5<=m<=5 or (5<=a<=10 and 5<=c and m==5):return h*(1+N[x,y,z]),0
            return None
        if y==11 and cor and m<3:return h*(1+N[x,y,z]),0
        return None
    return cells(f)
def put(fn,name,mat,u,loc=(0,0,0),rot=(0,0,0),origin=(0,0,0)):
    """fn(O,origin) draws in block units; the object is then turned and moved"""
    O=mesh.Out();fn(O);o=O.mesh(name,mat);o.location=mc(loc);o.rotation_mode='XYZ';o.rotation_euler=(math.radians(rot[0]),math.radians(-rot[2]),math.radians(rot[1]));return o
def solid():
    m=bpy.data.materials.new('box');m.use_nodes=True;N,L=m.node_tree.nodes,m.node_tree.links;b=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='Col';L.new(a.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Specular IOR Level'].default_value=.45
    k=N.new('ShaderNodeAttribute');k.attribute_name='Mat';s=N.new('ShaderNodeSeparateXYZ');L.new(k.outputs['Vector'],s.inputs[0]);L.new(a.outputs['Color'],b.inputs['Emission Color']);L.new(s.outputs[0],b.inputs['Emission Strength']);return m
def lamp(p,e,c,size):
    l=bpy.data.lights.new('p','POINT');l.energy=e;l.color=lin(c);l.shadow_soft_size=size;o=bpy.data.objects.new('p',l);o.location=mc(p);bpy.context.scene.collection.objects.link(o)
def spark(pts,mat,cols,em=5):
    O=mesh.Out();q=np.array(pts,np.float32);c=np.array([lin(cols[i%len(cols)]) for i in range(len(q))],np.float32);O.add(np.c_[q[:,:3]-q[:,3:],q[:,:3]+q[:,3:]],range(6),c,np.c_[np.full(len(q),em),np.zeros((len(q),2))].astype(np.float32));return O.mesh('spark',mat)
def rank(kind,mat,wx,x=0,y=0,z=0,s=1.,keys=2,turn=0,seed=1):
    """one open box: base, lid that floats behind, keys, sparks"""
    u=s/16;v=lambda c,off:(lambda O:vox(O,c[0],off,u,c[1],c[2]))
    put(v(base(kind,seed),(-8*u,0,-8*u)),'base',mat,u,(x,y,z),(0,turn,0))
    t=math.radians(turn);bx,bz=-math.sin(t)*.52*s,-math.cos(t)*.52*s
    put(v(lid(kind,seed+1),(-8*u,0,-8*u)),'lid',mat,u,(x+bx,y+.93*s,z+bz),(-36,turn,0))
    if keys:
        ku=.056*s;L=[(-.185,.50,-.02,-7),(.185,.27,.10,7)] if keys==2 else [(0,.3,.12,0)]
        for i,(a,h,d,r) in enumerate(L):
            put(lambda O:A.candle(O,kind,0,0,0,ku,seed=3+i,fl=.075),'key',wx,ku,(x+a*s,y+h*s,z+d*s),(0,turn+12*i,r))
    lamp((x,y+.34*s,z),7*s*s,'ffd08a',.12*s)
def setup(px,py,spp,scale,at,az=-32,el=20):
    sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=6;c.sample_clamp_indirect=4
    sc.render.film_transparent=True;sc.render.resolution_x=px;sc.render.resolution_y=py;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='32'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*lin('cfe0ff'),1);b.inputs[1].default_value=.42
    for (a,e),en,co,an in(((150,46),2.3,'fff0dc',.12),((-60,28),.9,'bcd4ff',.4)):
        l=bpy.data.lights.new('s','SUN');l.energy=en;l.color=lin(co);l.angle=an;o=bpy.data.objects.new('s',l);o.rotation_euler=A.scene.sd(a,e).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o)
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;d=9*scale;az,el=math.radians(az),math.radians(el);p=(at[0]+math.sin(az)*math.cos(el)*d,at[1]+math.sin(el)*d,at[2]+math.cos(az)*math.cos(el)*d);a,b_=mc(p),mc(at);co.location=a;co.rotation_euler=(b_-a).to_track_quat('-Z','Y').to_euler();cam.clip_end=500
    cam.angle=2*math.atan(scale/2/d)
def save(name,out=None):
    f=f'{OUT}/{name}.exr';sc=bpy.context.scene;sc.render.filepath=f;bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(f);i.colorspace_settings.name='Non-Color';w_,h=i.size;q=np.empty(w_*h*4,np.float32);i.pixels.foreach_get(q);q=q.reshape(h,w_,4)[::-1].copy();al=q[...,3:].clip(0,1);a=q[...,:3]/np.maximum(al,1e-3)
    # soft light around the bright parts, kept in the alpha so it works on any colour
    br=np.minimum(np.maximum(q[...,:3]-1.1,0),5);g=post.blur(br,w_/22)*.30+post.blur(br,w_/70)*.35;ga=g.max(-1,keepdims=True);ga=(ga/(ga+.9));gc=g/np.maximum(g.max(-1,keepdims=True),1e-4)
    a=(a*(2.51*a+.03)/(a*(2.43*a+.59)+.14)).clip(0,1);a=np.where(a<.0031,a*12.92,1.055*a**(1/2.4)-.055);l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.16).clip(0,1)
    a=1-(1-a)*(1-gc*ga*.55);oa=al+ga*(1-al);a=np.where(oa>1e-3,(a*al+gc**.5*ga*(1-al))/np.maximum(oa,1e-3),0).clip(0,1)
    im=Image.fromarray((np.concatenate([a,oa.clip(0,1)],-1)*255+.5).astype(np.uint8),'RGBA');im.save(f'{OUT}/{name}.png');print(name,im.size,im.getbbox(),flush=True);return im
def sparks(n,seed,sp,mat,cols):
    r=np.random.default_rng(seed);P=[]
    for i in range(n):
        a=r.uniform(0,6.28);h=r.uniform(.5,1.7);q=r.uniform(.15,.62);k=r.uniform(.010,.022);P.append((math.sin(a)*q*sp,h*sp,math.cos(a)*q*sp,k*sp,k*sp,k*sp))
    spark(P,mat,cols)
def one(kind,px,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax');rank(kind,m,w);sparks(16,4,1,m,['ffe9a8','ffd36a','fff6d8']);setup(px,px,spp,2.36,(-.10,.93,-.1),az=-28,el=21);return save('box_'+kind)
def heaven(px,py,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,w=solid(),A.wax('wax')
    for k,x,z,s,t in(('arktitep',-1.86,-.25,1.,16),('tevada',1.86,-.25,1.,-16),('warrior',-.66,.55,.92,6),('avatar',.66,.55,.92,-6)):rank(k,m,w,x,0,z,s,2,t,seed=len(k))
    put(lambda O:A.star(O,0,0,0,1/10.5,.42),'star',w,1,(0,2.18,-.5),(0,-6,0))
    # halo ring
    O=mesh.Out();r=np.random.default_rng(2);P=[];g=.085
    for i in range(-14,15):
        for j in range(-14,15):
            d=math.hypot(i*g,j*g)
            if abs(d-1.02)<g*.95:
                h=.085+r.uniform(-.02,.02);P.append((i*g-g/2,-h,j*g-g/2,i*g+g/2,h,j*g+g/2))
    P=np.array(P,np.float32);O.add(P,range(6),np.array([lin(['ffc62b','ffdc6a','f0a81c'][k]) for k in r.integers(0,3,len(P))],np.float32),np.c_[np.full(len(P),.55),np.zeros((len(P),2))].astype(np.float32));o=O.mesh('halo',m);o.location=mc((0,3.12,-.5));o.rotation_euler=(math.radians(12),math.radians(-6),0)
    lamp((0,2.1,.4),10,'fff0c0',.4);sparks(34,7,1.9,m,['ffe9a8','ffd36a','fff6d8']);setup(px,py,spp,5.75,(0,1.72,0),az=-4,el=17);return save('box_heaven')
if __name__=='__main__':
    px,spp=map(int,sys.argv[1].split(','))
    for k in sys.argv[2:]:heaven(int(px*1.36),px,spp) if k=='heaven' else one(k,px,spp)
