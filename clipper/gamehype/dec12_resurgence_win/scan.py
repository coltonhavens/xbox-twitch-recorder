import subprocess, numpy as np
# crops at 5 fps: downed banner (1030-1275,88-135), card (590-745,530-610), topright (1150-1210,30-65)
def grab(x,y,w,h,name):
    raw=subprocess.run(["ffmpeg","-v","error","-i","G.mp4","-vf",f"fps=5,crop={w}:{h}:{x}:{y}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3); np.save(name,a); print(name,a.shape)
grab(1030,88,244,48,"ban.npy")
grab(590,530,160,80,"card.npy")
