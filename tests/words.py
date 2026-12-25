"""Words, styles and pictures of the page: is everything there, and is nothing left over?"""
import re,os
from PIL import Image
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','');s=open(W+'index.html',encoding='utf-8').read();js=s[s.index('<script>'):];html=s[:s.index('<script>')];bad=n=0
def none(what,left):
    global bad,n
    n+=1;left=sorted(left)
    if left:bad+=1;print('FAIL',what,left)
# words: English and Khmer for every place, and no word that is never used
def words(name):
    i=js.index(f'const {name}={{');t=js[i:js.index('};\n',i)];return {a or b for a,b in re.findall(r"(?:[{,\n])\s*(?:'(/\w+)'|(\w+)):(?=['\[(]|\w+=>)",t)}
km=words('KM');en=words('EN')|set(re.findall(r'data-k="(\w+)">[^<]',s))
use=set(re.findall(r'data-k="([\w/]+)"',s))|set(re.findall(r"\bT\('([\w/]+)'\)",js))|set(re.findall(r"\['(boss|hp|size|back|win|pvp|afk|dm)',",js))|set(re.findall(r"\bsp\('(\w+)'",js))|{w for t in re.findall(r"\bT\([^()]*(?:\(\))?\?'(\w+)':'(\w+)'\)",js) for w in t}|{'g'+k for k in'ctnhd'}|{'gAll','/anvil','/craft','/ec','/fly','have','low','gcE','hnE','hnN'}
none('no Khmer words:',use-km);none('no English words:',use-en);none('words that are never used:',(km|en)-use)
# styles and ids
css=s[s.index('<style>'):s.index('</style>')];rest=s[s.index('</style>'):]
none('styles that are never used:',{c for c in re.findall(r'\.([a-zA-Z][\w-]*)',re.sub(r'url\([^)]*\)|\d*\.\d+','',css)) if not re.search(r'\b'+re.escape(c)+r'\b',rest)}|{'#'+i for i in re.findall(r'#([a-zA-Z][\w-]*)(?=[^;}]*\{)',css) if f'id="{i}"' not in rest})
ids=re.findall(r'\bid="([\w-]+)"',html);none('the same id two times:',{i for i in ids if ids.count(i)>1})
ic=set(re.findall(r'<symbol id="i-(\w+)"',s));got=set(re.findall(r'#i-(\w+)"',s))|set(re.findall(r"svg\('(\w+)'\)",js))|{w for t in re.findall(r"svg\([^']*\?'(\w+)':'(\w+)'\)",js) for w in t};none('icons that are missing or never used:',ic^got)
# pictures
R=['heaven','arktitep','tevada','warrior','avatar']
im=set(re.findall(r'img/([\w-]+\.(?:webp|jpg))',s))|{t+n+'.webp' for n in re.findall(r'"([\w-]+)":"[0-9a-f]{18}"',js[js.index('const TINT='):]) for t in('','t-')}|{f'film{p}.{k}' for p in('','-phone') for k in('webm','mp4')}|{f'{p}{r}.webp' for r in R for p in('','big-','box-','key-','kit-')}|{f'pet-{i}.webp' for i in('allay','parrot','bee','wolf','fox','axolotl','breeze','knight','seraph','archangel')}|{'pk-set.webp','pk-chest.webp','big-gear.webp'};have=set(os.listdir(W+'img'))
none('pictures that are missing:',im-have);none('pictures that are never used:',have-im)
def shape(m):z=Image.open(W+'img/'+m[1]).size;return abs(z[0]/z[1]-int(m[2])/int(m[3]))>.01
# shared links: the same address everywhere, and the picture has the size that the page says
og=dict(re.findall(r'<meta property="(og:[\w:]+)" content="([^"]*)"',s));U=og['og:url'];sz=Image.open(W+'img/'+og['og:image'].split('/')[-1]).size
none('shared links:',{x for x in(re.search(r'rel="canonical" href="([^"]*)"',s)[1],og['og:image'].split('img/')[0]) if x!=U}|({sz} if sz!=(int(og['og:image:width']),int(og['og:image:height'])) else set()))
none('pictures with a wrong shape:',{m[1] for m in re.finditer(r'<img[^>]*src="img/([\w-]+\.webp)"[^>]*width="(\d+)" height="(\d+)"',s) if shape(m)})
# contacts are only Telegram, TikTok and Discord
none('phone number or mail address:',re.findall(r'(?<![\d.])(?:\+?855[ -]?|0)\d{2}[ -]?\d{3}[ -]?\d{3,4}(?![\d.])|[\w.+-]+@[\w-]+\.[a-z]{2,}(?![\w/])|\btel:|\bmailto:',s))
t=re.search(r'claude:search" content="([^"]*)"',s)[1];none('search text is too long:',[len(t)] if len(t)>=600 else [])
print('words:',n,'checks',f'{bad} FAILED' if bad else 'ALL PASS','| page',len(s.encode())//1000,'KB, pictures',round(sum(os.path.getsize(W+'img/'+f) for f in have)/1e6,2),'MB')
