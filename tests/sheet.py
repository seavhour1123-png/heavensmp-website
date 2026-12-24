"""Put pictures from tests/out side by side: python3 tests/sheet.py <out> <scale> <name[,y0,y1]> ..."""
import sys,os
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out','');out,k,*L=sys.argv[1:];k=float(k);P=[]
for a in L:
    n,*c=a.split(',');x=Image.open(D+n+'.png').convert('RGB')
    if c:x=x.crop((0,int(c[0]),x.size[0],min(int(c[1]),x.size[1])))
    P.append(x.resize((round(x.size[0]*k),round(x.size[1]*k)),Image.LANCZOS) if k!=1 else x)
S=Image.new('RGB',(sum(x.size[0]+12 for x in P)-12,max(x.size[1] for x in P)),'#888');X=0
for x in P:S.paste(x,(X,0));X+=x.size[0]+12
S.save(D+out+'.png');print(S.size)
