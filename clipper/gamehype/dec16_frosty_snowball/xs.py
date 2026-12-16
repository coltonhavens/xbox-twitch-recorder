import sys,json,numpy as np,cv2
g=sys.argv[1]; xp,feed=json.load(open(f"{g}/xp.json")); C=np.load(f"{g}/cr.npy",mmap_mode='r')
on=set()
for i in range(1,len(xp)):
    if xp[i]>60 and max(xp[max(0,i-3):i])<=60: on.add(i)
    left=[x for x in feed[i] if x[1]<45]
    if left and not any([x for k in range(max(0,i-25),i) for x in feed[k] if x[1]<45]): on.add(i)
on=sorted(on); ev=[]
for i in on:
    if not ev or i-ev[-1]>=4: ev.append(i)
cells=[]
for i in ev:
    j=min(len(xp)-1,i+4); c=C[j].copy(); cv2.putText(c,f"{i/10:.1f}",(400,172),0,.9,(0,255,255),2); cells.append(c)
n=33
for s in range(0,len(cells),n):
    S=np.zeros((11*184,3*566,3),np.uint8)
    for k,c in enumerate(cells[s:s+n]): S[(k%11)*184:(k%11)*184+180,(k//11)*566:(k//11)*566+560]=c
    cv2.imwrite(f"{g}/xs{s//n}.jpg",S,[1,90])
print(g,len(cells),[e/10 for e in ev])
