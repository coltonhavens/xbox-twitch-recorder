#!/usr/bin/env python3
"""Render one vertical MrHype420 clip from a JSON spec.

spec = {"src": video, "start": s, "end": s, "title": "line1\\nline2",
        "words": [{"w","s","e"}...]  (times in source seconds),
        "moods": [[from_s, to_s, "calm|rage|shocked"]...], "out": path}
Mouth follows the voice: band-passed loudness per frame, gated to word timings."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

spec = json.load(open(sys.argv[1]))
SRC, START, END, OUT, TITLE = spec["src"], spec["start"], spec["end"], spec["out"], spec["title"]
FPS, W, H, GAME_Y = 30, 1080, 1920, 520
_nl = spec["title"].count("\n") + 1
TITLE_Y = 190 if _nl > 1 else 250            # title box top
CAP_Y = TITLE_Y + 74 * _nl + 40 + 4          # captions sit right under the title, above the gameplay
KIT = os.path.join(HERE, "kit", "k{}.png")
# mood -> (mouth closed face, mouth open face)
MOODS = {"calm": (0, 1), "rage": (7, 4), "shocked": (8, 3), "sad": (5, 5), "laugh": (2, 2)}
CENSOR = {"fuck": "F**K", "fucking": "F***ING", "fuckin": "F***IN", "bitch": "B*TCH", "bitches": "B*TCHES",
          "shit": "SH*T", "dick": "D*CK"}

words = [w for w in spec["words"] if START <= w["s"] < END]
import re
BAD = re.compile(r"(fuck|shit|bitch|dick|cunt|pussy|nigg)", re.I)
def censor(word):
    word = word.strip(",.?!").upper()
    m = BAD.search(word)
    if not m:
        return word
    root = m.group(0).upper()
    return word.replace(root, root[0] + "*" * (len(root) - 2) + root[-1])
for w in words:
    w["t"] = censor(w["w"])
# caption groups: max 3 words, never across a sentence end, a comma, or a pause/cut
g, n, prev = 0, 0, None
for w in words:
    if prev is not None and (n >= 3 or prev["w"][-1:] in ".?!," or w["s"] - prev["e"] > 0.6
                             or w.get("spk", "me") != prev.get("spk", "me")):   # new speaker = new caption
        g, n = g + 1, 0
    w["g"], n, prev = g, n + 1, w

pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(START), "-t", str(END - START), "-i", SRC,
                      "-ac", "1", "-ar", "16000", "-af", "highpass=f=250,lowpass=f=3500", "-f", "s16le", "-"],
                     capture_output=True).stdout
a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
spf = 16000 // FPS
NF = len(a) // spf
env = np.array([np.sqrt((a[i * spf:(i + 1) * spf] ** 2).mean()) for i in range(NF)])
env = np.convolve(env, [0.5, 0.5], mode="same")
env = np.append(env[1:], 0)                       # open 1 frame before the sound
spoken = [w for w in words if w.get("spk", "me") == "me"]          # callouts and other voices don't move his mouth
in_word = np.array([any(w["s"] - 0.08 <= START + i / FPS < w["e"] + 0.08 for w in spoken) for i in range(NF)])
hi = max(0.020, float(np.percentile(env[in_word], 40))) if in_word.any() else 0.02
mouth, state, held = np.zeros(NF, bool), False, 0
for i in range(NF):
    want = in_word[i] and (env[i] > hi or (state and env[i] > hi * 0.6))
    if want != state and held >= 2:
        state, held = want, 0
    held += 1
    mouth[i] = state

title_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-ExtraBold.otf"), 58)
cap_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Poppins-Bold.ttf"), 92)
name_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-ExtraBold.otf"), 34)
cta_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-ExtraBold.otf"), 40)
need = {i for pair in MOODS.values() for i in pair}
faces = {i: Image.open(KIT.format(i)).convert("RGBA").resize((470, 470), Image.LANCZOS) for i in need}

def mood_at(T):
    for lo, hi_, m in spec["moods"]:
        if lo <= T < hi_:
            return m
    return "calm"

def face_for(f):
    closed, opened = MOODS[mood_at(START + f / FPS)]
    return opened if (f < NF and mouth[f]) else closed

def draw_title(img):
    d = ImageDraw.Draw(img)
    lines = TITLE.split("\n")
    widths = [d.textlength(l, font=title_font) for l in lines]
    bw, bh = max(widths) + 70, 74 * len(lines) + 40
    x0, y0 = (W - bw) // 2, TITLE_Y
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 26, fill=(255, 255, 255, 255))
    for i, l in enumerate(lines):
        d.text(((W - widths[i]) / 2, y0 + 22 + i * 74), l, font=title_font, fill=(0, 0, 0, 255))

# who is talking -> caption colors. Colton: white, current word yellow. Teammates: cyan. Enemies (proximity chat): red.
SPK = {"me": ((255, 255, 255, 255), (255, 221, 0, 255), None),
       "team": ((120, 220, 255, 255), (41, 182, 216, 255), "TEAMMATE"),
       "enemy": ((255, 140, 140, 255), (255, 59, 48, 255), "ENEMY"),
       "callout": ((255, 255, 255, 255), (255, 221, 0, 255), None)}   # DOWN!/TRIPLE! words we add, not speech
tag_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-ExtraBold.otf"), 34)

# optional setup line (Colton, Nov 25): a few words of context at the very start so a solo line makes sense to
# a stranger, e.g. "a bot just pistoled me →". spec["setup"] = text, spec["setup_until"] = seconds (default 2.2).
SETUP = spec.get("setup"); SETUP_UNTIL = float(spec.get("setup_until", 2.2))
setup_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Poppins-Bold.ttf"), 64)
def draw_setup(img, T):
    t = T - START
    if not SETUP or t >= SETUP_UNTIL:
        return False
    d = ImageDraw.Draw(img)
    txt = SETUP.upper().replace("→", "...").replace("->", "...").strip()
    while d.textlength(txt, font=setup_font) > W - 90 and setup_font.size > 40:
        globals()["setup_font"] = ImageFont.truetype(os.path.join(HERE, "fonts", "Poppins-Bold.ttf"), setup_font.size - 4)
    tw = d.textlength(txt, font=setup_font); x = (W - tw) / 2; y = CAP_Y + 8
    d.rounded_rectangle((x - 26, y - 6, x + tw + 26, y + setup_font.size + 22), radius=22, fill=(0, 0, 0, 200))
    d.text((x, y), txt, font=setup_font, fill=(255, 221, 0, 255))
    return True

def draw_caption(img, T):
    if draw_setup(img, T):
        return
    cur = [w for w in words if w["s"] <= T < w["e"] + 0.25]
    if not cur:
        return
    group = [w for w in words if w["g"] == cur[-1]["g"]]
    d = ImageDraw.Draw(img)
    parts = [w["t"] for w in group]
    total = sum(d.textlength(p, font=cap_font) for p in parts) + 28 * (len(parts) - 1)
    while total > W - 60 and len(parts) > 1:              # long words: show fewer
        group, parts = group[-1:] if cur[-1] is group[-1] else [cur[-1]], [cur[-1]["t"]]
        total = d.textlength(parts[0], font=cap_font)
    x, y = (W - total) / 2, CAP_Y
    base, hot, tag = SPK.get(cur[-1].get("spk", "me"), SPK["me"])
    if tag:                                                # small label so it's clear it isn't Colton
        tw = d.textlength(tag, font=tag_font)
        d.text(((W - tw) / 2, y + 104), tag, font=tag_font, fill=hot, stroke_width=6, stroke_fill=(0, 0, 0, 255))
    for w, p in zip(group, parts):
        col = hot if w is cur[-1] else base
        d.text((x, y), p, font=cap_font, fill=col, stroke_width=9, stroke_fill=(0, 0, 0, 255))
        x += d.textlength(p, font=cap_font) + 28

n = int((END - START) * FPS)
# corner meme reactions (Colton, Nov 26): small, top-left of the gameplay, gameplay keeps playing.
# spec["memes"] = [{"t": src_seconds, "kind": "smoked"|"bro", "dur": 1.8}]
MEME_KINDS = {"smoked": ("k6", "SMOKED", (255, 221, 0, 255), "satisfying.wav"),
              "bro": ("k8", "BRO", (255, 90, 90, 255), "embarrassed.wav")}
MEMES = [dict(m, dur=m.get("dur", 1.8)) for m in spec.get("memes", []) if m.get("kind") in MEME_KINDS and START <= m["t"] < END]
meme_imgs = {k: Image.open(os.path.join(HERE, "kit", v[0] + ".png")).convert("RGBA") for k, v in MEME_KINDS.items()}
meme_font = ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-ExtraBold.otf"), 70)
def draw_memes(img, T):
    for m in MEMES:
        t = T - m["t"]
        if not (0 <= t < m["dur"]): continue
        face, label, col, _ = MEME_KINDS[m["kind"]]
        sc = 1.15 * min(1, t / 0.15) if t < 0.15 else 1.15 - 0.15 * min(1, (t - 0.15) / 0.1)
        alpha = max(0.0, min(1.0, (m["dur"] - t) / 0.25))
        sz = max(10, int(300 * sc)); a = meme_imgs[m["kind"]].resize((sz, sz))
        if alpha < 1: a.putalpha(a.getchannel("A").point(lambda v: int(v * alpha)))
        x0, y0 = 30, GAME_Y + 110
        img.alpha_composite(a, (x0 + 150 - sz // 2, y0 + 150 - sz // 2))
        d = ImageDraw.Draw(img); tw = d.textlength(label, font=meme_font)
        d.text((x0 + 150 - tw / 2, y0 - 70), label, font=meme_font, fill=col[:3] + (int(255 * alpha),),
               stroke_width=8, stroke_fill=(0, 0, 0, int(255 * alpha)))

# kill-feed / banner blow-ups (Colton Dec 15: "you didn't show the kill feed so it looks like I just got one kill"):
# the square crop cuts off both screen edges, so show them as a big panel across the top of the gameplay.
BOXES = {"feed": (8, 390, 290, 88, 1010, 306), "banner": (1026, 74, 240, 60, 840, 210)}   # x, y, w, h at 720p -> shown w, h
ZOOMS = spec.get("zooms") or []
zfc = ""; vsrc = "base"
for i, z in enumerate(ZOOMS):
    x, y, w_, h_, ow, oh = BOXES[z["box"]]
    zfc += (f";[z{i}]crop={w_}:{h_}:{x}:{y},scale={ow}:{oh}:flags=lanczos,eq=contrast=1.25:saturation=1.3,unsharp=5:5:0.8,"
            f"pad={ow + 12}:{oh + 12}:6:6:color=0x29B6D8[zz{i}];[{vsrc}][zz{i}]overlay=(W-w)/2:{GAME_Y + 14}:enable='between(t,{z['t0'] - START:.2f},{z['t1'] - START:.2f})'[zb{i}]")
    vsrc = f"zb{i}"
ff = subprocess.Popen([
    "ffmpeg", "-loglevel", "error", "-y", "-ss", str(START), "-t", str(END - START), "-i", SRC,
    "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    *[a for m in MEMES for a in ("-i", os.path.join(HERE, "music", MEME_KINDS[m["kind"]][3]))],
    "-filter_complex",
    f"[0:v]fps={FPS},scale=1280:720,split={2 + len(ZOOMS)}[a][b]" + "".join(f"[z{i}]" for i in range(len(ZOOMS))) + ";"
    f"[a]scale=-2:{H},crop={W}:{H},gblur=sigma=30,eq=brightness=-0.15[bg];"
    f"[b]crop=720:720:280:0,scale={W}:{W}:flags=lanczos,unsharp=5:5:0.8:3:3:0.0[fg];"
    f"[bg][fg]overlay=0:{GAME_Y}[base]{zfc};[{vsrc}][1:v]overlay=0:0:format=auto[v]"
    + "".join(f";[{i + 2}:a]aresample=48000,adelay={int((m['t'] - START) * 1000)}|{int((m['t'] - START) * 1000)},volume=0.8[m{i}]" for i, m in enumerate(MEMES))
    + (f";[0:a]aresample=48000[g];[g]" + "".join(f"[m{i}]" for i in range(len(MEMES))) + f"amix=inputs={len(MEMES) + 1}:normalize=0:duration=first[aout]" if MEMES else ""),
    "-map", "[v]", "-map", "[aout]" if MEMES else "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], stdin=subprocess.PIPE)
for f in range(n):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_title(layer)
    fid = face_for(f)
    bob = -6 if (f < NF and mouth[f]) else 0
    layer.alpha_composite(faces[fid], (W - 470 - 10, GAME_Y + 1080 - 360 + bob))
    d = ImageDraw.Draw(layer)
    d.text((W - 245 - d.textlength("MrHype420", font=name_font) / 2, GAME_Y + 1080 + 105), "MrHype420",
           font=name_font, fill=(57, 255, 20, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    cta_t = "PLAY WITH ME: MRHYPE420.COM"   # standing rule Dec 12 2026: every gaming video points to mrhype420.com
    d.text(((W - d.textlength(cta_t, font=cta_font)) / 2, GAME_Y + 1080 + 185), cta_t, font=cta_font,
           fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
    draw_caption(layer, START + f / FPS)
    draw_memes(layer, START + f / FPS)
    ff.stdin.write(layer.tobytes())
ff.stdin.close(); ff.wait()
# mrhype420.com end card (2.5 s, appended after the clip; same card as every other gaming edit)
sys.path.insert(0, os.path.join(HERE, "gamehype")); import cta
os.replace(cta.do(OUT, True, add_tag=False), OUT)
print("done", n, "frames + mrhype420.com card ->", OUT)
