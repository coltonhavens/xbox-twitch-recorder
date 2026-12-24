import cv2,sys
def xp(p,a,b):
    c=cv2.VideoCapture(p);fps=c.get(5);c.set(cv2.CAP_PROP_POS_FRAMES,int(a*fps));i=int(a*fps);out=[];prev=0
    while i<b*fps:
        ok,f=c.read()
        if not ok:break
        r=cv2.resize(f,(1280,720))[260:420,600:900].astype(int)
        y=((r[...,2]>190)&(r[...,1]>170)&(r[...,0]<150)&(r[...,2]-r[...,0]>60)).sum()
        if y>60 and prev<25: out.append(round(i/fps-0.03,2))
        prev=y;i+=1
    return out
if __name__=="__main__":
    for x in sys.argv[1:]:
        n,a,b=x.split(',');print(n.split('/')[-1],xp(n,float(a),float(b)))
