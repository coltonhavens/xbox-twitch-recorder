import sys,json,subprocess,numpy as np
g=sys.argv[1]; C=json.load(open(f'cfg_{g}.json')); TL=json.load(open(f'{g}/timeline.json'))
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"{g}/full_1080p.mp4","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
db=lambda x,y:20*np.log10(np.sqrt((a[int(max(0,x)*16000):int(y*16000)]**2).mean())+1e-6)
for l in C['lines']:
    t=l.split(); s=float(t[0].split('@')[1].split('-')[0]); e=float(t[-1].split('-')[-1]); txt=' '.join(x.split('@')[0] for x in t)
    for t0,f,x,y,k in TL:
        if k=='rt' and x<=s and e<=y+.1:
            o=t0+s-x; p=t0+e-x; print(f"{o:6.1f}s voice {db(o,p):5.1f} before {db(o-2,o-.3):5.1f} after {db(p+.5,p+2):5.1f}  {f} {txt}")
print("peak",abs(a).max(),"mean",db(0,len(a)/16000))
