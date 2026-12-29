import subprocess,urllib.request,urllib.error,hashlib,gzip,json,struct,random,glob,os
from concurrent.futures import ThreadPoolExecutor
B='https://gpadoron.github.io/outside-maps/'
def get(p):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(B+p,headers={'User-Agent':'Outside'}),timeout=30).read()
        except urllib.error.HTTPError as e: r=e.code
        except Exception as e: r=repr(e)
    return r
def many(ps):
    with ThreadPoolExecutor(12) as x: return list(zip(ps,x.map(get,ps)))
same=lambda p,b:isinstance(b,bytes) and b==open(p,'rb').read()
old=open('tools/old_tiles.txt').read().split(); r=many(old); print('Israel tiles',sum(same(p,b) for p,b in r),'of',len(old),[(p,b if isinstance(b,int) else 'other') for p,b in r if not same(p,b)][:5])
new=random.sample(sorted(glob.glob('m1/*/*.webp')+glob.glob('e1/*/*.webp')),400); r=many(new); print('other tiles',sum(same(p,b) for p,b in r),'of',len(new))
print('index',get('f/index.json')[:200])
cells=[f'f/{a}_{o}.bin' for a in range(-60,80,5) for o in range(-180,180,5)]; ok=0; runs=set()
for p,b in many(cells):
    if isinstance(b,bytes):
        d=gzip.decompress(b); h='<4sBBBBIHhhII'; m,v,nx,ny,nt,t0,dh,la,lo,run,made=struct.unpack(h,d[:struct.calcsize(h)]); ok+=(m==b'OTVF' and p==f'f/{la}_{lo}.bin'); runs.add(run)
print('cells',ok,'of',len(cells),'model run',runs)
rows=[l.rstrip('\n').split('\t') for l in gzip.decompress(get('b/he.tsv.gz')).decode().splitlines()]; names=sorted({x[3] for x in rows})
r=many([f'b/he/{n}.ogg' for n in names]); print('Hebrew sentences',len(rows),'sounds right',sum(isinstance(b,bytes) and hashlib.sha1(b).hexdigest()[:16]==p[5:21] for p,b in r),'of',len(names))
for l in ('en','de','es','it'): b=get(f'b/{l}.tsv.gz'); print(l,len(b) if isinstance(b,bytes) else b)
