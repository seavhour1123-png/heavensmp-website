"""Each key alone on a transparent background."""
import sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import altar as A,bpy,mesh
from altar import *
from PIL import Image
def one(kind,px=400,spp=32):
    bpy.ops.wm.read_factory_settings(use_empty=True);W=A.wax('wax');K=mesh.Out();st=kind=='star'
    if st:A.star(K,0,0,0,1/6,.32)
    else:A.candle(K,kind,0,0,0,1/6,seed=3,fl=.075)
    K.mesh('key',W);sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.use_denoising=True;c.max_bounces=5
    sc.render.film_transparent=True;sc.render.resolution_x=sc.render.resolution_y=px;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='32'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*lin('cfe0ff'),1);b.inputs[1].default_value=.34
    l=bpy.data.lights.new('s','SUN');l.energy=1.75;l.color=lin('fff0dc');l.angle=.15;o=bpy.data.objects.new('s',l);o.rotation_euler=A.scene.sd(155,42).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o)
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;az,el=(math.radians(-22),math.radians(8)) if st else (math.radians(-28),math.radians(16))
    t=(0,0,0) if st else (0,1.22,0);d=14;p=(t[0]+math.sin(az)*math.cos(el)*d,t[1]+math.sin(el)*d,t[2]+math.cos(az)*math.cos(el)*d);a,b_=mc(p),mc(t);co.location=a;co.rotation_euler=(b_-a).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=3.05
    f=f'{OUT}/cut_{kind}.exr';sc.render.filepath=f;bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(f);i.colorspace_settings.name='Non-Color';w_,h=i.size;q=np.empty(w_*h*4,np.float32);i.pixels.foreach_get(q);q=q.reshape(h,w_,4)[::-1].copy();al=q[...,3:].clip(0,1);a=q[...,:3]/np.maximum(al,1e-3)
    a=(a*(2.51*a+.03)/(a*(2.43*a+.59)+.14)).clip(0,1);a=np.where(a<.0031,a*12.92,1.055*a**(1/2.4)-.055);l=a.mean(-1,keepdims=True);a=(l+(a-l)*1.18).clip(0,1)
    im=Image.fromarray((np.concatenate([a,al],-1)*255+.5).astype(np.uint8),'RGBA');im.save(f'{OUT}/cut_{kind}.png');print('cut',kind,im.getbbox(),flush=True)
if __name__=='__main__':
    px,spp=map(int,sys.argv[1].split(','))
    for k in sys.argv[2:]:one(k,px,spp)
