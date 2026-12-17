import sys,numpy as np,cv2
g=sys.argv[1]; F=np.load(f'{g}/feed.npy',mmap_mode='r'); rows=[];cs=[]
for t in sys.argv[3:]:
    i=int(round(float(t)*5)); c=cv2.resize(F[i],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); cv2.putText(c,t,(560,230),0,.9,(0,255,255),2); cs.append(c)
while len(cs)%3: cs.append(np.zeros_like(cs[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(cs[i:i+3]) for i in range(0,len(cs),3)]),[1,92])
