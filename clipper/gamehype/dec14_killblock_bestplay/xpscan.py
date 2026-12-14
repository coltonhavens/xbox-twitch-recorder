import subprocess, numpy as np, cv2, json
X,Y,WW,HH=560,280,300,80
p=subprocess.Popen(["ffmpeg","-v","error","-i","R/G.mkv","-vf",f"fps=10,crop={WW}:{HH}:{X}:{Y}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
out=[];n=0
while True:
    b=p.stdout.read(WW*HH*3)
    if len(b)<WW*HH*3: break
    c=np.frombuffer(b,np.uint8).reshape(HH,WW,3); hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
    m=(hsv[...,0]>15)&(hsv[...,0]<38)&(hsv[...,1]>90)&(hsv[...,2]>190)
    out.append((round(n/10,1),int(m.sum())));n+=1
json.dump(out,open("xp.json","w"))
# onsets
on=[];prev=0
for t,v in out:
    if v>150 and prev<=150: on.append(t)
    prev=v
print(len(on),on)
