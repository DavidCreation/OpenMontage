import json,re,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/kokoro/kokoro-v1.0.onnx','/home/user/kokoro/voices-v1.0.bin')
P='/home/user/davidcreation/openmontage/projects/banff-town-at-christmas/assets/audio/'
tot=0
for s in json.load(open('scenes.json')):
    parts=[]
    for sent in re.split(r'(?<=[.!?])\s+',s['text']):
        a,sr=k.create(sent,voice='am_onyx',speed=0.88,lang='en-us')
        parts+= [a, np.zeros(int(sr*0.6),dtype=a.dtype)]
    a=np.concatenate(parts[:-1])
    fn=f"{P}scene-{s['n']:02d}.wav"; sf.write(fn,a,sr); d=len(a)/sr; tot+=d; print(fn[-12:],round(d,1),flush=True)
print('total',round(tot))
