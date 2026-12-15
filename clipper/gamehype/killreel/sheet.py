import sys,json,numpy as np,cv2
g=sys.argv[1]; o=json.load(open(f'{g}/scan.json')); F=np.load(f'{g}/feed.npy',mmap_mode='r'); B=np.load(f'{g}/ban.npy',mmap_mode='r')
act=[i for i,x in enumerate(o) if x[2]]
keep=set()
for i in act: keep.update(range(max(0,i-3),min(len(o),i+8)))
ks=sorted(keep); pick=[];last=-9
for i in ks:
    if i-last>=5: pick.append(i);last=i
cells=[]
for i in pick:
    c=np.zeros((124,612,3),np.uint8); c[2:122,0:340]=F[i]; c[2:92,342:612]=B[i]
    cv2.putText(c,f"{i/5:.1f}",(350,118),0,.8,(0,255,255),2); cells.append(c)
n=48
for s in range(0,len(cells),n):
    S=np.zeros((16*124,3*612,3),np.uint8)
    for k,c in enumerate(cells[s:s+n]): S[(k%16)*124:(k%16+1)*124,(k//16)*612:(k//16+1)*612]=c
    cv2.imwrite(f"{g}/sh{s//n}.jpg",S,[1,90])
print(g,len(cells))
