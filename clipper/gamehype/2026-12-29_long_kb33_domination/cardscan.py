import subprocess,sys,numpy as np,json
src=sys.argv[1]; out=sys.argv[2]
p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf","fps=10,crop=160:28:560:668","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
red=[];crops=[]
while True:
    b=p.stdout.read(160*28*3)
    if len(b)<160*28*3: break
    f=np.frombuffer(b,np.uint8).reshape(28,160,3); crops.append(f.copy())
    g=f.astype(int); red.append(int(((g[...,2]>120)&(g[...,2]-g[...,1]>60)&(g[...,2]-g[...,0]>50)).sum()))
np.save(out+"_crops.npy",np.array(crops)); json.dump(red,open(out+"_red.json","w"))
on=[i for i in range(2,len(red)) if red[i]>80 and max(red[i-2:i])<40]
print(len(on),[round(i/10,1) for i in on])
