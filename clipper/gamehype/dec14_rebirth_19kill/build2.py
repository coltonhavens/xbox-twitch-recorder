# MrHype420 FULL GAME v2: 19-kill Rebirth Island Resurgence game, VOD 2958802160 (Dec 14 2026). G = VOD 1893-2545.
# Colton (Dec 14): hook = highlight reel (snowball, downs), no drop: fast-forward the chest loot, first down, then the game;
# house framework: his real soundbites enhanced, 3D rasta captions, callouts on the shot, kill-feed magnifier on doubles,
# MrHype420 cartoon reacting, mrhype420.com tag + end card. Everything cut from ONE extract (G.mp4).
import json, subprocess, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/xbox-twitch-recorder/clipper/gamehype"); import cta
os.chdir("/home/claude/w19"); os.makedirs("q", exist_ok=True)
CL = "/home/claude/xbox-twitch-recorder/clipper"; FONT = CL + "/fonts/Inter-ExtraBold.otf"
FF = 5
def run(a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
ENC = "-c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2".split()

# ---- facts (G seconds) ----
DOWNS = [39.8, 73.5, 99.2, 108.2, 169.5, 171.0, 202.0, 211.2, 231.2, 275.8, 282.0, 347.2, 477.8, 502.0, 517.0, 543.0, 598.0, 601.8, 624.5, 627.5]
DOUBLES = [171.0, 601.8, 627.5]            # second down of a double
SNIPER = [502.0, 517.0]
SHOT = 0.35                                 # shot lands ~0.35 s before the banner
STAR = {"fucking": "f***ing", "fuck": "f***", "bitches,": "b*****s,", "ass": "a**"}
LINES = [  # (words with times) his real lines, medium.en/small.en timings
 "well@24.54-24.98 I'm@24.98-25.24 gonna@25.24-25.38 need@25.38-25.62 you@25.62-25.76 to@25.76-25.98 step@25.98-26.54 it@26.54-26.72 up@26.72-27.08 buddy@27.08-27.76",
 "I'm@32.5-32.68 down@32.68-32.80 to@32.80-32.92 play@32.92-33.06 some@33.06-33.24 multiplayer@33.24-33.72 too@33.72-34.06 if@34.06-34.22 you@34.22-34.34 want.@34.34-34.68",
 "I'm@36.4-36.62 a@36.62-36.74 big@36.74-36.86 fan@36.86-37.08 of@37.08-37.20 the@37.20-37.34 multiplayer@37.34-37.84 right@37.84-38.10 now.@38.10-38.34",
 "Alright,@55.06-55.60 Mr.@55.74-56.00 2@56.18-56.45 kills,@56.45-56.72 whatever@56.86-57.06 you@57.06-57.30 say.@57.30-57.78",
 "Gotta@116.28-116.76 load@116.76-116.90 out@116.90-117.08 money.@117.08-117.32",
 "Alright,@137.78-138.10 I'm@138.22-138.28 going@138.28-138.38 to@138.38-138.54 prison@138.54-138.70 now.@138.70-139.16",
 "Let's@174.86-175.42 go,@175.42-175.76 look@175.88-175.92 at@175.92-176.02 me@176.02-176.16 fucking@176.16-176.48 wiping@176.48-176.88 bitches,@176.88-177.34 dude.@177.48-177.78",
 "Fuck@204.00-204.58 out@204.58-204.78 of@204.78-204.84 my@204.84-204.98 face!@204.98-205.54",
 "Fuck@209.92-210.50 out@210.50-210.74 of@210.74-210.84 my@210.84-211.00 face!@211.00-211.34",
 "Fuck@238.02-238.78 these@238.78-239.04 guys,@239.04-239.40 dude.@239.40-239.80",
 "Ahahaha!@284.96-286.0 Snowball!@287.18-288.02",
 "Get@374.92-375.48 him,@375.48-375.62 Brent!@375.62-375.92 Get@379.30-379.48 him,@379.48-379.70 Brent!@379.70-379.94 Get@379.94-380.14 somebody,@380.14-380.66 come@380.66-380.88 on,@380.88-381.24 Brent!@381.24-381.54",
 "There@388.08-388.64 you@388.64-389.20 go!@389.20-389.36 Finish@389.36-389.62 his@389.62-389.88 ass,@389.88-390.04 Brent!@390.04-390.30 Finish@390.30-390.64 him!@390.64-390.92",
 "I'm@437.9-438.4 lagging.@438.82-439.14",
 "Let's@503.22-503.78 go!@503.78-504.08 What@504.08-504.46 a@504.46-504.68 fucking@504.68-504.90 shot@504.90-505.28 that@505.28-505.48 was!@505.48-505.74",
 "Hahaha,@632.06-632.44 that@632.44-632.82 was@632.82-632.92 a@632.92-633.02 good@633.02-633.14 clip.@633.14-633.48",
 "I@637.04-637.42 had@637.42-637.60 19@637.60-637.96 kills@637.96-638.22 that@638.22-638.42 game.@638.42-638.68 Yeah,@638.68-639.0 I@641.28-641.44 was@641.44-641.52 running@641.52-641.66 around@641.66-641.88 with@641.88-642.02 the@642.02-642.10 snowballs.@642.10-642.56",
]
def parse(s):
    out = []
    for tok in s.split():
        w, t = tok.rsplit("@", 1); a, b = map(float, t.split("-"))
        out.append([a, b, STAR.get(w.lower(), w).upper()])
    return out
LW = [parse(s) for s in LINES]
VOICE = [(l[0][0] - 0.15, l[-1][1] + 0.3) for l in LW]
LAUGH = [(284.9, 286.4), (632.0, 632.5)]
HYPE = [(174.8, 176.2), (503.2, 505.8)]

def chunks_for(a, b):
    """depthcap chunks (piece seconds): his lines in <=3-word cards, callouts on the shot (max 2 words)."""
    ch = []
    for l in LW:
        for i in range(0, len(l), 3):
            g = l[i:i + 3]
            if g[0][0] >= a and g[-1][1] <= b:
                nxt = l[i + 3][0] if i + 3 < len(l) else g[-1][1] + 0.6
                ch.append({"t0": g[0][0] - a - 0.05, "t1": min(nxt, g[-1][1] + 0.6) - a, "role": "me",
                           "words": [[w[0] - a, w[1] - a, w[2]] for w in g]})
    for d in DOWNS:
        t = d - SHOT
        if a <= t <= b - 0.3:
            word = "DOUBLE!" if d in DOUBLES else "DOWN!"
            t1 = min(t + 1.1, b)
            for c in ch:                                   # never stack a callout on a caption
                if c["t0"] < t1 - a and c["t1"] > t - a: t1 = min(t1, c["t0"] + a)
            if t1 - t > 0.35: ch.append({"t0": t - a, "t1": t1 - a, "role": "me", "words": [[t - a, t1 - a, word]]})
    return sorted(ch, key=lambda c: c["t0"])

# ---- cartoon (kit k0-k8), per piece ----
K = CL + "/kit/k{}.png"; BW, BH, S = 420, 470, 360
faces = {i: Image.open(K.format(i)).convert("RGBA").resize((S, S), Image.LANCZOS) for i in range(9)}
nf = ImageFont.truetype(FONT, 30); sf = ImageFont.truetype(FONT, 44)
words_all = [w for l in LW for w in l]
def face_at(g):
    ev = None
    for d in DOWNS:
        if d - SHOT <= g < d + 1.3:
            ev = (3, None, d - SHOT) if d in DOUBLES else ((6, "SMOKED", d - SHOT) if d in SNIPER else (4, None, d - SHOT))
    for a, b in LAUGH:
        if a <= g < b + 0.8: ev = (2, None, a)
    for a, b in HYPE:
        if a <= g < b: ev = (4, None, a)
    if ev: return ev
    talking = any(w[0] <= g <= w[1] for w in words_all)
    return ((1 if int(g * 8) % 2 else 0) if talking else 0, None, None)
def avatar(a, b, speed, out):
    n = int(round((b - a) / speed * 30))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{BW}x{BH}", "-r", "30", "-i", "-",
                          "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    for k in range(n):
        g = a + k / 30 * speed
        fid, lab, t0 = face_at(g) if speed == 1 else (0, None, None)
        sc = 1.0
        if t0 is not None:
            kk = (g - t0) / 0.22
            if 0 <= kk < 1: sc = 1.0 + 0.16 * (1 - kk) * np.cos(kk * np.pi * 1.5)
        im = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); fc = faces[fid]
        if sc != 1.0: fc = fc.resize((int(S * sc), int(S * sc)), Image.BILINEAR)
        y = BH - 60 - fc.height + int((S * sc - S) * 0.3); im.alpha_composite(fc, ((BW - fc.width) // 2, max(0, y)))
        d = ImageDraw.Draw(im); tw = d.textlength("MrHype420", font=nf)
        d.text(((BW - tw) / 2, BH - 52), "MrHype420", font=nf, fill=(57, 255, 20, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        if lab:
            lw = d.textlength(lab, font=sf); d.text(((BW - lw) / 2, 8), lab, font=sf, fill=(255, 205, 0, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

TAG = (f"drawbox=x=1500:y=1052:w=380:h=28:color=black@0.55:t=fill,"
       f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=1690-tw/2:y=1055:fontsize=21:fontcolor=white")
def vexpr(a, mult):
    on = [f"between(t,{max(0, x - a):.2f},{y - a:.2f})" for x, y in VOICE if y > a]
    return "+".join(on) if on else "0"

def piece(name, a, b, kind, title=None):
    out = f"q/{name}.mp4"
    if os.path.exists(out): return out
    speed = FF if kind == "ff" else 1
    raw = f"q/{name}_raw.mp4"
    if kind == "ff":
        run(["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", "G.mp4", "-filter_complex",
             f"[0:v]setpts=(PTS-STARTPTS)/{FF},fps=30[v];[0:a]atempo=2,atempo=2.5,volume=0.3[a]",
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-c:a", "aac", "-b:a", "192k", raw])
        cap = raw
    else:
        V = vexpr(a, 1)
        af = (f"[0:a]asetpts=PTS-STARTPTS,asplit[ag][avx];[ag]volume='if(gt({V},0),0.38,0.85)':eval=frame[gd];"
              f"[avx]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,"
              f"volume='if(gt({V},0),2.2,0)':eval=frame[vb];[gd][vb]amix=inputs=2:normalize=0,alimiter=limit=0.97[a]")
        run(["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", "G.mp4", "-filter_complex", f"[0:v]setpts=PTS-STARTPTS,fps=30[v];{af}",
             "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-c:a", "aac", "-b:a", "192k", raw])
        ch = chunks_for(a, b); cap = f"q/{name}_cap.mp4"
        json.dump(ch, open(f"q/{name}_ch.json", "w"))
        subprocess.run(["python3", CL + "/depthcap.py", raw, cap, f"q/{name}_ch.json"], check=True, capture_output=True)
    av = f"q/{name}_av.mov"; avatar(a, b, speed, av)
    fx = f"[0:v]scale=1920:1080:flags=lanczos,{TAG}"
    if kind == "ff":
        fx += (",drawbox=x=(iw-420)/2:y=36:w=420:h=70:color=black@0.6:t=fill,"
               f"drawtext=fontfile={FONT}:text='FAST FORWARD  >>':x=(w-tw)/2:y=52:fontsize=40:fontcolor=0xFFCD00")
    if title:
        fx += (f",drawtext=fontfile={FONT}:text='{title[0]}':x=(w-tw)/2:y=60:fontsize=84:fontcolor=white:borderw=8:bordercolor=black:enable='lt(t,3.2)'"
               f",drawtext=fontfile={FONT}:text='{title[1]}':x=(w-tw)/2:y=160:fontsize=56:fontcolor=0x39FF14:borderw=6:bordercolor=black:enable='lt(t,3.2)'")
    fx += "[b];"
    mags = [d for d in DOUBLES if kind == "rt" and a <= d + 0.1 and d + 2.6 <= b]
    if mags:
        en = "+".join(f"between(t,{d + 0.1 - a:.2f},{d + 2.6 - a:.2f})" for d in mags)
        fx += (f"[b]split[b1][b2];[b2]crop=720:180:0:560,eq=contrast=1.4:saturation=1.4,unsharp=5:5:1.0,scale=1080:270:flags=lanczos,"
               f"pad=1092:282:6:6:color=0x29B6D8[mg];[b1][mg]overlay=24:330:enable='{en}'[b];")
    fx += "[b][2:v]overlay=W-w-6:H-h-34:shortest=1[v]"
    run(["-i", cap, "-i", raw, "-i", av, "-filter_complex", fx, "-map", "[v]", "-map", "1:a", *ENC, "-shortest", out])
    for f in (raw, av): os.remove(f) if os.path.exists(f) and f != cap else None
    if cap != raw and os.path.exists(cap): os.remove(cap)
    print(out, kind, round(b - a, 1), flush=True)
    return out

parts = []
# 1) hook: highlight reel (real time, best last): rooftop down, double, sniper + line, snowball + down + line
HOOK = [("h1", 199.2, 203.4), ("h2", 596.6, 603.0), ("h3", 500.0, 505.9), ("h4", 209.0, 212.6)]
for i, (n, a, b) in enumerate(HOOK):
    parts.append(piece(n, a, b, "rt", title=("MY 19 KILL REBIRTH GAME", "THE FULL GAME") if i == 0 else None))
# 2) the game: fast-forward the chest loot, first down, then the game in order (long no-kill stretches at 5x)
segs = [(17.5, 33.0, "ff"), (33.0, 44.8, "rt")] + [tuple(s) for s in json.load(open("segs.json")) if s[0] >= 44.8]
segs = [(a, min(b, 643.0), k) for a, b, k in segs if a < 643.0]
for i, (a, b, k) in enumerate(segs, 1):
    parts.append(piece(f"g{i:02d}_{k}", a, b, k))
# 3) end card
if not os.path.exists("q/zz_card.mp4"):
    run(["-sseof", "-0.1", "-i", parts[-1], "-frames:v", "1", "q/last.png"]); cta.card_png("q/last.png", 1920, 1080, "q/card.png")
    run(["-loop", "1", "-t", "2.5", "-i", "q/card.png", "-ss", "13.73", "-t", "2.5", "-i", cta.MUS, "-filter_complex",
         "[0:v]fps=30,zoompan=z='1+0.0005*on':d=1:s=1920x1080:fps=30,fade=t=in:st=0:d=0.12:color=white,fade=t=out:st=2.2:d=0.3[v];"
         "[1:a]atrim=0:0.45,afade=t=out:st=0.3:d=0.15,apad,atrim=0:2.5,volume=0.8[a]",
         "-map", "[v]", "-map", "[a]", "-t", "2.5", *ENC, "q/zz_card.mp4"])
parts.append("q/zz_card.mp4")
open("q/list.txt", "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in parts))
run(["-f", "concat", "-safe", "0", "-i", "q/list.txt", "-c", "copy", "-movflags", "+faststart", "full_v2_1080p.mp4"])
print("DONE full_v2_1080p.mp4")
