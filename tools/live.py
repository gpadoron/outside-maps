"""After publishing: fetches files from the public address, as a phone would, and compares them with what was sent.   python tools/live.py <site folder> <address>
A chance sample, other files each time (all of them would be over 100 GB a month, the limit of GitHub Pages), and always the lists and the cells of Israel."""
import sys,os,glob,time,random,hashlib,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
S,B=sys.argv[1],sys.argv[2].rstrip('/'); F=[]
for d,n in (('m1',60),('e1',30),('f',60),('b',60)): a=sorted(os.path.relpath(f,S) for f in glob.glob(f'{S}/{d}/**/*.*',recursive=True)); F+=random.sample(a,min(n,len(a)))+[f for f in a if f.endswith(('.json','.gz'))]+[f'f/{c}.bin' for c in ('30_30','30_35','25_30') if d=='f']
F=sorted(set(F)); h=lambda b:hashlib.sha256(b).hexdigest()
def get(p):
    try:
        with urllib.request.urlopen(urllib.request.Request(f'{B}/{p}',headers={'User-Agent':'Outside'}),timeout=30) as r: return r.status,r.headers.get('content-type'),r.headers.get('cache-control'),r.read()
    except urllib.error.HTTPError as e: return e.code,None,None,b''
    except Exception as e: return 0,repr(e),None,b''
def bad(p): c,t,q,b=get(p); return None if c==200 and h(b)==h(open(f'{S}/{p}','rb').read()) else (p,c)
left=F
for i in range(16):                          # the network in front of the site may give the last version for up to ten minutes
    with ThreadPoolExecutor(8) as ex: left=[x[0] for x in ex.map(bad,left) if x]
    print(len(F)-len(left),'of',len(F),'files right at the public address',flush=True)
    if not left: break
    time.sleep(45)
for p in ('m1/7/76_52.webp','e1/7/76_52.webp','f/30_30.bin','s/index.json'): c,t,q,b=get(p); print(c,len(b),t,q,p)
if left: sys.exit('NOT RIGHT: '+' '.join(left[:20]))
