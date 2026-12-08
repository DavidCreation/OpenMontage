"""Download the Unsplash photos listed in artifacts/shots.txt into assets/images/raw/."""
import os, sys, urllib.request
P=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
out=os.path.join(P,'assets','images','raw'); os.makedirs(out,exist_ok=True)
seen=set(); bad=[]
for line in open(os.path.join(P,'artifacts','shots.txt')):
    parts=line.strip().split('|')
    if len(parts)<3 or not parts[2] or parts[1] in seen: continue
    sid,photo=parts[1],parts[2]; seen.add(sid)
    dst=os.path.join(out,sid+'.jpg')
    if os.path.exists(dst) and os.path.getsize(dst)>50000: continue
    url=f'https://images.unsplash.com/{photo}?ixlib=rb-4.1.0&q=85&fm=jpg&crop=entropy&cs=srgb&w=2560'
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=60) as r, open(dst,'wb') as f: f.write(r.read())
        print('ok',sid)
    except Exception as e:
        bad.append(sid); print('FAILED',sid,e)
print(f'{len(seen)-len(bad)} of {len(seen)} photos ready')
sys.exit(1 if bad else 0)
