import cv2,numpy as np,json
cap=cv2.VideoCapture('G.mp4');fps=cap.get(5);step=3  # ~10fps
prev=None;ev=[];i=0;crops={}
while True:
    ok=cap.grab()
    if not ok: break
    if i%step==0:
        ok,f=cap.retrieve();c=f[36:62,1222:1262]
        g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);b=(g>200).astype(np.uint8)
        if prev is not None:
            d=int(np.abs(b.astype(int)-prev).sum())
            if d>25: ev.append((round(i/fps,2),d)); crops[round(i/fps,2)]=c
        prev=b
    i+=1
json.dump(ev,open('kc.json','w'))
print(len(ev))
# sheet: crop before and after each event
ts=[e[0] for e in ev]
