"""Stops the run when a file the app needs is missing or can't be read, so that the last good version stays on the air.   python tools/check.py <site folder>"""
import sys,os,glob,gzip,struct,time,json
S=sys.argv[1]; bad=[]; cells=[(la,lo) for la in range(-60,80,5) for lo in range(-180,180,5)]
for la0,lo0 in cells:
    c=f'{la0}_{lo0}'
    try:
        b=gzip.open(f'{S}/f/{c}.bin').read(); h='<4sBBBBIHhhII'; m,v,nx,ny,nt,t0,dh,la,lo,run,made=struct.unpack(h,b[:struct.calcsize(h)])
        assert m==b'OTVF' and v==2 and (la,lo)==(la0,lo0) and len(b)==struct.calcsize(h)+nt*(2*nx*ny+3*11*11),'content'
        assert time.time()-run<24*3600,'model run is %.0f hours old'%((time.time()-run)/3600)
    except Exception as e: bad.append(f'{c}: {e!r}')
want=json.load(open(os.path.join(os.path.dirname(__file__),'tiles.json')))      # how many tiles each folder has, written when tiles are added
for d,n in want.items():
    w=glob.glob(f'{S}/{d}/*.webp'); bad+=[f for f in w if open(f,'rb').read(12)[8:]!=b'WEBP'] + ([f'{d}: {len(w)} tiles, not {n}'] if len(w)!=n else [])
size=sum(os.path.getsize(f) for f in glob.glob(f'{S}/**/*.*',recursive=True)); print('site %.0f MB'%(size/1e6))
if size>950e6: bad.append('larger than GitHub Pages allows')
if bad: sys.exit('NOT PUBLISHED\n'+'\n'.join(bad[:40]))
print('all files are there')
