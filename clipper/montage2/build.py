import subprocess, json
BL=60/140; FPS=30
ENC="-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
SRC="/tmp/n2"
def run(a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a],check=True)
def magfc(m0,m1,dark=0):
    eq="eq=contrast=1.9:brightness=-0.32:saturation=1.6" if dark else "eq=contrast=1.45:brightness=-0.12:saturation=1.5"
    return (f",split[base][src];[src]crop=540:210:0:495,{eq},unsharp=5:5:1.0,scale=972:378:flags=lanczos,pad=984:390:6:6:color=0x29B6D8,format=yuva420p,"
            f"fade=t=in:st={m0:.2f}:d=0.12:alpha=1,fade=t=out:st={m1-0.15:.2f}:d=0.15:alpha=1[mg];[base][mg]overlay=24:H-h-24:enable='between(t,{m0:.2f},{m1:.2f})'")
def piece(out, src, a, nb, speed=1.0, mag=None, dark=0, fadeout=None):
    nfr=round(nb*BL*FPS); d=nfr/FPS; sl=d*speed
    v=f"[0:v]trim=start={a:.4f}:duration={sl+0.1:.4f},setpts=(PTS-STARTPTS)/{speed},fps=30,scale=1920:1080:flags=lanczos"
    v+= magfc(*mag,dark) if mag else ""
    v+= f",fade=t=out:st={d-fadeout:.3f}:d={fadeout}" if fadeout else ""
    v+="[v]"
    if speed==1.0: au=f"[0:a]atrim=start={a:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS"
    else: au=f"[0:a]atrim=start={a:.4f}:duration={sl:.4f},asetpts=PTS-STARTPTS,asetrate=48000*{speed},aresample=48000,lowpass=f=2500,volume=1.4,apad,atrim=0:{d:.4f}"
    au+= f",afade=t=out:st={d-fadeout:.3f}:d={fadeout}" if fadeout else ""
    run(["-i",f"{SRC}/{src}.mp4","-filter_complex",v+";"+au+"[a]","-map","[v]","-map","[a]","-frames:v",str(nfr),*ENC,out]); return nb
def still(out, img, nb, img2=None, push=False):
    nfr=round(nb*BL*FPS); d=nfr/FPS
    if img2:   # plain freeze crossfading into outline
        fc=f"[0:v]scale=1920:1080,setsar=1,fps=30,trim=0:{d:.3f}[a];[1:v]scale=1920:1080,setsar=1,fps=30,trim=0:{d:.3f}[b];[a][b]xfade=transition=fade:duration={d*0.7:.3f}:offset={d*0.25:.3f}[v]"
        run(["-loop","1","-t",f"{d+1:.3f}","-i",img,"-loop","1","-t",f"{d+1:.3f}","-i",img2,"-f","lavfi","-t",f"{d:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","2:a","-frames:v",str(nfr),*ENC,out])
    else:      # slow push-in on the outline frame
        fc=f"[0:v]scale=3840:2160,zoompan=z='1+0.10*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nfr}:s=1920x1080:fps=30[v]"
        run(["-loop","1","-t",f"{d+1:.3f}","-i",img,"-f","lavfi","-t",f"{d:.3f}","-i","anullsrc=r=48000:cl=stereo","-filter_complex",fc,"-map","[v]","-map","1:a","-frames:v",str(nfr),*ENC,out])
    return nb
seq=[]   # (file, beats, tag)
def add(f,nb,tag=""): seq.append((f,nb,tag))
# ---------- HOOK ----------
add("h1.mp4", piece("h1.mp4","r_1237", 13.25-10*BL, 13), "H1 triple, slam on shot3 at +10b")
add("h2.mp4", piece("h2.mp4","r_805", 7.12-2*BL, 9, mag=(8.79-(7.12-2*BL)+0.30, 8.79-(7.12-2*BL)+1.30)), "H2 double")
a3=13.60-8*BL
add("h3a.mp4", piece("h3a.mp4","r_2320", a3, 8), "H3 kill1 + line up")
add("h3b.mp4", piece("h3b.mp4","r_2320", 13.60, 3, speed=0.30/(3*BL)), "H3 slow-mo")
add("h3c.mp4", still("h3c.mp4", f"{SRC}/frz2.png", 2, img2=f"{SRC}/frz2_ai.png"), "H3 freeze->outline")
add("h3d.mp4", still("h3d.mp4", f"{SRC}/frz2_ai.png", 4), "H3 outline push-in IMPACT")
# ---------- BODY ----------
add("a1.mp4", piece("a1.mp4","r_2290", 11.14-2*BL, 10, mag=(13.31-(11.14-2*BL)+0.3, 13.31-(11.14-2*BL)+1.3)), "A1 double SLAM at start")
add("a2.mp4", piece("a2.mp4","r_2988", 8.04-2*BL, 10, mag=(9.96-(8.04-2*BL)+0.3, 9.96-(8.04-2*BL)+1.3)), "A2 double")
add("a3.mp4", piece("a3.mp4","r_301", 4.57-2*BL, 6), "A3 kingslayer quickscope")
add("a4.mp4", piece("a4.mp4","r_2391", 12.29-2*BL, 7, mag=(13.01-(12.29-2*BL)+0.3, 13.01-(12.29-2*BL)+1.3)), "A4 rapid double")
bpre=11; ab=18.20-0.15-bpre*BL
add("b1.mp4", piece("b1.mp4","r_34", ab, bpre), "B triple pre")
add("b2.mp4", piece("b2.mp4","r_34", 18.05, 4, speed=0.35), "B slow-mo, SLAM at +1b")
add("b3.mp4", piece("b3.mp4","r_34", 18.05+4*BL*0.35, 3, mag=(0.0,1.2)), "B tail")
cpre=11; ac=15.75-0.15-cpre*BL
add("c1.mp4", piece("c1.mp4","r_2480", ac, cpre), "C triple pre")
add("c2.mp4", piece("c2.mp4","r_2480", 15.60, 4, speed=0.35, mag=(1.0,1.70)), "C slow-mo headshot, SLAM at +1b, cut before death")
# ---------- PAYOFF ----------
add("p1.mp4", piece("p1.mp4","r_2320", 13.60-2*BL, 2), "P lead")
add("p2.mp4", piece("p2.mp4","r_2320", 13.60, 3, speed=0.30/(3*BL)), "P slow-mo")
add("p3.mp4", still("p3.mp4", f"{SRC}/frz2_ai.png", 3), "P outline (reverse swell)")
add("p4.mp4", piece("p4.mp4","r_2320", 13.95, 5, fadeout=0.6), "P real-time: collateral shot on SLAM")
t=0; tl=[]
for f,nb,tag in seq:
    tl.append({"f":f,"beat":t,"nb":nb,"t":round(t*BL,3),"tag":tag}); t+=nb
json.dump(tl,open("timeline.json","w"),indent=1)
open("list.txt","w").write("".join(f"file '{x['f']}'\n" for x in tl))
for x in tl: print(f"{x['t']:7.3f}s  beat {x['beat']:3d}  {x['nb']:2d}b  {x['f']:8s} {x['tag']}")
print("total beats",t,"=",round(t*BL,3),"s")
