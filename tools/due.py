"""Is there a newer model run than the one on the site?   python tools/due.py <address of the site>      prints due=yes or due=no for the workflow
GitHub starts scheduled workflows late or not at all, so the workflow is asked for often, and this look (a few seconds) stops it when there is nothing new."""
import sys,json,time,urllib.request,urllib.error
from datetime import datetime,timedelta,timezone
B='https://storage.googleapis.com/ecmwf-open-data'; LAST=123      # the last hour that tools/cells.py needs
def get(u,tries=3):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Outside'}),timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(3)
    return None
try: have=json.loads(get(sys.argv[1].rstrip('/')+'/f/index.json?%d'%time.time()))['run']
except Exception: have=''
t=datetime.now(timezone.utc).replace(minute=0,second=0,microsecond=0); t-=timedelta(hours=t.hour%6); new=''
for k in range(5):
    r=(t-timedelta(hours=6*k)).strftime('%Y%m%d%H')
    if r<=have: break
    if any(get(f'{B}/{r[:8]}/{r[8:]}z/ifs/0p25/{s}/{r}0000-{LAST}h-{s}-fc.index') for s in ('oper','scda')): new=r; break
print('on the site:',have or 'nothing',' newest complete run:',new or 'the same',file=sys.stderr); print('due='+('yes' if new else 'no'))
