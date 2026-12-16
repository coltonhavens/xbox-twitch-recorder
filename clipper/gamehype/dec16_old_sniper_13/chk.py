import json,subprocess,numpy as np,cv2
T=json.load(open('timeline.json')); ts=[.5,1.9]
for x in T:
    for t,l in x['marks']:
        if l[:4] in('KILL','BIG'): ts+=[t-.1,t+.5]
ts+=[21.0+3.6,21+4.4,34.8,36.2,36.6,39,41.5,43.6]
cs=[]
for t in ts:
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i","final_16x9_cta.mp4","-frames:v","1","-vf","scale=640:360","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    c=np.frombuffer(r,np.uint8).reshape(360,640,3).copy(); cv2.putText(c,f"{t:.1f}",(290,350),0,.7,(0,255,255),2); cs.append(c)
while len(cs)%6: cs.append(cs[0]*0)
cv2.imwrite('k.jpg',np.vstack([np.hstack(cs[i:i+6]) for i in range(0,len(cs),6)]),[1,82])
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","final_16x9_cta.mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768
r=lambda a,b:round(20*np.log10(np.sqrt((x[int(a*16000):int(b*16000)]**2).mean())+1e-9),1)
print([r(t,t+.5) for t in np.arange(0,45,.5)]); print([(a,r(a,a+1.3)) for a in json.load(open('m.json'))['B'].values()])
