# "Advanced edit" v1 (Colton Dec 15: reverse-engineered from 3 pro CoD shorts): speed ramp into optical-flow slow-mo with a
# push-in + roll on the scope, music build -> drop ON the shot with white flash, RGB split, shake and zoom punch, his real
# line after the kill as 3D tracked captions, vibrance grade + vignette, vertical 1:1 center with blurred fill.
# Source: VOD 2958802160 (19-kill Rebirth game), G = VOD 1893 + g. Sniper down on [LLH]DaTbOiLaNnDeN.
import subprocess, json, os, sys
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper/gamehype"); import cta
os.makedirs("/home/claude/w19/adv/v2", exist_ok=True); os.chdir("/home/claude/w19/adv/v2")
CL = "/home/claude/xbox-twitch-recorder/clipper"; G = "/home/claude/w19/G.mp4"
FONT = CL + "/fonts/Inter-ExtraBold.otf"
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
V = "-c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p -r 30".split()
GRADE = "eq=saturation=1.3:contrast=1.1:brightness=0.01,colorbalance=rs=-0.04:gs=0.06:bs=-0.03:rh=0.06:gh=0.04:bh=-0.08,vignette=PI/5"
A0, S0, SHOT, B1, END = 498.0, 500.8, 501.9, 503.2, 506.0
SL = 0.35
# a) real time: scope in, first hit, re-scope
run(["-ss", f"{A0}", "-t", f"{S0 - A0}", "-i", G, "-vf", f"scale=1920:1080:flags=lanczos,{GRADE}", "-an", *V, "a.mp4"])
# b) optical-flow slow-mo with push-in toward the reticle + slight roll
n_b = int(round((SHOT - S0) / SL * 30))
run(["-ss", f"{S0}", "-t", f"{SHOT - S0}", "-i", G, "-vf",
     f"setpts=PTS/{SL},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,"
     f"zoompan=z='1+0.28*pow(on/{n_b},1.6)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,"
     f"rotate=a='0.035*sin(2*PI*t/3.2)*t/3':fillcolor=black,{GRADE}", "-frames:v", str(n_b), "-an", *V, "b.mp4"])
# c) the shot: white flash, RGB split, decaying shake + zoom punch, real time
run(["-ss", f"{SHOT}", "-t", f"{B1 - SHOT}", "-i", G, "-vf",
     "scale=1920:1080:flags=lanczos,"
     "zoompan=z='if(lt(on,9),1.16-0.017*on,1.0)':x='iw/2-iw/zoom/2+22*sin(on*2.3)*exp(-on/5)':y='ih/2-ih/zoom/2+16*cos(on*1.9)*exp(-on/5)':d=1:s=1920x1080:fps=30,"
     "rgbashift=rh=-12:gh=12:enable='lt(t,0.33)',drawbox=x=0:y=0:w=iw:h=ih:color=0xE62028@0.55:t=fill:enable='lt(t,0.067)',"
     "drawbox=x=0:y=0:w=iw:h=ih:color=0xFFCD00@0.45:t=fill:enable='between(t,0.067,0.134)',drawbox=x=0:y=0:w=iw:h=ih:color=0x00A046@0.35:t=fill:enable='between(t,0.134,0.2)',"
     f"{GRADE}", "-an", *V, "c.mp4"])
# d) his line, real time
run(["-ss", f"{B1}", "-t", f"{END - B1}", "-i", G, "-vf", f"scale=1920:1080:flags=lanczos,{GRADE}", "-an", *V, "d.mp4"])
open("l.txt", "w").write("".join(f"file '{x}.mp4'\n" for x in "abcd"))
run(["-f", "concat", "-safe", "0", "-i", "l.txt", "-c", "copy", "land.mp4"])
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
DA, DB = dur("a.mp4"), dur("b.mp4")
TB = DA + DB                               # output time of the shot (actual piece lengths)
o = lambda g: TB + (g - SHOT)              # real-time part after the shot
words = [("LET'S", 503.22, 503.78), ("GO!", 503.78, 504.08), ("WHAT", 504.08, 504.46), ("A", 504.46, 504.68),
         ("F***ING", 504.68, 504.90), ("SHOT", 504.90, 505.28), ("THAT", 505.28, 505.48), ("WAS!", 505.48, 505.9)]
ch = [{"t0": TB + 0.02, "t1": TB + 1.05, "role": "me", "words": [[TB + 0.02, TB + 1.05, "DOWN!"]]}]
for i in range(0, len(words), 3):
    g = words[i:i + 3]; nxt = words[i + 3][1] if i + 3 < len(words) else g[-1][2] + 0.5
    ch.append({"t0": o(g[0][1]) - 0.05, "t1": o(nxt), "role": "me", "words": [[o(a), o(b), w] for w, a, b in g]})
json.dump(ch, open("ch.json", "w"))
subprocess.run(["python3", "/home/claude/w19/adv/depthcap_c.py", "land.mp4", "cap.mp4", "ch.json"], check=True)
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "cap.mp4"], capture_output=True, text=True).stdout)
# audio: game (slowed + muffled in the ramp), music build -> drop on the shot, impact boom, his line boosted, music ducked
vs, ve = o(503.12), o(505.95)
af = (f"[0:a]atrim={A0}:{A0 + DA:.3f},asetpts=PTS-STARTPTS,volume=0.8[ga];"
      f"[1:a]atrim={S0}:{SHOT},asetpts=PTS-STARTPTS,atempo=0.5,atempo=0.7,lowpass=f=900,volume=1.1,apad,atrim=0:{DB:.3f}[gb];"
      f"[2:a]atrim={SHOT}:{END},asetpts=PTS-STARTPTS,asplit[gc][gv];"
      f"[gc]volume='if(between(t,{vs - TB:.2f},{ve - TB:.2f}),0.35,1.15)':eval=frame[gc2];"
      f"[gv]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,"
      f"volume='if(between(t,{vs - TB:.2f},{ve - TB:.2f}),2.4,0)':eval=frame[gv2];"
      f"[ga][gb][gc2]concat=n=3:v=0:a=1[g0];[g0][gv2]amix=inputs=2:normalize=0[game];"
      f"[3:a]atrim={13.73 - TB:.3f}:{13.73 - TB + D:.3f},asetpts=PTS-STARTPTS,"
      f"volume='if(lt(t,{TB:.3f}),0.55+0.25*t/{TB:.3f},if(between(t,{vs:.2f},{ve:.2f}),0.10,0.62))':eval=frame[mus];"
      f"[4:a]adelay={int(TB * 1000)}|{int(TB * 1000)},volume=1.3[boom];"
      f"[game][mus][boom]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.97[a]")
run(["-i", G, "-i", G, "-i", G, "-i", CL + "/music/N2_dubstep_140bpm.mp3", "-i", CL + "/music/boom.wav",
     "-filter_complex", af, "-map", "[a]", "-t", f"{D:.3f}", "-c:a", "pcm_s16le", "mix.wav"])
# vertical, MrHype420 brand: blurred fill, 1:1 gameplay framed by rasta stripes, gold/white headline, neon-green tag,
# the MrHype420 cartoon (calm -> SMOKED pop on the shot), PLAY WITH ME line, then the brand end card
from PIL import Image, ImageDraw, ImageFont
K = CL + "/kit/k{}.png"; nf = ImageFont.truetype(FONT, 34); sf = ImageFont.truetype(FONT, 46)
def face(i, lab, sc, out):
    im = Image.new("RGBA", (420, 470), (0, 0, 0, 0)); f = Image.open(K.format(i)).convert("RGBA").resize((int(340 * sc), int(340 * sc)))
    im.alpha_composite(f, ((420 - f.width) // 2, max(0, 470 - 60 - f.height)))
    d = ImageDraw.Draw(im); tw = d.textlength("MrHype420", font=nf)
    d.text(((420 - tw) / 2, 470 - 54), "MrHype420", font=nf, fill=(57, 255, 20, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    if lab:
        lw = d.textlength(lab, font=sf); d.text(((420 - lw) / 2, 4), lab, font=sf, fill=(255, 205, 0, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
    im.save(out)
hl = Image.new("RGBA", (1080, 140), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl); hf = ImageFont.truetype(FONT, 112)
w1 = hd.textlength("WHAT A ", font=hf); w2 = hd.textlength("SHOT", font=hf); x0 = (1080 - w1 - w2) / 2
hd.text((x0, 8), "WHAT A ", font=hf, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255))
hd.text((x0 + w1, 8), "SHOT", font=hf, fill=(255, 205, 0, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255)); hl.save("head.png")
face(0, None, 1.0, "f0.png"); face(1, None, 1.0, "f1.png"); face(6, "SMOKED", 1.12, "f6.png"); face(4, None, 1.0, "f4.png")
talk = " + ".join(f"between(t,{o(a):.2f},{o(b):.2f})" for w, a, b in words)
RED, GOLD, GRN = "0xE62028", "0xFFCD00", "0x00A046"
stripes = lambda y: (f"drawbox=x=0:y={y}:w=1080:h=8:color={RED}:t=fill,drawbox=x=0:y={y+8}:w=1080:h=8:color={GOLD}:t=fill,"
                     f"drawbox=x=0:y={y+16}:w=1080:h=8:color={GRN}:t=fill")
fc = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.3:saturation=1.3[bg];"
      "[b]crop=1080:1080:420:0[fg];[bg][fg]overlay=0:420," + stripes(396) + "," + stripes(1500) + ","
      f"drawtext=fontfile={FONT}:text='REBIRTH ISLAND SNIPE':x=(w-tw)/2:y=322:fontsize=42:fontcolor=0x39FF14:borderw=5:bordercolor=black,"
      f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=40:y=1640:fontsize=38:fontcolor=white:borderw=5:bordercolor=black[base0];[base0][6:v]overlay=0:190[base];"
      f"[base][2:v]overlay=W-w-20:1440:enable='lt(t,{TB:.2f})*not({talk})'[v1];"
      f"[v1][3:v]overlay=W-w-20:1440:enable='lt(t,{TB:.2f})*({talk})*lt(mod(t*8,2),1)'[v2];"
      f"[v2][4:v]overlay=W-w-20:1440:enable='between(t,{TB:.2f},{TB+1.6:.2f})'[v3];"
      f"[v3][5:v]overlay=W-w-20:1440:enable='gte(t,{TB+1.6:.2f})*not(({talk})*lt(mod(t*8,2),1))'[v4];"
      f"[v4][3:v]overlay=W-w-20:1440:enable='gte(t,{TB+1.6:.2f})*({talk})*lt(mod(t*8,2),1)'[v]")
run(["-i", "cap.mp4", "-i", "mix.wav", "-loop", "1", "-i", "f0.png", "-loop", "1", "-i", "f1.png", "-loop", "1", "-i", "f6.png",
     "-loop", "1", "-i", "f4.png", "-loop", "1", "-i", "head.png", "-filter_complex", fc,
     "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-b:v", "8M", "-maxrate", "9M", "-bufsize", "16M",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "brand_vertical.mp4"])
print(cta.do("brand_vertical.mp4", True, add_tag=False))
