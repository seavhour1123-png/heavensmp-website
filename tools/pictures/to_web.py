"""Finished renders in out/ -> cut and small .webp pictures in out/web/ (copy them to img/ when they look right)."""
import os,numpy as np
from PIL import Image
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','');W=O+'web/';os.makedirs(W,exist_ok=True)
def sv(im,n,q=86):im.save(W+n+'.webp',quality=q,method=6);print(n,im.size,os.path.getsize(W+n+'.webp')//1000,'KB')
def cut(f,least=14):a=Image.open(O+f+'.png').convert('RGBA');return a.crop(a.getchannel('A').point(lambda v:255 if v>least else 0).getbbox())
def high(a,h):return a.resize((round(a.width*h/a.height),h),Image.LANCZOS) if a.height>h else a
def inside(a,w,h):s=min(w/a.width,h/a.height,1);return a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS)
there=lambda f:os.path.exists(O+f+'.png')
for k in('heaven','arktitep','tevada','warrior','avatar'):
    c='cut_'+('star' if k=='heaven' else k)
    if there('box_'+k):b=cut('box_'+k,10);sv(high(b,round(b.height*1000/b.width) if k=='heaven' else 560),'box-'+k)
    if there(c):sv(high(cut(c,0),520 if k=='heaven' else 440),'big-'+k)
for n in('start','set','chest'):
    if there('pk_'+n):sv(high(cut('pk_'+n),520),'pk-'+n)
if there('cloudbank'):                       # the clouds end in white, so they can stand on a white page
    c=Image.open(O+'cloudbank.png');c=c.crop((0,c.getbbox()[1],c.width,c.height));q=np.array(c).astype(float);h=q.shape[0];t=np.clip((np.arange(h)/h-.30)/.5,0,1)[:,None,None];q[...,:3]=q[...,:3]*(1-t)+255*t;sv(Image.fromarray(q.astype(np.uint8),'RGBA'),'clouds',84)
for n in('keys','gear','pets','petpack'):
    if there(n):sv(Image.open(O+n+'.png').convert('RGB'),n,84)
if there('cut_gear'):sv(high(cut('cut_gear',0),440),'big-gear')
for n in('allay','parrot','bee','wolf','fox','axolotl','breeze','knight','seraph','archangel'):
    if there('pet_'+n):sv(inside(cut('pet_'+n,8),330,350),'pet-'+n,88)
