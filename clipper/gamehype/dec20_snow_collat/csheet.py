import sys,json,numpy as np,cv2
g=sys.argv[1]; C=np.load(f"{g}/cr.npy",mmap_mode='r'); red=json.load(open(f"{g}/red.json"))
# also detect label text change inside red runs
ev=[]; prev=None
for i in range(2,len(red)):
    if red[i]>80:
        lab=cv2.cvtColor(np.ascontiguousarray(C[i][90+66:90+90,100:200]),cv2.COLOR_BGR2GRAY).astype(float)
        if prev is None or (max(red[i-2:i])<40): ev.append(i)
        elif np.abs(lab-prev).mean()>25 and i-ev[-1]>5: ev.append(i)
        prev=lab
    else: prev=None
print(len(ev),[i/10 for i in ev])
cells=[]
for i in ev:
    j=min(len(red)-1,i+3); c=np.ascontiguousarray(C[j]).copy(); cv2.putText(c,f"{i/10:.1f}",(400,172),0,.9,(0,255,255),2); cells.append(c)
n=33
for s in range(0,len(cells),n):
    S=np.zeros((11*184,3*566,3),np.uint8)
    for k,c in enumerate(cells[s:s+n]): S[(k%11)*184:(k%11)*184+180,(k//11)*566:(k//11)*566+560]=c
    cv2.imwrite(f"{g}/cs{s//n}.jpg",S,[1,90])
json.dump([i/10 for i in ev],open(f"{g}/cev.json","w"))
