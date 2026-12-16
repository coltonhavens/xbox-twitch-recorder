import json,subprocess,sys,numpy as np,cv2
n=sys.argv[1]; T=json.load(open(f"h_{n}/timeline.json")); I=json.load(open(f"h_{n}/info.json")); ts=[]
for x in T:
    k=[(t,l) for t,l in x["marks"] if l.startswith("KILL") or l=="BIG"]
    for t,l in k: ts+=[(t-0.13,x["f"]+" pre"),(t+0.3,l)]
    if not k: ts.append((x["t"]+x["d"]/2,x["f"]))
ts+=[(I["TH"]+0.02,"drop"),(I["FZ"]+1.2,"freeze end"),(I["TOT"]-1.5,"card")]
cs=[]
for t,l in sorted(ts):
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f"h_{n}/final_16x9.mp4","-frames:v","1","-vf","scale=480:270","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    c=np.frombuffer(r,np.uint8).reshape(270,480,3).copy(); cv2.putText(c,f"{t:.2f} {l}",(100,265),0,.55,(0,255,255),2); cs.append(c)
while len(cs)%6: cs.append(np.zeros_like(cs[0]))
cv2.imwrite(f"hchk_{n}.jpg",np.vstack([np.hstack(cs[i:i+6]) for i in range(0,len(cs),6)]),[1,82])
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"h_{n}/final_16x9.mp4","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
db=[20*np.log10(np.sqrt((a[i:i+8000]**2).mean())+1e-6) for i in range(0,len(a)-8000,8000)]
print("rms/0.5s"," ".join(f"{d:.0f}" for d in db)); print("bites",I["WB"],"TH",I["TH"],"FZ",I["FZ"])
