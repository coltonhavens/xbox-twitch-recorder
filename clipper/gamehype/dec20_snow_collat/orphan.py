import sys,json,numpy as np,cv2
g=sys.argv[1]; xp=json.load(open(f"{g}/xp.json")); red=json.load(open(f"{g}/red.json")); C=np.load(f"{g}/cr.npy",mmap_mode='r')
on=[i for i in range(1,len(xp)) if xp[i]>60 and max(xp[max(0,i-3):i])<=60]
orph=[i for i in on if not any(red[j]>80 for j in range(max(0,i-25),min(len(red),i+25)))]
print(len(orph),[i/10 for i in orph])
cells=[]
for i in orph:
    j=min(len(xp)-1,i+4); c=np.ascontiguousarray(C[j]).copy(); cv2.putText(c,f"{i/10:.1f}",(400,172),0,.9,(0,255,255),2); cells.append(c)
n=33
for s in range(0,len(cells),n):
    S=np.zeros((11*184,3*566,3),np.uint8)
    for k,c in enumerate(cells[s:s+n]): S[(k%11)*184:(k%11)*184+180,(k//11)*566:(k//11)*566+560]=c
    cv2.imwrite(f"{g}/or{s//n}.jpg",S,[1,90])
