"""Glow, sun rays, stars and colours after the render."""
import numpy as np,sys,json
from PIL import Image,ImageFilter
import bpy
from colors import lin
def load(p):
    i=bpy.data.images.load(p);i.colorspace_settings.name='Non-Color';w,h=i.size;a=np.empty(w*h*4,np.float32);i.pixels.foreach_get(a);return a.reshape(h,w,4)[::-1,:,:3].copy()
def rs(a,w,h,m=Image.BILINEAR):return np.stack([np.array(Image.fromarray(a[...,i].astype(np.float32)).resize((w,h),m)) for i in range(a.shape[2])],-1)
def blur(a,r):
    h,w=a.shape[:2];k=max(1,int(r/3));b=rs(a,max(2,w//k),max(2,h//k),Image.BOX)
    for ax in(0,1):
        n=7;ker=np.exp(-np.linspace(-2,2,n)**2);ker/=ker.sum();b=sum(kk*np.roll(np.pad(b,((n,n),(n,n),(0,0)),mode='edge'),i-n//2,ax)[n:-n,n:-n] for i,kk in enumerate(ker))
    return rs(b,w,h,Image.BICUBIC).clip(0)
def go(name,out=None,dr='out'):
    s=json.load(open(f'{dr}/{name}.json'));z=np.load(f'{dr}/{name}.npz');a=load(__import__('os').path.abspath(f'{dr}/{name}.exr'));h,w=a.shape[:2]
    D=np.array(Image.fromarray(z['D']).filter(ImageFilter.MinFilter(1)).resize((w,h),Image.NEAREST));D=blur(D[...,None],4)[...,0]
    sky=(D>3500).astype(np.float32);sx,sy,sf=z['sun'];sy=1-sy
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);dx=(xx/w-sx)*w/h;dy=yy/h-sy;r=np.hypot(dx,dy)
    if sf>0:
        # god rays
        sm=rs((np.minimum(a,3)*sky[...,None]*np.exp(-r*2.5)[...,None]),w//4,h//4,Image.BOX);H,Wd=sm.shape[:2];ac=np.zeros_like(sm);Y,X=np.mgrid[0:H,0:Wd].astype(np.float32);px,py=sx*Wd,sy*H
        for i in range(48):
            t=1-i/48*.85;u=(px+(X-px)*t).round().astype(int);v=(py+(Y-py)*t).round().astype(int);ok=(u>=0)&(v>=0)&(u<Wd)&(v<H);q=np.zeros_like(sm);q[ok]=sm[v[ok],u[ok]];ac+=q*(.97**i)
        a+=rs(ac/48,w,h,Image.BICUBIC).clip(0)*s.get('rays',.8)
    if s.get('stars'):
        rg=np.random.default_rng(len(name)*7+3);m=np.zeros((h,w),np.float32);n=int(900*(w/1200)**.5);b=max(1,round(w/900))
        for y_,x_,v,q in zip(rg.integers(0,h-4,n),rg.integers(0,w-4,n),rg.power(.35,n)*0+rg.random(n)**4*1.5+.12,rg.random(n)):
            k=b+(q>.93);m[y_:y_+k,x_:x_+k]=np.maximum(m[y_:y_+k,x_:x_+k],v)
        a+=(m*(sky>.999)*np.clip(1.1-yy/h*1.1,0,1)*s['stars'])[...,None]*np.array([.92,.96,1.1],np.float32)
    a*=s.get('ex',1);br=np.maximum(a-1,0);br=np.minimum(br,8);a+=s.get('bloom',.35)*(blur(br,w/160)*.5+blur(br,w/45)*.35+blur(br,w/14)*.25)
    # ACES-ish
    a=(a*(2.51*a+.03)/(a*(2.43*a+.59)+.14)).clip(0,1);a=np.where(a<.0031,a*12.92,1.055*a**(1/2.4)-.055)
    l=a.mean(-1,keepdims=True);a=l+(a-l)*s.get('sat',1.12)
    a*=1-.28*np.clip(np.hypot((xx/w-.5)*1.1,yy/h-.5)-.3,0,1)[...,None]*1.6
    im=Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2,45,2));im.save(out or f'{dr}/{name}.png');return im
if __name__=='__main__':
    for n in sys.argv[1:]:go(n)
