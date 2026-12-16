"""When does Colton talk? Prints the seconds where the voice-chat tag "MrHype4202325" is lit (top right). usage: voicetag.py local_720p.mp4 START END"""
import os,subprocess,numpy as np,cv2,sys
t=cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit','voicetag_src.png'),0)[268:420,1040:1280]; ys,xs=np.where(t>120); tpl=t[ys.min():ys.max()+1,xs.min()+14:xs.max()+1]
src,A,B=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(A),"-t",str(B-A),"-i",src,"-vf","fps=3,crop=280:260:1000:180,format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE)
n=0;on=None;last=None
tt=cv2.threshold(tpl,150,255,0)[1]
while True:
    b=p.stdout.read(280*260)
    if len(b)<280*260:break
    g=cv2.threshold(np.frombuffer(b,np.uint8).reshape(260,280),170,255,0)[1]
    s=cv2.matchTemplate(g,tt,cv2.TM_CCOEFF_NORMED).max(); T=A+n/3;n+=1
    if s>0.5:
        if on is None: on=T
        last=T
    elif on is not None and T-last>1: print(f"{on:.1f}-{last:.1f}",end=" | "); on=None
print(on or '')
