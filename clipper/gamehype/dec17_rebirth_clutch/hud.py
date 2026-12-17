import sys,subprocess,numpy as np,cv2
# hud.py G out t...  : top-right squads/players/kills counter, 4x
g,out=sys.argv[1:3]; cs=[]
for t in sys.argv[3:]:
    r=subprocess.run(["ffmpeg","-v","error","-ss",t,"-i",f"{g}/G.mp4","-frames:v","1","-vf","crop=100:40:1165:25,scale=300:120:flags=lanczos","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    c=np.frombuffer(r,np.uint8).reshape(120,300,3).copy(); c=cv2.copyMakeBorder(c,0,26,0,4,cv2.BORDER_CONSTANT); cv2.putText(c,t,(80,142),0,.7,(0,255,255),2); cs.append(c)
while len(cs)%6: cs.append(np.zeros_like(cs[0]))
cv2.imwrite(out,np.vstack([np.hstack(cs[i:i+6]) for i in range(0,len(cs),6)]),[1,90])
