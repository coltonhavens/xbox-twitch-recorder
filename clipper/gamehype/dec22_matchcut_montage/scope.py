import numpy as np, cv2
def scoped(f):
    """f: gray 320x180 frame. 1 if he is aimed down a scope (dark round ring centred on the crosshair)."""
    g=cv2.medianBlur(f,5)
    c=cv2.HoughCircles(g,cv2.HOUGH_GRADIENT,dp=1.2,minDist=100,param1=90,param2=26,minRadius=22,maxRadius=62)
    if c is None: return 0
    yy,xx=np.mgrid[0:180,0:320]
    for x,y,r in c[0]:
        if abs(x-160)>22 or abs(y-92)>22: continue
        d=np.hypot(xx-x,yy-y); ring=f[(d>r-3)&(d<r+3)]
        if ring.size and ring.mean()<0.8*f.mean(): return 1
    return 0
