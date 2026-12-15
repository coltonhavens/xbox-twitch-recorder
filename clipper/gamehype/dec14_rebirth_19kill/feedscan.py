import subprocess, numpy as np, cv2, json, pytesseract
im=cv2.imread('f/g172.png'); tpl=cv2.cvtColor(im[402:418,20:104],cv2.COLOR_BGR2GRAY)
X0,Y0,W,H=0,300,300,260
p=subprocess.Popen(["ffmpeg","-v","error","-i","G.mp4","-vf",f"fps=4,crop={W}:{H}:{X0}:{Y0}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
out=[];n=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    c=np.frombuffer(b,np.uint8).reshape(H,W,3); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
    r=cv2.matchTemplate(g,tpl,cv2.TM_CCOEFF_NORMED); rr=r.copy(); lines=[]
    for _ in range(8):
        _,mv,_,ml=cv2.minMaxLoc(rr)
        if mv<0.6: break
        y,x=ml[1],ml[0]; rr[max(0,y-8):y+8,:]=-1
        row=c[max(0,y-3):y+19, x+84:x+290]
        # shoe icon ~ x+130..x+160 from name start: white pixels
        sh=c[y:y+16, x+128:x+165]; white=int(((sh>200).all(axis=2)).sum())
        lines.append({"y":y+Y0,"x":x,"s":round(float(mv),2),"white":white})
    out.append(lines); n+=1
json.dump(out,open("feedlines.json","w")); print(n)
