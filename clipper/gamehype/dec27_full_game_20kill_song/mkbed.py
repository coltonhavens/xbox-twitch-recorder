import json,subprocess,numpy as np,librosa,soundfile as sf
TL=json.load(open("timeline.json"))
def out(x):
    for t0,n,a,b,k in TL:
        if n.startswith('h'): continue
        sp=0.5 if k=="slow" else 1.0
        if a<=x<b: return t0+(x-a)/sp
end=sum(0 for _ in [0])
end=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","nomusic.mp4"],capture_output=True,text=True).stdout)
hook=[t0+(279.1-a) for t0,n,a,b,k in TL if n=="h3.mp4"][0]
keys=[hook,out(388.1),out(502.6),out(604.9),out(884.6)]
D=[13.6,68.9,99.9,140.8,178.6]
y,sr=librosa.load("/home/claude/w/song/song.mp3",sr=48000,mono=False); y=y.T; SL=len(y)/sr; L=3.0
P=[0.0]+[k-L for k in keys[1:]]+[end]
bed=np.zeros((int(end*sr)+sr,2),np.float32); xf=int(0.08*sr)
for i in range(len(keys)):
    a,b=P[i],P[i+1]; src=D[i]-(keys[i]-a); n=int((b-a)*sr); seg=[]; s=src
    while sum(len(x) for x in seg)<n+xf: seg.append(y[int(max(0,s)*sr):]); s=20.0
    seg=np.concatenate(seg)[:n+xf].copy()
    if i>0: seg[:xf]*=np.linspace(0,1,xf)[:,None]
    seg[-xf:]*=np.linspace(1,0,xf)[:,None]; j=int(a*sr); bed[j:j+len(seg)]+=seg[:len(bed)-j]
f=int(1.5*sr); bed[int(end*sr)-f:int(end*sr)]*=np.linspace(1,0,f)[:,None]
sf.write("bed.wav",bed[:int(end*sr)],sr); json.dump(keys,open("keys.json","w")); print([round(k,1) for k in keys], round(end,1))
