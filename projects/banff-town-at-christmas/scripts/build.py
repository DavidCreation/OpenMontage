"""Build Banff Christmas video. Usage: build.py <project_dir> [--preview]"""
import json, subprocess, sys, os, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P=os.path.abspath(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else os.path.join(os.path.dirname(__file__),'..')); A=f'{P}/assets'; W,H=1920,1080; FPS=30
PREVIEW='--preview' in sys.argv
FB='fonts/Inter-Bold.otf'; FM='fonts/InterDisplay-Medium.otf'
os.chdir(P)
def font(p,s): return ImageFont.truetype(p,s)
INTRO, LEAD, TAIL, OUTRO = 6.0, 1.5, 3.0, 9.0
os.makedirs(f'{A}/cards',exist_ok=True); os.makedirs(f'{P}/renders/tmp',exist_ok=True)
# ---------- cards ----------
def bg_card(path, title, lines=(), sub=None):
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):  # deep winter blue gradient
        c=int(18+30*y/H); d.line([(0,y),(W,y)],fill=(c,c+22,c+52))
    rng=np.random.default_rng(len(title))
    for _ in range(260):  # soft snowflakes
        x,y,r=rng.integers(0,W),rng.integers(0,H),rng.integers(1,4); d.ellipse([x-r,y-r,x+r,y+r],fill=(235,242,255))
    im=im.filter(ImageFilter.GaussianBlur(0.6)); d=ImageDraw.Draw(im)
    f1=font(FB,84 if len(title)<30 else 64); tw=d.textlength(title,font=f1)
    ty=330 if lines else 430
    d.text(((W-tw)/2,ty),title,font=f1,fill=(255,255,255))
    if sub:
        f2=font(FM,44); sw=d.textlength(sub,font=f2); d.text(((W-sw)/2,ty+120),sub,font=f2,fill=(255,214,150))
    f3=font(FM,48); y=ty+(220 if sub else 150)
    for ln in lines:
        lw=d.textlength(ln,font=f3); d.text(((W-lw)/2,y),ln,font=f3,fill=(225,235,250)); y+=76
    im.save(path)
cards={
 'TITLE':('Banff Town at Christmas',[],'Main Street, Hot Springs and Mountain Views'),
 'MAP':('Banff, Alberta',['About 90 minutes west of Calgary by road','In the heart of the Canadian Rockies','Inside Banff National Park, Canada’s first national park'],None),
 'ROUTE':('Today’s walk',['1.  Banff Avenue, by day and after dark','2.  Holiday events in town','3.  Banff Upper Hot Springs','4.  The Banff Gondola up Sulphur Mountain'],None),
 'CARD7':('Banff Upper Hot Springs',['About 1,585 m above sea level','Water usually 37 to 40 °C (98 to 104 °F)','Heritage bathhouse run by Parks Canada'],'On the slopes of Sulphur Mountain'),
 'CARD8':('Before you go',['Entry is first come, first served','Hours and admission change','Check the Parks Canada website before visiting'],None),
 'END':('Thanks for watching',['Dates, hours and prices change.','Please confirm with Parks Canada and','Banff & Lake Louise Tourism before you visit.'],'That Canadian Guy'),
}
for k,(t,l,s) in cards.items(): bg_card(f'{A}/cards/{k}.png',t,l,s)
# ---------- narrator overlay ----------
av=Image.open(f'{A}/cards/narrator_source.png').convert('RGBA').resize((230,230),Image.LANCZOS)
ov=Image.new('RGBA',(460,300),(0,0,0,0)); ov.alpha_composite(av,(10,0)); d=ImageDraw.Draw(ov)
f=font(FB,30); txt='That Canadian Guy'; tw=d.textlength(txt,font=f)
d.rounded_rectangle([4,236,24+tw,286],radius=12,fill=(10,20,40,170)); d.text((14,242),txt,font=f,fill=(255,255,255,255))
ov.save(f'{A}/cards/narrator_overlay.png')
# ---------- timeline ----------
shots=[l.strip().split('|') for l in open(f'{P}/artifacts/shots.txt') if l.strip()]
scenes=[]; t=INTRO
for n in range(1,13):
    a,sr=sf.read(f'{A}/audio/scene-{n:02d}.flac'); nd=len(a)/sr
    start=t; ns=start+LEAD; end=ns+nd+TAIL
    scenes.append(dict(n=n,start=start,narr_start=ns,narr_end=ns+nd,end=end,shots=[s for s in shots if int(s[0])==n])); t=end
total=t+OUTRO
json.dump(dict(total=total,intro=INTRO,outro=OUTRO,scenes=scenes),open(f'{P}/artifacts/timeline.json','w'),indent=1)
print('total',round(total,1))
# ---------- audio ----------
sr=24000; narr=np.zeros(int(total*sr)+sr)
for s in scenes:
    a,_=sf.read(f'{A}/audio/scene-{s["n"]:02d}.flac'); i=int(s['narr_start']*sr); narr[i:i+len(a)]+=a
sf.write(f'{A}/audio/narration_master.wav',narr[:int(total*sr)],sr)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{A}/audio/narration_master.wav','-i',f'{A}/music/original-theme.flac',
 '-filter_complex',
 f'[0:a]aresample=48000,loudnorm=I=-17:TP=-2:LRA=9,asplit[n1][n2];[1:a]aresample=48000,atrim=0:{total},volume=0.35[m];'
 '[m][n1]sidechaincompress=threshold=0.03:ratio=6:attack=200:release=900[md];[md][n2]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.9[out]',
 '-map','[out]','-ac','2','-c:a','pcm_s16le',f'{A}/audio/final_mix.wav'],check=True)
# ---------- video ----------
def img_for(sh):
    sid=sh[1]
    if sid.startswith('CARD'): return f'{A}/cards/{sid}.png'
    p=f'{A}/images/raw/{sid}.jpg'
    if os.path.exists(p) and not PREVIEW: return p
    return None
XF=1.0
def clip(path,dur,out,idx,label=None,illus=False):
    frames=int(round(dur*FPS)); z=['min(1+0.0006*on,1.12)','max(1.12-0.0006*on,1.0)'][idx%2]
    x=['iw/2-(iw/zoom/2)','iw/2-(iw/zoom/2)+on*0.25','iw/2-(iw/zoom/2)-on*0.25'][idx%3]
    vf=(f'scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,'
        f"zoompan=z='{z}':x='max(0,min({x},iw-iw/zoom))':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
        'eq=brightness=0.02:saturation=1.05')
    if illus:
        vf+=f",drawtext=fontfile={FM}:text='Illustrative image':fontsize=26:fontcolor=white@0.85:x=w-tw-40:y=h-th-36:shadowcolor=black@0.6:shadowx=2:shadowy=2"
    if label:
        vf+=f",drawtext=fontfile={FB}:text='{label}':fontsize=40:fontcolor=white:x=(w-tw)/2:y=(h-th)/2:box=1:boxcolor=black@0.4:boxborderw=20"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',path,'-vf',vf,'-t',f'{dur:.3f}','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],check=True)
def xfade_join(parts,durs,out):
    if len(parts)==1: os.replace(parts[0],out); return
    cmd=['ffmpeg','-y','-loglevel','error']
    for p in parts: cmd+=['-i',p]
    fc=[]; prev='[0:v]'; off=0
    for i in range(1,len(parts)):
        off+=durs[i-1]-XF; lab=f'[v{i}]'
        fc.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}{lab}'); prev=lab
    cmd+=['-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out]
    subprocess.run(cmd,check=True)
T=f'{P}/renders/tmp'; segs=[]; segd=[]
def block(name,items,length):
    # items: list of (path,label,illus); length: wall time this block must fill (before join overlap)
    n=len(items); each=(length+(n-1)*XF)/n; parts=[]
    for i,(p,lab,il) in enumerate(items):
        o=f'{T}/{name}_{i:02d}.mp4'; clip(p,each,o,i+len(segs),lab,il); parts.append(o)
    out=f'{T}/{name}.mp4'; xfade_join(parts,[each]*n,out); return out
# intro + scenes + outro, each block extended by XF so block joins overlap correctly
blocks=[('intro',[(f'{A}/cards/TITLE.png',None,False)],INTRO)]
for s in scenes:
    items=[]
    for sh in s['shots']:
        p=img_for(sh); lab=None
        if p is None: p=f'{A}/cards/MAP.png' if False else None
        if p is None:
            items.append((f'{A}/cards/TITLE.png',f'Photo {sh[1]} ({sh[3]})',False))
        else: items.append((p,None,len(sh)>4 and sh[4]=='I'))
    if s['n']==2: items.insert(0,(f'{A}/cards/MAP.png',None,False)); items.insert(2,(f'{A}/cards/ROUTE.png',None,False))
    blocks.append((f'scene{s["n"]:02d}',items,s['end']-s['start']))
blocks.append(('outro',[(f'{A}/cards/END.png',None,False)],OUTRO))
for i,(name,items,length) in enumerate(blocks):
    L=length+(XF if i<len(blocks)-1 else 0)
    segs.append(block(name,items,L)); segd.append(L); print('block',name,round(L,1),flush=True)
xfade_join(segs,segd,f'{T}/base.mp4')
# narrator overlays with fades during narration only
cmd=['ffmpeg','-y','-loglevel','error','-i',f'{T}/base.mp4','-i',f'{A}/audio/final_mix.wav']
fc=[]; prev='[0:v]'; FD=0.6
for i,s in enumerate(scenes):
    a=s['narr_start']-0.4; b=s['narr_end']+0.4; d=b-a
    cmd+=['-loop','1','-t',f'{d:.3f}','-i',f'{A}/cards/narrator_overlay.png']
    k=i+2
    fc.append(f'[{k}:v]format=rgba,fade=t=in:st=0:d={FD}:alpha=1,fade=t=out:st={d-FD:.3f}:d={FD}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]')
    fc.append(f'{prev}[o{i}]overlay=x=36:y={H-300-36}:eof_action=pass[b{i}]'); prev=f'[b{i}]'
out=f'{P}/renders/'+('preview.mp4' if PREVIEW else 'final.mp4')
cmd+=['-filter_complex',';'.join(fc),'-map',prev,'-map','1:a','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out]
subprocess.run(cmd,check=True); print('done',out)
