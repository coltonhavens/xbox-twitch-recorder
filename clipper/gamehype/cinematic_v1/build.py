# Cinematic-cutaway sniper edit (reference style: XCgKsjSdcHA).
# Real scope -> AI cinematic build (silent, heartbeat + riser) -> dead stop -> HARD CUT to the real shot on the bass slam
# -> slow-mo hit -> his real line, captions -> 0.3 s fade to black (loops). 1080x1080 square on 1080x1920 blurred fill.
import subprocess, json, sys, os
from PIL import Image, ImageDraw, ImageFont
os.chdir("/home/claude/cine")
G = "/home/claude/w19/G.mp4"
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
GOLD, RED, GRN = (255, 205, 0), (230, 32, 40), (0, 160, 70)
cuts = json.load(open("cuts.json"))  # [{"f":"a0.mp4","ss":..,"d":..}, ...] AI shots in order
GRADE = "eq=saturation=1.2:contrast=1.08,colorbalance=rs=-0.03:gs=0.03:bs=0.02:rh=0.05:gh=0.03:bh=-0.06,vignette=PI/5"
SQ = "scale=1080:1080:flags=lanczos,setsar=1"
V = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30"]
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)

A_SS, A_SRC, A_OUT = 499.3, 1.0, 1.5          # real scope, slowed
CUT_SS, SHOT = 501.275, 501.65                  # hard cut in, gunshot
SLOW_END, END_SS = 502.4, 506.1                 # slow-mo window, end
SLOW = 0.5
crop = "crop=720:720:280:0"
# A) real scope, slow + muffled feel (video only here)
run(["-ss", str(A_SS), "-t", str(A_SRC + 0.2), "-i", G, "-vf",
     f"{crop},setpts=PTS/{A_SRC/A_OUT},minterpolate=fps=30:mi_mode=blend,{SQ},{GRADE},trim=0:{A_OUT}", "-an", *V, "s0.mp4"])
# B) AI cutaways: trim, light slow, grade, grain
parts = ["s0.mp4"]
for i, c in enumerate(cuts):
    sp = c.get("speed", 1.0)
    run(["-ss", str(c["ss"]), "-t", str(c["d"] * sp + 0.1), "-i", c["f"], "-vf",
         f"setpts=PTS/{sp},{SQ},{GRADE},noise=alls=6:allf=t,trim=0:{c['d']}", "-an", *V, f"s{i+1}.mp4"])
    parts.append(f"s{i+1}.mp4")
k = len(parts)
build_d = A_OUT + sum(c["d"] for c in cuts)
# C) real: lead-in to the shot (real speed)
run(["-ss", str(CUT_SS), "-t", str(SHOT - CUT_SS), "-i", G, "-vf", f"{crop},{SQ},{GRADE}", "-an", *V, f"s{k}.mp4"]); parts.append(f"s{k}.mp4")
# D) the shot, slow-mo with flash / rgb split / shake punch
sd = (SLOW_END - SHOT) / SLOW
run(["-ss", str(SHOT), "-t", str(SLOW_END - SHOT + 0.1), "-i", G, "-vf",
     f"{crop},setpts=PTS/{SLOW},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc,scale=1080:1080,"
     f"scale=w='1080*(1+0.18*exp(-4*t))':h='1080*(1+0.18*exp(-4*t))':eval=frame,"
     f"crop=1080:1080:'(iw-1080)/2+14*sin(60*t)*exp(-5*t)':'(ih-1080)/2+14*cos(55*t)*exp(-5*t)',setsar=1,{GRADE},"
     "rgbashift=rh=-14:gh=14:enable='lt(t,0.4)',"
     "drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='lt(t,0.067)',"
     "drawbox=x=0:y=0:w=iw:h=ih:color=0xFFCD00@0.35:t=fill:enable='between(t,0.067,0.134)',"
     f"trim=0:{sd}", "-an", *V, f"s{k+1}.mp4"]); parts.append(f"s{k+1}.mp4")
# E) real speed through his line
run(["-ss", str(SLOW_END), "-t", str(END_SS - SLOW_END), "-i", G, "-vf", f"{crop},{SQ},{GRADE},fade=t=out:st={END_SS-SLOW_END-0.3}:d=0.3",
     "-an", *V, f"s{k+2}.mp4"]); parts.append(f"s{k+2}.mp4")
open("list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
run(["-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "sq.mp4"])
CUT = build_d; DROP = CUT + (SHOT - CUT_SS); SLOW_OUT = DROP + sd
TOTAL = SLOW_OUT + (END_SS - SLOW_END)
off = SLOW_OUT - SLOW_END            # map VOD-G time (after slow) -> output time
print("CUT", CUT, "DROP", DROP, "TOTAL", TOTAL)
# music
subprocess.run(["python3", "music.py", str(DROP), str(TOTAL), "music.wav"], check=True)
# whooshes on every cutaway cut
import numpy as np, soundfile as sf
SR = 48000; rng = np.random.default_rng(3)
wh = np.zeros(int(TOTAL * SR)); tcut = A_OUT
for c in cuts:
    L = int(0.45 * SR); env = np.sin(np.linspace(0, np.pi, L)) ** 2
    s = np.convolve(rng.standard_normal(L), np.ones(12) / 12, "same") * env * 0.5
    i = int((tcut - 0.25) * SR); wh[i:i + L] += s[: len(wh) - i]; tcut += c["d"]
sf.write("wh.wav", np.stack([wh, wh], 1), SR)
# game audio: A muffled, silent build, real from CUT (shot slowed + pitched down), voice boosted
run(["-i", G, "-filter_complex",
     f"[0:a]atrim={A_SS}:{A_SS+A_OUT},asetpts=PTS-STARTPTS,lowpass=f=500,volume=0.6,afade=t=out:st={A_OUT-0.3}:d=0.3[a0];"
     f"anullsrc=r=48000:cl=stereo,atrim=0:{CUT-A_OUT}[sil];"
     f"[0:a]atrim={CUT_SS}:{SHOT},asetpts=PTS-STARTPTS[a1];"
     f"[0:a]atrim={SHOT}:{SLOW_END},asetpts=PTS-STARTPTS,aresample=48000,asetrate=48000*{SLOW},aresample=48000,volume=1.6[a2];"
     f"[0:a]atrim={SLOW_END}:{END_SS},asetpts=PTS-STARTPTS,highpass=f=90,acompressor=threshold=0.08:ratio=4:makeup=3,volume=1.9[a3];"
     "[a0][sil][a1][a2][a3]concat=n=5:v=0:a=1,aresample=48000[game]", "-map", "[game]", "-ac", "2", "-ar", "48000", "game.wav"])
# caption words (his real line)
W = json.load(open("/home/claude/w19/Gwords.json"))
words = [w for seg in W for w in seg["words"] if SLOW_END <= w["s"] < END_SS]
import re
BAD = re.compile(r"(fuck|shit|bitch|dick)", re.I)
def cz(w):
    w = w.strip(",.?!").upper(); m = BAD.search(w)
    return w if not m else w.replace(m.group(0).upper(), m.group(0)[0].upper() + "*" * (len(m.group(0)) - 2) + m.group(0)[-1].upper())
groups = [["LET'S", "GO"], ["WHAT", "A"], ["F***ING", "SHOT"], ["THAT", "WAS"]]
gw = []; idx = 0
for g in groups:
    ws = words[idx: idx + len(g)]; idx += len(g)
    gw.append((" ".join(cz(w["w"]) for w in ws), ws[0]["s"] + off, ws[-1]["e"] + off))
voice_s, voice_e = gw[0][1], gw[-1][2]
# music duck under voice; final mix
run(["-i", "game.wav", "-i", "music.wav", "-i", "wh.wav", "-filter_complex",
     f"[1:a]volume='if(between(t,{voice_s-0.1},{voice_e+0.2}),0.35,0.9)':eval=frame[m];[2:a]volume=0.5[w];"
     f"[0:a][m][w]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,afade=t=out:st={TOTAL-0.3}:d=0.3[a]",
     "-map", "[a]", "-ar", "48000", "mix.wav"])
# overlays: captions + hook + watermark
caps = []
for n, (txt, s, e) in enumerate(gw):
    im = Image.new("RGBA", (1080, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 120)
    toks = txt.split(); x0 = (1080 - d.textlength(txt, font=f)) / 2; x = x0
    for tkn in toks:
        col = GOLD if tkn in ("SHOT", "GO") else (255, 255, 255)
        d.text((x + 6, 56), tkn, font=f, fill=(0, 0, 0, 200))
        d.text((x, 50), tkn, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
        x += d.textlength(tkn + " ", font=f)
    p = f"cap{n}.png"; im.save(p); caps.append((p, s, e if n < len(gw) - 1 else TOTAL - 0.3))
hook = Image.new("RGBA", (1080, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(hook)
f1 = ImageFont.truetype(FONT, 92)
for i, (ln, col) in enumerate([("HE HAD NO IDEA", (255, 255, 255)), ("I WAS WATCHING", GOLD)]):
    d.text(((1080 - d.textlength(ln, font=f1)) / 2, 10 + i * 118), ln, font=f1, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
hook.save("hook.png")
wm = Image.new("RGBA", (420, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(wm)
d.text((0, 0), "@MRHYPE420", font=ImageFont.truetype(FONT, 44), fill=(255, 255, 255, 170), stroke_width=3, stroke_fill=(0, 0, 0, 170)); wm.save("wm.png")
ins = ["-i", "sq.mp4", "-i", "hook.png", "-i", "wm.png"] + sum([["-i", c[0]] for c in caps], [])
fc = ("[0:v]split[a][b];[b]scale=1920:1920,boxblur=40:2,crop=1080:1920:420:0,eq=brightness=-0.12[bg];"
      "[bg][a]overlay=0:420[v0];"
      f"[v0][1:v]overlay=0:120:enable='lt(t,{CUT})'[v1];[v1][2:v]overlay=W-w-30:1440[v2];")
last = "v2"
for i, (p, s, e) in enumerate(caps):
    fc += f"[{last}][{i+3}:v]overlay=0:1170:enable='between(t,{s:.3f},{e:.3f})'[c{i}];"; last = f"c{i}"
fc += f"[{last}]fade=t=out:st={TOTAL-0.3}:d=0.3[vout]"
out = sys.argv[1] if len(sys.argv) > 1 else "cine_v1.mp4"
run([*ins, "-i", "mix.wav", "-filter_complex", fc, "-map", "[vout]", "-map", f"{len(caps)+3}:a",
     "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k",
     "-movflags", "+faststart", "-t", str(TOTAL), out])
print("done", out, TOTAL)
