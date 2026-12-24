"""Joins the five camera flights to one film without an end: the last picture goes softly into the first one.
   python3 film.py <folder with <clip>_NNN.png> <img folder> [--only x265]   (24 pictures in a second, every scene 77 pictures, 12 for the soft change)"""
import sys,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
CLIPS=['citadel','river','monument','lamps2','lake'];N,F=77,12
# middle of the part that phones see, at the start and at the end of every flight (0..1 of the width)
MID=dict(citadel=(.6,.62),river=(.56,.56),monument=(.64,.66),lamps2=(.5,.5),lake=(.5,.5))
src,out=sys.argv[1:3]
def pic(c,i):return np.asarray(Image.open(f'{src}/{c}_{i:03d}.png').convert('RGB'),np.float32)
def crop(c,i,w,h,W):
    a,b=MID[c];t=i/88;t=t*t*(3-2*t);x=int(round(np.clip((a+(b-a)*t)*W-w/2,0,W-w)));return x
def frame(k):
    s,i=k//N,k%N+F;c=CLIPS[s]
    def two(c,i):
        a=pic(c,i);H,W=a.shape[:2];w=int(round(H*.8/2)*2);x=crop(c,i,w,H,W);return a,a[:,x:x+w]
    A=two(c,i)
    if i>=N:
        B=two(CLIPS[(s+1)%5],i-N);w=(i-N+.5)/F;w=w*w*(3-2*w);A=[p*(1-w)+q*w for p,q in zip(A,B)]
    return [np.clip(p+.5,0,255).astype(np.uint8) for p in A]
def enc(name,w,h,args,ext):
    return ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-',*args,'-force_key_frames',','.join(f'{i*N/24:.6f}' for i in range(5)),'-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-an',f'{out}/{name}.{ext}']
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex:R=list(ex.map(frame,range(5*N)))
    big,ph=np.stack([r[0] for r in R]),np.stack([r[1] for r in R])
    Image.fromarray(big[0]).save(f'{out}/film.webp',quality=80,method=6);Image.fromarray(ph[0]).save(f'{out}/film-phone.webp',quality=80,method=6)
    s=Image.new('RGB',(5*176,99))
    for i,c in enumerate(CLIPS):s.paste(Image.fromarray(pic(c,44).astype(np.uint8)).resize((176,99),Image.LANCZOS),(i*176,0))
    s.save(f'{out}/scn.webp',quality=78,method=6);print('film',big.shape,ph.shape)
    Q=[a.split('=') for a in sys.argv[3:]];Q=dict(Q);preset=Q.get('preset','slow');vp=Q.get('vp','1');kb=int(Q.get('big',1150)),int(Q.get('phone',620))
    J=[]
    for name,a,b in(('film',big,kb[0]),('film-phone',ph,kb[1])):
        n,h,w,_=a.shape;raw=a.tobytes()
        J.append((['-c:v','libx264','-preset',preset,'-profile:v','high','-b:v',f'{b}k','-maxrate',f'{b*2}k','-bufsize',f'{b*3}k','-tune','film','-g','77','-movflags','+faststart'],name,w,h,'mp4',raw))
        if vp=='1':J.append((['-c:v','libvpx-vp9','-b:v',f'{int(b*.72)}k','-maxrate',f'{int(b*1.5)}k','-g','77','-row-mt','1','-tile-columns','1','-cpu-used',Q.get('cpu','2'),'-deadline','good','-auto-alt-ref','1','-lag-in-frames','25'],name,w,h,'webm',raw))
    def run(j):
        args,name,w,h,ext,raw=j;log=f'{src}/2p-{name}-{ext}'
        for p in('1','2'):
            c=enc(name,w,h,[*args,'-pass',p,'-passlogfile',log],ext)
            if p=='1':c=c[:-1]+['-f','null','/dev/null']
            subprocess.run(c,input=raw,check=True)
        return name+'.'+ext,os.path.getsize(f'{out}/{name}.{ext}')//1024
    with ThreadPoolExecutor(4) as ex:print(list(ex.map(run,J)))
