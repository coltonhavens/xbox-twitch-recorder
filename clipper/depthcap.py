#!/usr/bin/env python3
"""3D 'in the world' captions: extruded, perspective-tilted text pinned to the scene (tracked with optical flow),
word-by-word timing. usage: depthcap.py in.mp4 out_noaudio.mp4 chunks.json
chunks.json: [{"t0":..,"t1":..,"words":[[start,end,"WORD"],...]}, ...]  (times in clip seconds)"""
import sys, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
W, H, FPS = 1920, 1080, 30
src, dst, cj = sys.argv[1], sys.argv[2], sys.argv[3]
chunks = json.load(open(cj))
font = ImageFont.truetype(FONT, 118)
CYAN = (41, 182, 216)

RASTA = [(230, 32, 40), (255, 205, 0), (0, 160, 70)]   # red, gold, green

TEAM = (41, 200, 235)      # game's teammate cyan
ENEMY = (235, 35, 35)      # game's enemy red
tagfont = ImageFont.truetype(font.path, 54)

def word_color(role, i):
    if role in ("team", "voice"): return TEAM
    if role == "enemy": return ENEMY
    return RASTA[i % 3]          # Colton

def render_chunk(words, now, role="me", name=None):
    """Text card with 3D extrusion. Spoken word = cyan, already-said = white, upcoming = hidden."""
    shown = [w for w in words if now >= w[0] - 0.02]
    if not shown: return None
    txt = " ".join(w[2] for w in words)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(d0.textlength(txt, font=font)) + 110; th = 230
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 20
    top = 30
    if role in ("team", "enemy", "voice"):   # speaker tag so viewers know it isn't Colton
        tag = (name or "") if role == "voice" else ("ENEMY  " if role == "enemy" else "TEAMMATE  ") + (name or "")
        tc = word_color(role, 0)
        tw = max(tw, int(d0.textlength(tag, font=tagfont)) + 110)
        top = 100; th += 70
        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bw = d.textlength(tag, font=tagfont) + 40
        d.rounded_rectangle((16, 14, 16 + bw, 84), 14, fill=tc + (235,))
        d.text((36, 18), tag, font=tagfont, fill=(255, 255, 255, 255) if role == "enemy" else (0, 0, 0, 255))
    for i, w in enumerate(words):
        wt = w[2] + " "
        if now >= w[0] - 0.02:
            base_c = word_color(role, i)
            live = w[0] - 0.02 <= now <= w[1] + 0.15
            col = base_c if live else tuple(int(c * 0.78) for c in base_c)   # spoken word brightest
            for k in range(24, 0, -1):                       # extrusion: darker shade of the word's own color
                f = 0.12 + 0.012 * (24 - k)
                d.text((x + k * 1.3, top + k * 2.0), wt, font=font, fill=tuple(int(c * f) for c in base_c) + (255,))
            d.text((x, top), wt, font=font, fill=col + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        x += d0.textlength(wt, font=font)
    sh = im.split()[3].filter(ImageFilter.GaussianBlur(10))   # soft contact shadow
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0)); shadow.putalpha(sh.point(lambda v: int(v * 0.55)))
    base = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
    base.alpha_composite(shadow, (30, 34)); base.alpha_composite(im, (0, 0))
    return np.array(base)

def warp(card, cx, cy, yaw=0.42, scale=0.72):
    """Perspective tilt like the text sits on a wall facing slightly sideways."""
    h, w = card.shape[:2]; w2, h2 = w * scale, h * scale
    near, far = 1.0, 1.0 - yaw
    srcp = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dstp = np.float32([[cx - w2 / 2, cy - h2 / 2 * near], [cx + w2 / 2, cy - h2 / 2 * far],
                       [cx + w2 / 2, cy + h2 / 2 * far], [cx - w2 / 2, cy + h2 / 2 * near]])
    M = cv2.getPerspectiveTransform(srcp, dstp)
    return cv2.warpPerspective(card, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

rd = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", f"scale={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
mask = np.zeros((H // 2, W // 2), np.uint8); mask[60:330, 140:620] = 255      # track the scene upper-left/middle, not gun or HUD
prev = None; ax, ay = 0.0, 0.0; i = 0
while True:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    g = cv2.cvtColor(cv2.resize(fr, (W // 2, H // 2)), cv2.COLOR_BGR2GRAY)
    if prev is not None:
        p0 = cv2.goodFeaturesToTrack(prev, 120, 0.01, 8, mask=mask)
        if p0 is not None:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
            ok = st.ravel() == 1
            if ok.sum() > 8:
                dxy = np.median((p1[ok] - p0[ok]).reshape(-1, 2), axis=0) * 2
                ax += float(np.clip(dxy[0], -60, 60)); ay += float(np.clip(dxy[1], -40, 40))
    prev = g
    t = i / FPS
    for c in chunks:
        if c["t0"] <= t <= c["t1"]:
            if c.get("reset_at") is None: c["reset_at"] = (ax, ay)
            card = render_chunk(c["words"], t, c.get("role", "me"), c.get("name"))
            if card is not None:
                ox, oy = ax - c["reset_at"][0], ay - c["reset_at"][1]
                ox = float(np.clip(ox * 0.6, -150, 150)); oy = float(np.clip(oy * 0.6, -70, 70))   # follow the scene, never fly off
                c["sx"] = c.get("sx", ox) * 0.7 + ox * 0.3; c["sy"] = c.get("sy", oy) * 0.7 + oy * 0.3
                lay = warp(card, 760 + c["sx"], 360 + c["sy"])
                a = lay[..., 3:4].astype(np.float32) / 255 * 0.96
                rgb = lay[..., :3][..., ::-1].astype(np.float32)
                fr = (fr * (1 - a) + rgb * a).astype(np.uint8)
    wr.stdin.write(fr.tobytes()); i += 1
wr.stdin.close(); wr.wait(); print("frames", i)
