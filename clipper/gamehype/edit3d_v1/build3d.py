# MrHype420 "3D edit" v1 (Colton Dec 15: "start from scratch on a new video... these videos give like a 3D edit feel").
# New moment: VOD 2957978413 (Dec 13 Warzone) ~5733-5741: inside the building, out the window, close-range down on
# Texans_90jc (ENEMY DOWNED 5736.33) and the finish (feed: MrHype4202325 [rifle] Texans_90jc), "I could hear somebody around".
# 3D tricks (all from AI depth maps, Depth Anything V2): 2.5D camera orbit on freeze frames (parallax by depth),
# text placed INSIDE the scene (foreground occludes it), depth-of-field rack focus, 3D perspective camera tilt on live
# footage, optical-flow slow-mo ramp into the shot, drop + impact on the shot.
import numpy as np, cv2, subprocess, json, os, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir("/home/claude/w3d")
CL = "/home/claude/xbox-twitch-recorder/clipper"; FONT = CL + "/fonts/Inter-ExtraBold.otf"
SRC, T0 = "w.mp4", 5725.0            # w.mp4 starts at VOD 5725
W, H, FPS = 1280, 720, 30
A, SLOW0, SHOT, FIN, LINE1, END = 5733.3, 5735.9, 5736.35, 5737.1, 5741.3, 5741.3
RED, GOLD, GRN = (230, 32, 40), (255, 205, 0), (0, 160, 70)
from transformers import pipeline
dpipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
def depth(fr):
    d = np.array(dpipe(Image.fromarray(fr))["predicted_depth"].squeeze(), dtype=np.float32)
    d = cv2.resize(d, (W, H)); d = (d - d.min()) / (d.max() - d.min() + 1e-6)       # 1 = near
    return cv2.GaussianBlur(d, (0, 0), 3)
def frames(t0, t1, slow=1.0):
    vf = f"scale={W}:{H},fps=30" if slow == 1 else f"scale={W}:{H},setpts=PTS/{slow},minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0 - T0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", SRC, "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
    return out
def grade(f):
    f = cv2.convertScaleAbs(f, alpha=1.08, beta=-4)
    hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.3, 0, 255)
    f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.38 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    return np.clip(f * v[..., None], 0, 255).astype(np.uint8)
def parallax(img, d, dx, dy, zoom, zd=0.08):
    """2.5D camera: move the camera by (dx, dy) px and zoom; near pixels move more (backward map, depth at dest)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    s = zoom * (1 + zd * (d - 0.5))
    mx = (xx - W / 2) / s + W / 2 - dx * d; my = (yy - H / 2) / s + H / 2 - dy * d
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def dof(img, d, focus, strength=9):
    bl = cv2.GaussianBlur(img, (0, 0), strength); a = np.clip(np.abs(d - focus) * 2.2, 0, 1)[..., None]
    return (img * (1 - a) + bl * a).astype(np.uint8)
def text_card(words, size=150, colors=None):
    f = ImageFont.truetype(FONT, size); d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(d0.textlength(" ".join(words), font=f)) + 60; im = Image.new("RGBA", (tw, size + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for i, w in enumerate(words):
        c = (colors or [RED, GOLD, GRN])[i % 3]
        for k in range(18, 0, -1): d.text((x + k * 1.2, 20 + k * 1.6), w, font=f, fill=tuple(int(v * (0.15 + 0.02 * (18 - k))) for v in c) + (255,))
        d.text((x, 20), w, font=f, fill=c + (255,), stroke_width=4, stroke_fill=(0, 0, 0, 255)); x += d0.textlength(w + " ", font=f)
    return np.array(im)
def place_text(img, d, card, cx, cy, plane, yaw=0.25, scale=1.0):
    """Text inside the scene: perspective-tilted card, and everything nearer than `plane` stays in front of it."""
    h, w = card.shape[:2]; w2, h2 = w * scale, h * scale
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    dst = np.float32([[cx - w2 / 2, cy - h2 / 2], [cx + w2 / 2, cy - h2 / 2 * (1 - yaw)], [cx + w2 / 2, cy + h2 / 2 * (1 - yaw)], [cx - w2 / 2, cy + h2 / 2]])
    lay = cv2.warpPerspective(card, cv2.getPerspectiveTransform(src, dst), (W, H)).astype(np.float32)
    a = lay[..., 3:4] / 255 * (1 - np.clip((d - plane) * 12, 0, 1))[..., None]      # occluded by nearer pixels
    return (img * (1 - a) + lay[..., :3] * a).astype(np.uint8)
def tilt(img, yaw, pitch=0.0, roll=0.0, zoom=1.08):
    """3D camera turn on live footage: perspective warp of the frame (fills the edges by zoom)."""
    cx, cy = W / 2, H / 2; f = 1.2 * W
    R = cv2.Rodrigues(np.array([pitch, yaw, roll], np.float64))[0]
    K = np.array([[f * zoom, 0, cx], [0, f * zoom, cy], [0, 0, 1]]); Ki = np.linalg.inv(np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]]))
    return cv2.warpPerspective(img, K @ R @ Ki, (W, H), borderMode=cv2.BORDER_REFLECT)
def whip(img, k=41):
    ker = np.zeros((1, k), np.float32); ker[0, :] = 1 / k; return cv2.filter2D(img, -1, ker)

w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "land.mp4"], stdin=subprocess.PIPE)
out_t = [0.0]; marks = {}
def emit(f):
    w.stdin.write(np.ascontiguousarray(f).tobytes()); out_t[0] += 1 / FPS

# 1) HOOK: freeze on the close-range down (enemy in your face, blood), 2.5D orbit + text inside the scene
hook = frames(5736.40, 5736.45)[0]; dh = depth(hook)
card1 = text_card(["POINT"], 150, [RED]); card2 = text_card(["BLANK"], 150, [GOLD])
N = 48
for k in range(N):
    u = k / (N - 1); e = u * u * (3 - 2 * u)
    f = parallax(hook, dh, -70 + 140 * e, -18 + 30 * e, 1.0 + 0.16 * e, zd=0.25)
    df = parallax((dh * 255).astype(np.uint8), dh, -70 + 140 * e, -18 + 30 * e, 1.0 + 0.16 * e, zd=0.25).astype(np.float32) / 255
    f = dof(f, df, 0.95, 7)
    f = place_text(f, df, card1, 600 + 30 * e, 215, plane=0.62, yaw=0.2, scale=0.62 + 0.1 * e)
    f = place_text(f, df, card2, 690 + 30 * e, 345, plane=0.8, yaw=0.2, scale=0.62 + 0.1 * e)
    emit(grade(f))
for k in range(4): emit(whip(grade(hook), 61 - 12 * k))             # whip back in time
marks["game_start"] = out_t[0]
# 2) real time: inside -> out the window, 3D camera swing that settles
live = frames(A, SLOW0)
for i, f in enumerate(live):
    t = i / FPS; s = max(0.0, 1 - t / 1.4)
    f = tilt(f, yaw=0.20 * s * s, pitch=-0.05 * s, roll=0.06 * s * s + 0.012 * np.sin(t * 2), zoom=1.08 + 0.12 * s)
    if i: f = cv2.addWeighted(f, 0.72, prev, 0.28, 0)              # motion blur
    prev = f; emit(grade(f))
# 3) slow-mo ramp into the shot: rack focus onto the enemy + push-in
sl = frames(SLOW0, SHOT, 0.3)
for i, f in enumerate(sl):
    u = i / max(1, len(sl) - 1)
    d = depth(f); f = dof(f, d, 0.9, 6 + 4 * u)
    f = tilt(f, yaw=-0.04 * u, roll=-0.03 * u, zoom=1.05 + 0.18 * u * u)
    emit(grade(f))
marks["shot"] = out_t[0]
# 4) the shot: impact + DOWN! inside the scene, then the finish in real time
rt = frames(SHOT, LINE1)
dn = text_card(["DOWN!"], 170, [GOLD]); fn = text_card(["FINISHED!"], 150, [GRN])
for i, f in enumerate(rt):
    t = i / FPS; g = SHOT + t
    z = 1.18 - 0.18 * min(1, t / 0.3); sh = 18 * np.exp(-t * 7)
    f = tilt(f, yaw=0.01 * np.sin(t * 40) * sh / 18, roll=0.015 * np.cos(t * 33) * sh / 18, zoom=z)
    if g < SHOT + 1.0 or FIN <= g < FIN + 1.0:
        d = depth(f)
        if g < SHOT + 1.0: f = place_text(f, d, dn, 640, 230, plane=0.7, yaw=0.18, scale=0.62)
        else: f = place_text(f, d, fn, 640, 230, plane=0.7, yaw=-0.18, scale=0.5)
    f = grade(f)
    if t < 0.07: f = cv2.addWeighted(f, 0.45, np.full_like(f, (255, 255, 255)), 0.55, 0)
    elif t < 0.14: f = cv2.addWeighted(f, 0.6, np.full_like(f, GOLD), 0.4, 0)
    elif t < 0.3: f[..., 0] = np.roll(f[..., 0], 10, axis=1); f[..., 1] = np.roll(f[..., 1], -10, axis=1)
    emit(f)
# 5) outro: last frame, 2.5D pull-back
last = rt[-1]; dl = depth(last)
for k in range(30):
    e = k / 29; emit(grade(parallax(last, dl, 50 * e, -10 * e, 1.12 - 0.12 * e, zd=0.25)))
w.stdin.close(); w.wait()
marks["end"] = out_t[0]; marks["rt0"] = marks["shot"]
json.dump(marks, open("marks.json", "w")); print(marks, "live", len(live), "slow", len(sl), "rt", len(rt))
