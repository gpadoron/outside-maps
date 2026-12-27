"""Stops the run when a file the app needs is missing or can't be read, so that the last good version stays on the air.   python tools/check.py <site folder> <cells>"""
import sys,os,glob,gzip,struct,time
S=sys.argv[1]; bad=[]
for c in sys.argv[2].split(','):
    try:
        b=gzip.open(f'{S}/f/{c}.bin').read(); h='<4sBBBBIHhhII'; m,v,nx,ny,nt,t0,dh,la,lo,run,made=struct.unpack(h,b[:struct.calcsize(h)])
        assert m==b'OTVF' and v==2 and f'{la}_{lo}'==c and len(b)==struct.calcsize(h)+nt*(2*nx*ny+3*11*11),'content'
        assert time.time()-run<24*3600,'model run is %.0f hours old'%((time.time()-run)/3600)
    except Exception as e: bad.append(f'{c}: {e!r}')
for d,n in (('m1',70),('e1',40)):
    w=glob.glob(f'{S}/{d}/*/*.webp'); bad+=[f for f in w if open(f,'rb').read(12)[8:]!=b'WEBP'] + ([f'{d}: only {len(w)} tiles'] if len(w)<n else [])
if bad: sys.exit('NOT PUBLISHED\n'+'\n'.join(bad))
print('all files are there')
