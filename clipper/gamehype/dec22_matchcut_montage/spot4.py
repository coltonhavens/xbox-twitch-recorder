import subprocess
from spot3 import spot, run, ANN
# the game always draws these banners in the same place: one fixed frame per type = consistent framing
T=[(219.6,"streak","UAV_ACQ"),(237.3,"medal","BLOODTHIRSTY"),(420.6,"medal","TRIPLE"),(589.45,"streak","SENTRY_ACQ"),(605.1,"medal","MERCILESS"),(607.45,"streak","GUNSHIP_ACQ")]
outs=[]
for t,kind,w in T:
    c=(960,295,0,0) if kind=="streak" else (960,248,320,30)
    o=f"s4_{w}.mp4"; spot(t,c,kind,f"{ANN}/{w}.wav",o,hold=2.6 if kind=="streak" else 1.9); outs.append(o)
    run(["-sseof","-1.5","-i",o,"-frames:v","1","-vf","scale=480:-1",o+".png"])
ins=[x for o in outs for x in ("-i",o)]; n=len(outs)
fc="".join(f"[{i}:v][{i}:a]" for i in range(n))+f"concat=n={n}:v=1:a=1[cv][ca];[cv]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.15[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2[v]"
run([*ins,"-filter_complex",fc,"-map","[v]","-map","[ca]","-c:v","libx264","-preset","medium","-b:v","6M","-c:a","aac","-b:a","192k","-movflags","+faststart","spotlight_test4.mp4"])
