# FULL GAME KILL REEL, config-driven (Dec 15 2026). usage: python3 reel.py g1|g2   (cfg_<game>.json next to it)
# Same format as dec14_rebirth_19kill/build2-5: hook (3 moments) -> drop -> fight windows (hard cuts) -> stats + end card.
import json, subprocess, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CL = "/home/claude/xbox-twitch-recorder/clipper"; sys.path.insert(0, CL + "/gamehype"); import cta
g = sys.argv[1]; C = json.load(open(f"/home/claude/w/cfg_{g}.json")); os.chdir(f"/home/claude/w/{g}"); os.makedirs("q", exist_ok=True)
FONT = CL + "/fonts/Inter-ExtraBold.otf"
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
ENC = "-c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -r 30 -video_track_timescale 15360 -c:a aac -b:a 192k -ar 48000 -ac 2".split()
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
CALLS = C["calls"]; TICKS = C["ticks"]; STATS, TOTAL = C["stats"]; SLOW = C["slow"]
def parse(s):
    out = []
    for tok in s.split():
        w, t = tok.rsplit("@", 1); a, b = map(float, t.split("-")); out.append([a, b, w.upper()])
    return out
LW = [parse(s) for s in C["lines"]]
TW = [(n, parse(s)) for n, s in C.get("team", [])]   # real teammate lines: cyan captions + gamertag tag, cartoon laughs
VOICE = [(l[0][0]-0.15, l[-1][1]+0.3) for l in LW] + [tuple(x) for x in C["laugh"]] + [(l[0][0]-0.1, l[-1][1]+0.2) for _, l in TW]
words_all = [w for l in LW for w in l]

def chunks_for(a, b, sp):
    ch = []; T = lambda t: (t-a)/sp
    for l in LW:
        for i in range(0, len(l), 3):
            q = l[i:i+3]
            if q[0][0] >= a and q[-1][1] <= b:
                nxt = l[i+3][0] if i+3 < len(l) else q[-1][1]+0.6
                ch.append({"t0":T(q[0][0])-0.05,"t1":T(min(nxt,q[-1][1]+0.6)),"role":"me","words":[[T(w[0]),T(w[1]),w[2]] for w in q]})
    for nm, l in TW:
        for i in range(0, len(l), 3):
            q = l[i:i+3]
            if q[0][0] >= a and q[-1][1] <= b:
                nxt = l[i+3][0] if i+3 < len(l) else q[-1][1]+0.6
                ch.append({"t0":T(q[0][0])-0.05,"t1":T(min(nxt,q[-1][1]+0.6)),"role":"team","name":nm,"words":[[T(w[0]),T(w[1]),w[2]] for w in q]})
    for s0, s1 in SLOW:                                  # callout fired inside a short slow-mo piece: hold it into the next piece
        for c in CALLS:
            if s0 <= c[0] < s1 and abs(s1-a) < 0.02 and (s1-c[0])*2 < 1.1: ch.append({"t0":0.0,"t1":0.85,"role":"me","words":[[-1+i*0.1,0.85,w] for i,w in enumerate(c[1].split())]})
    cl = sorted(c for c in CALLS if a <= c[0] < b-0.1)
    for k, (t, word, *_) in enumerate(cl):
        t0 = T(t); t1 = min(t0+1.15, T(b))
        if k+1 < len(cl): t1 = min(t1, T(cl[k+1][0])-0.02)
        for c in ch:
            if c.get("role") and c["t0"] < t1 and c["t1"] > t0: t1 = min(t1, c["t0"]-0.02)
        if t1-t0 > 0.3: ch.append({"t0":t0,"t1":t1,"role":"me","words":[[t0+i*0.12,t1,w] for i,w in enumerate(word.split())]})
    ch.sort(key=lambda c: c["t0"])
    for p, q in zip(ch, ch[1:]): p["t1"] = min(p["t1"], q["t0"]-0.02)   # never two captions at once
    return ch

K = CL + "/kit/k{}.png"; BW, BH, S = 420, 470, 360
faces = {i: Image.open(K.format(i)).convert("RGBA").resize((S, S), Image.LANCZOS) for i in range(9)}
nf = ImageFont.truetype(FONT, 30); sf = ImageFont.truetype(FONT, 44)
def face_at(t):
    ev = None
    for c in CALLS:
        if c[0] <= t < c[0]+1.5: ev = (c[2], c[3] if len(c) > 3 else None, c[0])
    for a, b in C["death"]:
        if a <= t < b: ev = (5, None, a)
    for a, b in C["laugh"]:
        if a <= t < b+0.5: ev = (2, None, a)
    for _, l in TW:
        if l[0][0] <= t < l[-1][1]+0.4 and not ev: ev = (2, None, l[0][0])
    if any(w[0] <= t <= w[1] for w in words_all): return (1 if int(t*8) % 2 else 0, None, None)
    return ev or (0, None, None)
def avatar(a, b, sp, out):
    n = int(round((b-a)/sp*30))+2
    p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{BW}x{BH}","-r","30","-i","-","-c:v","qtrle",out],stdin=subprocess.PIPE)
    cache = {}
    for k in range(n):
        t = a+k/30*sp; fid, lab, t0 = face_at(t); sc = 1.0
        if t0 is not None:
            kk = (t-t0)/sp/0.22
            if 0 <= kk < 1: sc = 1.0+0.16*(1-kk)*np.cos(kk*np.pi*1.5)
        key = (fid, lab, round(sc, 3))
        if key not in cache:
            im = Image.new("RGBA",(BW,BH),(0,0,0,0)); fc = faces[fid]
            if sc != 1.0: fc = fc.resize((int(S*sc),int(S*sc)),Image.BILINEAR)
            y = BH-60-fc.height+int((S*sc-S)*0.3); im.alpha_composite(fc,((BW-fc.width)//2,max(0,y)))
            d = ImageDraw.Draw(im); tw = d.textlength("MrHype420",font=nf)
            d.text(((BW-tw)/2,BH-52),"MrHype420",font=nf,fill=(57,255,20,255),stroke_width=5,stroke_fill=(0,0,0,255))
            if lab:
                lw = d.textlength(lab,font=sf); d.text(((BW-lw)/2,8),lab,font=sf,fill=(255,205,0,255),stroke_width=6,stroke_fill=(0,0,0,255))
            cache[key] = im.tobytes()
        p.stdin.write(cache[key])
    p.stdin.close(); p.wait()
TAG = (f"drawbox=x=1500:y=1052:w=380:h=28:color=black@0.55:t=fill,"
       f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=1690-tw/2:y=1055:fontsize=21:fontcolor=white")
def ivx(L, a): 
    on = [f"between(t,{max(0,x-a):.2f},{y-a:.2f})" for x, y in L if y > a and x-a < 400]
    return "+".join(on) or "0"
def kills_at(t): return TOTAL if t >= STATS else sum(1 for k in TICKS if k <= t)
def counter(a, sp, d):
    cuts = sorted({0.0, d} | {(k-a)/sp for k in TICKS+[STATS] if 0 < (k-a)/sp < d})
    s = (f",drawbox=x=1590:y=420:w=300:h=170:color=black@0.55:t=fill,drawtext=fontfile={FONT}:text='KILLS':x=1740-tw/2:y=432:fontsize=36:fontcolor=white")
    for t0, t1 in zip(cuts, cuts[1:]):
        s += (f",drawtext=fontfile={FONT}:text='{kills_at(a+(t0+t1)/2*sp)}':x=1740-tw/2:y=470:fontsize=104:fontcolor=0xFFCD00:borderw=6:bordercolor=black:enable='between(t,{t0:.3f},{t1:.3f})'")
    return s
def piece(name, a, b, kind, title=None, count=True):
    out = f"q/{name}.mp4"
    if os.path.exists(out): return out
    sp = 0.5 if kind == "slow" else 1.0; D = b-a; raw = f"q/{name}_raw.mp4"; cap = raw
    if kind == "slow":
        fc = "[0:v]setpts=2*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend[v];[0:a]asetpts=PTS-STARTPTS,atempo=0.5,lowpass=f=3500,volume=1.2[a]"
    else:
        V = ivx(VOICE, a); X = ivx(C["bleep"], a); MU = ivx(C.get("mute", []), a); SI = ivx(C.get("silence", []), a)
        fc = (f"[0:v]setpts=PTS-STARTPTS,fps=30[v];[0:a]asetpts=PTS-STARTPTS,asplit[ag][avx];"
              f"[ag]volume='if(gt({X},0),0,if(gt({SI},0),0,if(gt({MU},0),0.12,if(gt({V},0),0.30,0.85))))':eval=frame[gd];"
              f"[avx]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,volume='if(gt({X},0),0,if(gt({SI},0),0,if(gt({V},0),2.4,0)))':eval=frame[vb];"
              f"sine=f=1000:r=48000:d={D:.3f},volume='if(gt({X},0),1.1,0)':eval=frame,aformat=channel_layouts=stereo[bl];"
              f"[gd][vb][bl]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.97[a]")
    FZ = [(max(x,a)-a, min(y,b)-a, (r[0] if r else C["freeze_img"])) for x, y, *r in C.get("freeze", []) if y > a and x < b]
    fzin = []
    if FZ and kind != "slow":
        ims = sorted({f[2] for f in FZ}); ch = "[v0]"; parts = ["[0:v]setpts=PTS-STARTPTS,fps=30[v0]"]
        for i, im in enumerate(ims):
            en = "+".join(f"between(t,{x:.2f},{y:.2f})" for x, y, m in FZ if m == im)
            parts.append(f"[{i+1}:v]scale=1280:720,format=yuv420p[fz{i}]"); parts.append(f"{ch}[fz{i}]overlay=0:0:enable='{en}'[o{i}]"); ch = f"[o{i}]"
            fzin += ["-loop","1","-t",f"{D:.3f}","-i",im]
        fc = fc.replace("[0:v]setpts=PTS-STARTPTS,fps=30[v]", ";".join(parts)+f";{ch}null[v]")
    run(["-ss",f"{a:.3f}","-t",f"{D:.3f}","-i","G.mp4",*fzin,"-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","ultrafast","-crf","12","-c:a","aac","-b:a","192k","-ar","48000",raw])
    CD = C.get("countdown")
    if CD and name == CD["piece"]:
        n3 = CD["n3"]-a; go = CD["go"]-a; tmp = f"q/{name}_bp.mp4"
        bp = ";".join(f"sine=f={880 if i<3 else 1320}:r=48000:d={0.16 if i<3 else 0.45},volume=0.55,afade=t=out:st={0.1 if i<3 else 0.3}:d=0.06,adelay={int((n3+i if i<3 else go)*1000)}:all=1,aformat=channel_layouts=stereo[b{i}]" for i in range(4))
        run(["-i",raw,"-filter_complex",bp+";[0:a]volume=0.8[g];[g][b0][b1][b2][b3]amix=inputs=5:normalize=0:duration=first[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000",tmp]); os.replace(tmp, raw)
    ch = chunks_for(a, b, sp)
    if ch:
        cap = f"q/{name}_cap.mp4"; json.dump(ch, open(f"q/{name}_ch.json","w"))
        subprocess.run(["python3",CL+"/depthcap.py",raw,cap,f"q/{name}_ch.json"],check=True,capture_output=True)
    av = f"q/{name}_av.mov"; avatar(a, b, sp, av)
    fx = f"[0:v]scale=1920:1080:flags=lanczos,{TAG}" + (counter(a, sp, D/sp+0.1) if count and not any(x <= a < y for x, y in C.get("clean", [])) else "")
    if title:
        fx += (f",drawtext=fontfile={FONT}:text='{title[0]}':x=(w-tw)/2:y=60:fontsize=84:fontcolor=white:borderw=8:bordercolor=black:enable='lt(t,3.2)'"
               f",drawtext=fontfile={FONT}:text='{title[1]}':x=(w-tw)/2:y=160:fontsize=56:fontcolor=0x39FF14:borderw=6:bordercolor=black:enable='lt(t,3.2)'")
    if kind == "slow": fx += ",eq=saturation=1.25:contrast=1.08"
    if CD and name == CD["piece"]:
        fx += (f",drawbox=x=0:y=0:w=1920:h=1080:color=black@0.25:t=fill:enable='lt(t,{go:.2f})'"
               f",drawtext=fontfile={FONT}:text='{CD['text']}':x=(w-tw)/2:y=250:fontsize=92:fontcolor=white:borderw=9:bordercolor=black:enable='between(t,{n3-0.4:.2f},{go:.2f})'")
        for i in range(3):
            st = n3+i; fx += (f",drawtext=fontfile={FONT}:text='{3-i}':x=(w-tw)/2:y=380:fontsize='300+120*max(0,1-(t-{st:.2f})/0.18)':fontcolor=0xFFCD00:borderw=12:bordercolor=black:enable='between(t,{st:.2f},{st+1:.2f})'")
        fx += f",drawtext=fontfile={FONT}:text='GO!':x=(w-tw)/2:y=360:fontsize='340+140*max(0,1-(t-{go:.2f})/0.18)':fontcolor=0x39FF14:borderw=14:bordercolor=black:enable='between(t,{go:.2f},{go+CD['go_len']:.2f})'"
    fx += "[b];"
    mags = [(max(a, m)+0.05, min(m+2.4, b)) for m in C["mags"] if kind == "rt" and a-0.4 <= m < b-0.7]
    if mags:
        en = "+".join(f"between(t,{x-a:.2f},{y-a:.2f})" for x, y in mags)
        fx += (f"[b]split[b1][b2];[b2]crop=560:160:0:562,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=896:256:flags=lanczos,"
               f"pad=908:268:6:6:color=0x29B6D8[mg];[b1][mg]overlay=24:H-h-24:enable='{en}'[b];")
    clean = any(x <= a < y for x, y in C.get("clean", []))   # BEST PLAY banner: no cartoon / counter over it
    fx += "[b][2:v]overlay=W-w-6:H-h-34:shortest=1[v]" if not clean else "[b][2:v]overlay=W:0:shortest=1[v]"
    run(["-i",cap,"-i",raw,"-i",av,"-filter_complex",fx,"-map","[v]","-map","1:a",*ENC,"-shortest",out])
    for f in {raw, av, cap}:
        if os.path.exists(f): os.remove(f)
    print(out, kind, round(a,2), round(b,2), flush=True)
    return out
# windows: 3 s before each event -> 2 s after; his lines whole; extra ranges; merge when < 3 s apart
iv = [(c[0]-C.get("pre",3.0), c[0]+C.get("post",2.0)) for c in CALLS] + [(l[0][0]-0.4, l[-1][1]+0.5) for l in LW] + [(l[0][0]-0.4, l[-1][1]+0.5) for _, l in TW] + [tuple(x) for x in C["extra"]]
iv.sort(); m = []
for x, y in iv:
    if m and x <= m[-1][1]+C.get("gap",3.0): m[-1][1] = max(m[-1][1], y)
    else: m.append([x, y])
m = [w for w in m if w[0] > C["drop"][1]]
m[-1][1] = C["end"]
for x0, x1 in C.get("cutout", []):                       # dead stretches inside merged windows
    n = []
    for x, y in m: n += [[x, x0], [x1, y]] if x < x0 and x1 < y else ([[x, x0]] if x < x0 < y <= x1 else ([[x1, y]] if x0 <= x < x1 < y else [[x, y]]))
    m = n
segs = []
for x, y in m:
    cur = x
    for s0, s1 in SLOW:
        if cur <= s0 and s1 <= y:
            if s0-cur > 0.2: segs.append((cur, s0, "rt"))
            segs.append((s0, s1, "slow")); cur = s1
    segs.append((cur, y, "rt"))
tot = sum((b-a)*(2 if k == "slow" else 1) for a, b, k in segs); print("body", round(tot,1), len(segs), [(round(a,1),round(b,1),k) for a,b,k in segs], flush=True)
if len(sys.argv) > 2 and sys.argv[2] == "plan": sys.exit()
plan = []
for i, (a, b) in enumerate(C["hook"]): plan.append((piece(f"h{i+1}", a, b, "rt", title=C["title"] if i == 0 else None, count=False), a, b, "rt"))
plan.append((piece("drop", *C["drop"], "rt"), *C["drop"], "rt"))
for i, (a, b, k) in enumerate(segs, 1): plan.append((piece(f"g{i:02d}_{k}", a, b, k), a, b, k))
if not os.path.exists("q/zz_card.mp4"):
    run(["-sseof","-0.1","-i",plan[-1][0],"-frames:v","1","q/last.png"]); cta.card_png("q/last.png",1920,1080,"q/card.png")
    run(["-loop","1","-t","2.5","-i","q/card.png","-ss","13.73","-t","2.5","-i",cta.MUS,"-filter_complex",
         "[0:v]fps=30,zoompan=z='1+0.0005*on':d=1:s=1920x1080:fps=30,fade=t=in:st=0:d=0.12:color=white,fade=t=out:st=2.2:d=0.3[v];"
         "[1:a]atrim=0:0.45,afade=t=out:st=0.3:d=0.15,apad,atrim=0:2.5,volume=0.8[a]","-map","[v]","-map","[a]","-t","2.5",*ENC,"q/zz_card.mp4"])
open("q/list.txt","w").write("".join(f"file '{os.path.abspath(p[0])}'\n" for p in plan)+f"file '{os.path.abspath('q/zz_card.mp4')}'\n")
run(["-f","concat","-safe","0","-i","q/list.txt","-c","copy","nomusic.mp4"])
t = 0.0; duck = []; TL = []; drop_at = None
for f, a, b, k in plan:
    d = dur(f); sp = 0.5 if k == "slow" else 1.0; TL.append([round(t,2),os.path.basename(f),a,b,k])
    if k == "rt":
        for x, y in VOICE:
            if y > a and x < b: duck.append((t+max(x,a)-a, t+min(y,b)-a))
    if os.path.basename(f) == f"h{C['dropkill'][0]}.mp4": drop_at = t+C["dropkill"][1]-a
    t += d
END = t; json.dump(TL, open("timeline.json","w"), indent=0)
dx = "+".join(f"between(t,{x-0.1:.2f},{y+0.15:.2f})" for x, y in duck) or "0"
MD = drop_at if C.get("bed") else C.get("music_drop", 13.73); off = MD-drop_at; pre = f"atrim=start={off:.3f},asetpts=PTS-STARTPTS" if off >= 0 else f"adelay={int(-off*1000)}:all=1"
mus = (f"[1:a]{pre},atrim=0:{END:.2f},asetpts=PTS-STARTPTS,volume='if(gt({dx},0),0.04,0.30)':eval=frame,afade=t=in:st=0:d=0.5,afade=t=out:st={END-1.2:.2f}:d=1.2[m];"
       f"[0:a][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[a]")
run(["-i","nomusic.mp4","-stream_loop","12","-i",C.get("music", CL+"/music/N2_dubstep_140bpm.mp3"),"-filter_complex",mus,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","full_1080p.mp4"])
print("DONE", g, round(END+2.5,1), "drop at", drop_at)
