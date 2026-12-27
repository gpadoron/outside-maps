"""Forecast cells for the spoken map film. One run of ECMWF open data (0.25 degree, CC BY 4.0) -> one small file for every 5 x 5 degree cell.
   python cells.py <out folder> [--run YYYYMMDDHH] [--cells lat_lon,lat_lon | --all]      cell name = south-west corner, e.g. 30_30, -35_-70
File, gzip, little endian: 'OTVF' u8 version=2 u8 nx=21 u8 ny=21 u8 nt  u32 first time (epoch s)  u16 hours between times  i16 south lat  i16 west lon  u32 model run (epoch s) u32 made (epoch s)
then planes, each byte = difference to the same place one time earlier (mod 256): rain nt*ny*nx (255*sqrt(mm in 3 h/20)), cloud nt*ny*nx (0..255), height of the snow line nt*11*11 ((m+400)/25: where the wet-bulb temperature is 0.5 C, half snow and half rain, the app's ski formula: 6.5 C a km, same humidity), wind u and v nt*11*11 (m/s*3+128).
Rows go north to south. Nothing is written when a check fails."""
import sys,json,os,gzip,struct,time,urllib.request,urllib.error,argparse,numpy as np,eccodes as ec
from datetime import datetime,timedelta,timezone
from concurrent.futures import ThreadPoolExecutor
B='https://storage.googleapis.com/ecmwf-open-data'; W=('tp','tcc','10u','10v','2t','2d'); STEP=3; NT=41
def get(u,r=None,tries=6):
    for a in range(tries):
        try:
            q=urllib.request.Request(u)
            if r: q.add_header('Range','bytes=%d-%d'%r)
            return urllib.request.urlopen(q,timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: raise
            err=e
        except Exception as e: err=e
        time.sleep(1+2*a)
    raise err
def url(run,s,x):
    for st in ('oper','scda'):
        yield f'{B}/{run[:8]}/{run[8:]}z/ifs/0p25/{st}/{run}0000-{s}h-{st}-fc.{x}'
def base(run,s):
    for u in url(run,s,'index'):
        try: return u[:-5],get(u).decode()
        except urllib.error.HTTPError: pass
    return None
def newest(last):
    t=datetime.now(timezone.utc).replace(minute=0,second=0,microsecond=0); t-=timedelta(hours=t.hour%6)
    for k in range(10):
        r=(t-timedelta(hours=6*k)).strftime('%Y%m%d%H')
        if base(r,last): return r
    raise SystemExit('no complete model run found')
def field(a):
    s,u,j=a; h=ec.codes_new_from_message(get(u+'grib2',(j['_offset'],j['_offset']+j['_length']-1)))
    try:
        assert ec.codes_get(h,'latitudeOfFirstGridPointInDegrees')==90 and ec.codes_get(h,'Ni')==1440
        lo=ec.codes_get(h,'longitudeOfFirstGridPointInDegrees'); v=ec.codes_get_values(h).reshape(721,1440)
    finally: ec.codes_release(h)
    return s,j['param'],np.roll(v,int(round(((lo+180)%360)*4)),axis=1).astype('f4')          # column 0 = 180 W
def wet(t,rh): return t*np.arctan(.151977*np.sqrt(rh+8.313659))+np.arctan(t+rh)-np.arctan(rh-1.676331)+.00391838*rh**1.5*np.arctan(.023101*rh)-4.686035      # Stull
def snowline(T,Td,H):
    f=lambda x:np.exp(17.625*x/(243.04+x)); rh=np.clip(100*f(np.minimum(Td,T))/f(T),5,100); R=np.arange(5,101.); x=np.arange(-5,20,.02)
    dry=np.array([x[np.argmin(abs(wet(x,q)-.5))] for q in R]); return H+(T-np.interp(rh,R,dry).astype('f4'))/.0065
def main():
    p=argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('--run'); p.add_argument('--cells',default=''); p.add_argument('--all',action='store_true'); a=p.parse_args(); t0=time.time()
    last=(NT)*STEP; run=a.run or newest(last); r0=datetime.strptime(run,'%Y%m%d%H').replace(tzinfo=timezone.utc); S=[s*STEP for s in range(NT+1)]
    with ThreadPoolExecutor(12) as ex:
        ix=list(ex.map(lambda s:(s,base(run,s)),S)); assert all(b for _,b in ix),'run not complete'
        J=[(s,b[0],j) for s,b in ix for j in map(json.loads,b[1].splitlines()) if j['levtype']=='sfc' and (j['param'] in W or s==0 and j['param']=='z')]
        D={w:np.zeros((NT+1,721,1440),'f4') for w in W}; D['z']=np.zeros((1,721,1440),'f4'); got=set()
        for s,w,v in ex.map(field,J): D[w][s//STEP]=v; got.add((s,w))
    miss=[(s,w) for s in S for w in W if (s,w) not in got and not (s==0 and w=='tp')]; assert not miss,('missing',miss[:5])
    print('run',run,len(got),'fields',round(time.time()-t0),'s',flush=True)
    assert (0,'z') in got,'no heights'; tp=np.maximum(np.diff(D['tp'],axis=0)*1000,0)               # mm in the 3 hours before each time
    mid=lambda x:np.concatenate([(x[:-1]+x[1:])/2,x[-1:]])                                                      # around the time itself
    tp=mid(tp); H=D['z'][0]/9.80665; T,Td=D['2t'][1:]-273.15,D['2d'][1:]-273.15; line=snowline(T,Td,H); assert 8000<H.max()+3000<12000 and np.isfinite(line).all() and -95<T.min() and T.max()<62,'heights or temperatures out of range'; tcc=D['tcc'][1:]; tcc=tcc/100 if tcc.max()>1.5 else tcc; u,v=D['10u'][1:],D['10v'][1:]
    assert tp.max()<400 and 0<=tcc.min() and tcc.max()<=1.001 and abs(u).max()<90 and np.isfinite(tp).all(),'values out of range'
    b=lambda x:np.clip(np.round(x),0,255).astype('u1'); R,C,N,U,V=b(255*np.sqrt(tp/20)),b(255*tcc),b((line+400)/25),b(u*3+128),b(v*3+128)
    cells=[(la,lo) for la in range(-60,80,5) for lo in range(-180,180,5)] if a.all else [tuple(map(int,c.split('_'))) for c in a.cells.split(',')]
    os.makedirs(a.out,exist_ok=True); made=int(time.time()); size=[]
    for la,lo in cells:
        i=(90-(la+5))*4; k=((lo+180)*4+np.arange(21))%1440; ii=np.arange(i,i+21)
        P=[x[:,ii][:,:,k] for x in (R,C)]+[x[:,ii[::2]][:,:,k[::2]] for x in (N,U,V)]
        raw=b''.join(np.diff(x.astype('i2'),axis=0,prepend=0).astype('u1').tobytes() for x in P)
        h=struct.pack('<4sBBBBIHhhII',b'OTVF',2,21,21,NT,int(r0.timestamp())+STEP*3600,STEP,la,lo,int(r0.timestamp()),made); z=gzip.compress(h+raw,9,mtime=0)
        open(f'{a.out}/{la}_{lo}.bin','wb').write(z); size.append(len(z))
    json.dump(dict(run=run,made=made,cells=len(cells),bytes=sum(size)),open(a.out+'/index.json','w'))
    print(len(cells),'cells, mean %.1f KB, largest %.1f KB, all %.1f MB'%(np.mean(size)/1024,max(size)/1024,sum(size)/2**20),round(time.time()-t0),'s')
if __name__=='__main__': main()
