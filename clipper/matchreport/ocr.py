import subprocess, json, glob, os, sys, re
from concurrent.futures import ThreadPoolExecutor
files=sorted(glob.glob('/tmp/rep/kf/*.png'))
def go(f):
    t=int(os.path.basename(f)[:-4])/1000
    txt=subprocess.run(['tesseract',f,'-','--psm','6','-l','eng'],capture_output=True,text=True).stdout
    return {"t":t,"txt":" ".join(txt.split())}
with ThreadPoolExecutor(3) as ex, open('/tmp/rep/hud.jsonl','w') as out:
    for r in ex.map(go,files): out.write(json.dumps(r)+"\n")
