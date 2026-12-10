import subprocess, numpy as np, json
TS="/tmp/rep/full.ts"
XP=[1007.08,1012.33,1021.58,1041.08,1049.83,1097.83,1166.08,1241.88,1243.63,1245.63]
out={}
for x in XP:
    a=x-1.5; n=60
    raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-i",TS,"-frames:v",str(n),"-vf","fps=30","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,720,1280,3).astype(int)
    gold=[((f[300:500,0:200,0]>170)&(f[300:500,0:200,1]>140)&(f[300:500,0:200,2]<110)).sum() for f in fr]
    cen=[f[300:420,560:720].mean() for f in fr]
    dg=np.diff(gold); feed=int(np.argmax(dg))+1
    dc=np.diff(cen); shot=int(np.argmax(dc))+1
    out[x]={"feed":round(a+feed/30,3),"flash":round(a+shot/30,3),"gold":gold[::3]}
    print(x,"feed line appears",out[x]["feed"],"  center flash",out[x]["flash"])
json.dump(out,open("shotfeed.json","w"))
