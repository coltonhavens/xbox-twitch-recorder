import json,subprocess,sys
g=sys.argv[1]; T=json.load(open(f"/home/claude/w/{g}/timeline.json")); pts=[float(x) for x in sys.argv[2:]]
fs=[]
for p in pts:
    for t0,f,a,b,k in T[3:]:
        if a<=p<b:
            o=t0+(p-a)*(2 if k=="slow" else 1); fs.append((p,o)); break
for i,(p,o) in enumerate(fs):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{o:.2f}","-i",f"/home/claude/w/{g}/full_1080p.mp4","-frames:v","1","-vf",f"scale=480:270,drawtext=text='G{p} o{o:.1f}':fontsize=24:fontcolor=yellow:x=5:y=5",f"/home/claude/w/{g}/c_{i:02d}.png"])
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-pattern_type","glob","-i",f"/home/claude/w/{g}/c_*.png","-vf","tile=4x4","-frames:v","1",f"/home/claude/w/{g}/rchk.jpg"])
subprocess.run(f"rm /home/claude/w/{g}/c_*.png",shell=True)
