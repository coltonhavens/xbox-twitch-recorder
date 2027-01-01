import sys,subprocess,numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
src,out=sys.argv[1],sys.argv[2]; SR=48000; ceil=float(sys.argv[3]) if len(sys.argv)>3 else 0.84
raw=subprocess.run(["ffmpeg","-v","error","-i",src,"-map","0:a:0","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.float32).reshape(-1,2).astype(np.float64).copy()
pk=np.abs(a).max(1); envl=maximum_filter1d(pk,size=480)
g=uniform_filter1d(np.minimum(1.0,ceil/np.maximum(envl,1e-9)),size=240); g=np.minimum(g,np.minimum(1.0,ceil/np.maximum(pk,1e-9)))
(a*g[:,None]).astype(np.float32).tofile(out+".f32")
subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-f","f32le","-ar",str(SR),"-ac","2","-i",out+".f32","-map","0:v","-map","1:a","-c:v","copy","-af","lowpass=f=16500","-c:a","aac","-b:a","256k","-movflags","+faststart",out],check=True)
import os; os.remove(out+".f32")
