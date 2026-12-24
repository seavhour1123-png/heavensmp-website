"""Sky, moon, lights, camera, floating sparks and the render itself."""
import sys,os,json,math,time,numpy as np
import bpy,mesh
from colors import lin
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wc
def mc(p):return Vector((p[0],-p[2],p[1]))
def sd(az,el):az,el=math.radians(az),math.radians(el);return mc((math.sin(az)*math.cos(el),math.sin(el),-math.cos(az)*math.cos(el)))
M=None
def setup(s,W,Hh,spp):
    sc=bpy.context.scene
    for o in list(sc.objects):
        if not o.get('keep'):bpy.data.objects.remove(o,do_unlink=True)
    sc.render.engine='CYCLES';c=sc.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=2;c.transparent_max_bounces=8;c.sample_clamp_indirect=3;c.sample_clamp_direct=0;c.caustics_reflective=False;c.caustics_refractive=False;c.use_light_tree=True
    sc.render.use_persistent_data=True;sc.render.resolution_x=W;sc.render.resolution_y=Hh;sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='16'
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;Nn=w.node_tree.nodes;L=w.node_tree.links;bg=Nn['Background']
    def mt(op,a,b=None,cc=None):
        x=Nn.new('ShaderNodeMath');x.operation=op
        for i,v in enumerate((a,b,cc)):
            if v is None:continue
            if isinstance(v,(int,float)):x.inputs[i].default_value=v
            else:L.new(v,x.inputs[i])
        return x.outputs[0]
    tc=Nn.new('ShaderNodeTexCoord').outputs['Generated'];se=Nn.new('ShaderNodeSeparateXYZ');L.new(tc,se.inputs[0]);r=Nn.new('ShaderNodeValToRGB');L.new(mt('MULTIPLY_ADD',se.outputs[2],.5,.5),r.inputs[0])
    e=r.color_ramp.elements;st=s['sky'];be=s.get('below',st[1]);Q=[(0,be),(.42,be),(.5,st[0]),(.58,st[1]),(.8,st[2])]
    e[0].position,e[1].position=Q[0][0],Q[-1][0];e[0].color=(*lin(Q[0][1]),1);e[1].color=(*lin(Q[-1][1]),1)
    for q,h in Q[1:-1]:x=e.new(q);x.color=(*lin(h),1)
    L.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=s.get('skyk',1)
    d=sd(*s['moon']);mesh.setfog(M,dict(s,sun=(0,0,0,s['mcol'])),d)
    gl,ds=mesh.sunglow(Nn,L,tc,1);Nn['SUNDIR'].inputs[1].default_value=d
    # square moon with a few darker squares
    rt=d.cross(Vector((0,0,1))).normalized();up=rt.cross(d)
    def dot(v):x=Nn.new('ShaderNodeVectorMath');x.operation='DOT_PRODUCT';L.new(tc,x.inputs[0]);x.inputs[1].default_value=v;return x.outputs['Value']
    k=s.get('msize',.052);a=mt('DIVIDE',dot(rt),ds);b=mt('DIVIDE',dot(up),ds)
    ins=mt('MULTIPLY',mt('MULTIPLY',mt('LESS_THAN',mt('ABSOLUTE',a),k),mt('LESS_THAN',mt('ABSOLUTE',b),k)),mt('GREATER_THAN',ds,0))
    cb=Nn.new('ShaderNodeCombineXYZ');L.new(mt('FLOOR',mt('MULTIPLY',a,3.5/k)),cb.inputs[0]);L.new(mt('FLOOR',mt('MULTIPLY',b,3.5/k)),cb.inputs[1]);wn=Nn.new('ShaderNodeTexWhiteNoise');wn.noise_dimensions='3D';L.new(cb.outputs[0],wn.inputs[0])
    mo=mt('MULTIPLY',ins,mt('MULTIPLY',mt('SUBTRACT',1,mt('MULTIPLY',mt('LESS_THAN',wn.outputs[0],.24),.45)),s.get('mk',5)))
    sc2=Nn.new('ShaderNodeVectorMath');sc2.operation='SCALE';sc2.inputs[0].default_value=[q*s.get('gl',.4) for q in lin(s['mcol'])];L.new(mt('ADD',mo,gl),sc2.inputs['Scale'])
    bg2=Nn.new('ShaderNodeBackground');L.new(sc2.outputs[0],bg2.inputs[0]);ad=Nn.new('ShaderNodeAddShader');L.new(bg.outputs[0],ad.inputs[0]);L.new(bg2.outputs[0],ad.inputs[1]);L.new(ad.outputs[0],Nn['World Output'].inputs[0]);w.cycles.sampling_method='NONE'
    l=bpy.data.lights.new('moon','SUN');l.energy=s['key'][2];l.color=lin(s['key'][3]);l.angle=math.radians(2);o=bpy.data.objects.new('moon',l);o.rotation_euler=sd(*s['key'][:2]).to_track_quat('Z','Y').to_euler();o.visible_glossy=False;sc.collection.objects.link(o)
    for q in s.get('lamps',()):   # soft colour lights: (point, energy, colour, size)
        l=bpy.data.lights.new('p','POINT');l.energy=q[1];l.color=lin(q[2]);l.shadow_soft_size=q[3];l.cycles.is_caustics_light=False;o=bpy.data.objects.new('p',l);o.location=mc(q[0]);o.visible_glossy=False;sc.collection.objects.link(o)
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
    p,t=mc(s['cam']),mc(s['at']);co.location=p;co.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.clip_end=5000;cam.angle=math.radians(s.get('fov',68))
    if s.get('ortho'):cam.type='ORTHO';cam.ortho_scale=s['ortho']
    if s.get('dof'):cam.dof.use_dof=True;cam.dof.focus_distance=s['dof'][0];cam.dof.aperture_fstop=s['dof'][1]
    M[0].node_tree.nodes['EM'].outputs[0].default_value=s.get('em',1)
    if s.get('part'):
        n,col,em,size,box,seed=s['part'];rg=np.random.default_rng(seed);f=(t-p).normalized();rr=f.cross(Vector((0,0,1))).normalized();uu=rr.cross(f)
        O=mesh.Out();dd=rg.uniform(*box,n);th=math.tan(cam.angle/2);X=rg.uniform(-1,1,n)*th*dd;Y=rg.uniform(-1,1,n)*th*dd*Hh/W
        q=np.array([p+f*float(a)+rr*float(b)+uu*float(c) for a,b,c in zip(dd,X,Y)]);mcq=np.c_[q[:,0],q[:,2],-q[:,1]]
        sz=(rg.uniform(.5,1.2,(n,1))*size)*np.stack([rg.uniform(.5,1,n),rg.uniform(.5,1,n),rg.uniform(.5,1,n)],1);cl=np.array([lin(c) for c in col])[rg.integers(0,len(col),n)]
        O.add(np.c_[mcq-sz/2,mcq+sz/2],range(6),cl,np.c_[np.full(n,em),np.zeros((n,2))]);O.mesh('part',M[0])
def render(s,name,W,H,spp,out='out'):
    sc=bpy.context.scene;t=time.time();sc.render.filepath=os.path.abspath(f'{out}/{name}.exr');bpy.ops.render.render(write_still=True)
    dg=bpy.context.evaluated_depsgraph_get();co=sc.camera;cam=co.data;fr=[co.matrix_world@v for v in cam.view_frame(scene=sc)];o=co.matrix_world.translation
    gw,gh=240,240*H//W;D=np.full((gh,gw),4000,np.float32);tr,br,bl,tl=fr
    if not s.get('ortho'):
        for j in range(gh):
            for i in range(gw):
                u,v=(i+.5)/gw,(j+.5)/gh;q=tl.lerp(tr,u).lerp(bl.lerp(br,u),v);h=sc.ray_cast(dg,o,(q-o).normalized())
                if h[0]:D[j,i]=(h[1]-o).length
    k=wc(sc,co,o+sd(*s['moon'])*1000);np.savez(f'{out}/{name}.npz',D=D,sun=np.array(k));json.dump(s,open(f'{out}/{name}.json','w'));print(name,'rendered',round(time.time()-t,1),'s',flush=True)
