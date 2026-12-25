"""New photos for the website, for example screenshots from the game.
python3 photos.py <folder>    every .png or .jpg in the folder, at least 1600 x 900, becomes img/<name>.webp (big) and img/t-<name>.webp (small),
                              and its three colours go into the line "const TINT=..." of index.html.
Use names with small letters, numbers and -, like my-house.png. Then write the photo in PLACES or VIEWS in index.html."""
import sys,os,io,json,re
from PIL import Image,ImageFilter,ImageOps
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','')
def webp(im,q,limit):
    while True:
        b=io.BytesIO();im.save(b,'WEBP',quality=q,method=6)
        if b.tell()<=limit or q<=52:return b.getvalue()
        q-=4
def tint(im):s=im.resize((1,3),Image.BOX);return ''.join('%02x%02x%02x'%s.getpixel((0,y)) for y in range(3))
def make(f,name):
    im=ImageOps.fit(Image.open(f).convert('RGB'),(1600,900),Image.LANCZOS);t=im.resize((640,360),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6,45,2))
    a,b=webp(im,82,265000),webp(t,76,52000);open(W+f'img/{name}.webp','wb').write(a);open(W+f'img/t-{name}.webp','wb').write(b);print(name,len(a)//1000,'KB and',len(b)//1000,'KB');return tint(im)
if __name__=='__main__':
    d=sys.argv[1];new={}
    for f in sorted(os.listdir(d)):
        n,x=os.path.splitext(f)
        if x.lower() not in('.png','.jpg','.jpeg'):continue
        if not re.fullmatch(r'[a-z0-9-]+',n):sys.exit(f'Please give {f} a name with small letters, numbers and - only.')
        new[n]=make(os.path.join(d,f),n)
    p=W+'index.html';h=open(p,encoding='utf-8').read();i=h.index('\nconst TINT=')+1;j=h.index(';\n',i);t=json.loads(h[i+len('const TINT='):j]);t.update(new);open(p,'w',encoding='utf-8').write(h[:i]+'const TINT='+json.dumps(t,separators=(',',':'))+h[j:])
