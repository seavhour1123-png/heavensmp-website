"""A bank of white block clouds on a transparent background, for the shop pictures to stand on."""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from boxes import *
def cloud(px,py,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);m=solid();r=np.random.default_rng(11);g=.24;S=set()
    for i in range(70):
        x=(i/69-.5)*19.5+r.uniform(-.5,.5);z=r.uniform(-1.8,1.4);R=r.uniform(.45,1.25)*(1.15-.25*abs(x)/9);y=-.55+.75*math.sin(i*.33+1)**2+r.uniform(-.25,.25);f=.8
        for a in range(int((x-R)/g)-1,int((x+R)/g)+2):
            for b in range(int((y-R*f)/g)-1,int((y+R*f)/g)+2):
                for c in range(int((z-R)/g)-1,int((z+R)/g)+2):
                    if ((a*g-x)/R)**2+((b*g-y)/(R*f))**2+((c*g-z)/R)**2<1:S.add((a,b,c))
    lo=min(c[1] for c in S);col={}
    for a,b,c in S:col[a,c]=max(col.get((a,c),-99),b)
    P=[(a,b,c) for (a,c),t in col.items() for b in range(lo,t+1)]
    O=mesh.Out();vox(O,P,(0,0,0),g,[np.array([.9,.9,.9])]*len(P),[0]*len(P));O.mesh('c',m)
    setup(px,py,spp,16.6,(0,.35,0),az=0,el=9)
    w=bpy.context.scene.world.node_tree.nodes['Background'];w.inputs[0].default_value=(*lin('a9cbff'),1);w.inputs[1].default_value=.75
    return save('cloudbank')
if __name__=='__main__':cloud(*map(int,sys.argv[1].split(',')))
