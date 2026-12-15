import sys,json,subprocess,numpy as np,cv2
g=sys.argv[1]; C=json.load(open(f'cfg_{g}.json')); TL=json.load(open(f'{g}/timeline.json')); cs=[]
def gr(t,lab):
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f"{g}/full_1080p.mp4","-frames:v","1","-vf","scale=480:270","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    if len(r)<480*270*3: return
    c=np.frombuffer(r,np.uint8).reshape(270,480,3).copy(); cv2.putText(c,lab,(130,265),0,.6,(0,255,255),2); cs.append(c)
for t0,f,a,b,k in TL:
    sp=.5 if k=='slow' else 1
    hit=False
    for c in C['calls']:
        if a<=c[0]<b: gr(t0+(min(c[0]+.3,b-.05)-a)/sp,f"{f[:3]} {c[0]}"); hit=True
    if not hit: gr(t0+(b-a)/sp/2,f"{f[:6]} mid")
e=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{g}/full_1080p.mp4"],capture_output=True,text=True).stdout)
for d in (7,5,3.2,1): gr(e-d,f"end-{d}")
n=6
while len(cs)%n: cs.append(np.zeros_like(cs[0]))
cv2.imwrite(f'chk_{g}.jpg',np.vstack([np.hstack(cs[i:i+n]) for i in range(0,len(cs),n)]),[1,78]); print(e)
