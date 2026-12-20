import sys,json,numpy as np,cv2
g=sys.argv[1]; C=np.load(f"{g}/cr.npy",mmap_mode='r')
red=[];sig=[]
for i in range(len(C)):
    lab=np.asarray(C[i][90+68:90+90,100:200]).astype(int)  # bottom-left block rows start at 90
    b,gg,r=lab[...,0],lab[...,1],lab[...,2]
    red.append(int(((r>120)&(r-gg>60)&(r-b>50)).sum()))
json.dump(red,open(f"{g}/red.json","w"))
on=[i for i in range(2,len(red)) if red[i]>80 and max(red[i-2:i])<40]
print(len(on),[i/10 for i in on])
