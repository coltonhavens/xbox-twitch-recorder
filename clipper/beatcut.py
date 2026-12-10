import subprocess, json
BL = 60/140; FPS = 30
ENC = "-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
SHOT = 0.15   # shot fires ~0.15s before the XP pop-up
# (name, file, first_kill_xp, last_kill_xp, beats, lead_beats, darken_mag)
A = [("b1","r_2954152641_65",  9.69, 11.44,  9, 2, 0),
     ("b2","r_2953821005_27", 11.48, 14.23, 12, 2, 0),
     ("b3","r_2954152641_167",11.59, 14.59, 12, 2, 0),
     ("b4","r_2954152641_2627",8.28, 10.28, 10, 2, 0)]
# c99: third shot (~19.30 file time) lands on the drop: 18 beats of build before it, 4 beats after
B = [("b5","r_2954152641_99", 19.30+SHOT-18*BL+2*BL, 19.45, 22, 2, 0),
     ("b6","r_2954152641_2763",3.93, 12.43, 25, 2, 1)]
segs=[]; t=0.0
for (n,f,fk,lk,beats,lead,dark) in A+B:
    start = fk - SHOT - lead*BL
    f0 = round(t*FPS); f1 = round((t+beats*BL)*FPS); nfr = f1-f0; d = nfr/FPS
    m0 = lk - start + 0.30; m1 = min(d-0.05, m0+1.0)
    eq = "eq=contrast=1.9:brightness=-0.32:saturation=1.6" if dark else "eq=contrast=1.45:brightness=-0.12:saturation=1.5"
    fc=(f"[0:v]scale=1920:1080:flags=lanczos,split[base][src];[src]crop=540:210:0:495,{eq},unsharp=5:5:1.0,scale=972:378:flags=lanczos,"
        f"pad=984:390:6:6:color=0x29B6D8,format=yuva420p,fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];"
        f"[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'[v]")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-ss",f"{start:.3f}","-i",f"/tmp/lf/{f}.mp4","-filter_complex",fc,"-map","[v]","-map","0:a",
                    "-frames:v",str(nfr),"-af",f"atrim=0:{d:.4f}",*ENC,f"{n}.mp4"],check=True)
    segs.append({"n":n,"t0":t,"dur":d,"src_start":round(start,3),"beats":beats}); t+=beats*BL
    print(n, f"body t={segs[-1]['t0']:.3f}", f"dur={d:.3f}", "src", round(start,3))
json.dump(segs,open("segs.json","w"))
print("body length", round(t,3))
