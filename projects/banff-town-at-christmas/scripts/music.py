import numpy as np, soundfile as sf, sys
sr=44100; bpm=76; beat=60/bpm; bar=4*beat
dur=float(sys.argv[2]); out=sys.argv[1]
N=int(sr*dur)+sr; L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def f(m): return 440*2**((m-69)/12)
def add(sig,t,pan=0.5,amp=1.0):
    i=int(t*sr); j=min(N,i+len(sig)); s=sig[:j-i]*amp
    L[i:j]+=s*(1-pan); R[i:j]+=s*pan
def epiano(m,d):
    n=int(sr*(d+1.5)); t=np.arange(n)/sr; fr=f(m)
    s=np.sin(2*np.pi*fr*t)+0.35*np.sin(2*np.pi*2*fr*t)*np.exp(-t*3)+0.1*np.sin(2*np.pi*3*fr*t)*np.exp(-t*5)
    env=np.minimum(t/0.01,1)*np.exp(-t*1.2); return s*env
def bell(m):
    n=int(sr*3); t=np.arange(n)/sr; fr=f(m)
    s=np.sin(2*np.pi*fr*t)+0.4*np.sin(2*np.pi*2.76*fr*t)*np.exp(-t*4)+0.2*np.sin(2*np.pi*5.4*fr*t)*np.exp(-t*7)
    return s*np.minimum(t/0.003,1)*np.exp(-t*1.6)
def pad(ms,d):
    n=int(sr*d); t=np.arange(n)/sr; s=np.zeros(n)
    for m in ms:
        for det in (-0.08,0.08): s+=np.sin(2*np.pi*f(m+det)*t)
    a=np.minimum(t/1.2,1)*np.minimum((d-t)/1.2,1); return s*np.clip(a,0,1)
def bass(m,d):
    n=int(sr*d); t=np.arange(n)/sr; s=np.sin(2*np.pi*f(m)*t)+0.2*np.sin(2*np.pi*2*f(m)*t)
    return s*np.minimum(t/0.02,1)*np.exp(-t*0.8)
# D major: D Bm G A / G D Em A
progs=[[(50,[62,66,69]),(47,[62,66,71]),(43,[62,67,71]),(45,[61,64,69])],
       [(43,[62,67,71]),(50,[62,66,69]),(40,[62,67,71]),(45,[61,64,67])]]
scale=[74,76,78,81,83,86]
t=0.0; k=0
while t<dur-bar:
    prog=progs[(k//4)%2]; root,ch=prog[k%4]
    add(pad(ch,bar+0.4),t,0.5,0.05)
    add(bass(root,bar),t,0.5,0.10)
    for b in range(4):   # gentle broken chord
        m=ch[[0,1,2,1][b]]; add(epiano(m,beat),t+b*beat,0.35+0.1*b,0.05)
    if (k//8)%2==1 or k%2==0:   # sparse bell melody
        for b in rng.choice(8,size=3,replace=False):
            cands=[x for x in scale if (x-ch[0])%12 in [(c-ch[0])%12 for c in ch]] or scale
            add(bell(int(rng.choice(cands))),t+b*beat/2,0.6,0.035)
    t+=bar; k+=1
mix=np.stack([L,R],1)[:int(sr*dur)]
# simple reverb-ish: feedback delays
for dl,g in ((0.031,0.3),(0.047,0.25),(0.071,0.2),(0.113,0.15)):
    d=int(dl*sr); mix[d:]+=g*mix[:-d]
fade=int(sr*4); mix[:fade]*=np.linspace(0,1,fade)[:,None]; mix[-fade*2:]*=np.linspace(1,0,fade*2)[:,None]
mix/=np.max(np.abs(mix))*1.12
sf.write(out,mix.astype(np.float32),sr)
print('ok',out,dur)
