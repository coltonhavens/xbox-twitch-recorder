import subprocess,glob,re,json
from concurrent.futures import ThreadPoolExecutor
def ocr(f): return f,subprocess.run(["tesseract",f,"-","--psm","11"],capture_output=True,text=True).stdout.upper()
R={}
for k in ("top","bot"):
    fs=sorted(glob.glob(f'/home/claude/w/sc/{k}/*.png'))
    with ThreadPoolExecutor(4) as ex: R[k]={(int(f[-8:-4])-1)/2:" ".join(s.split()) for f,s in ex.map(ocr,fs)}
json.dump(R,open('/home/claude/w/sc/ocr.json','w'))
