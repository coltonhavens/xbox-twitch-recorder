# Dopamine (K5) hit on top of the finished full-game video: flash, roll, flare, punch-zoom, RGB split + bass/chime on every shot.
import json, math, subprocess, numpy as np, cv2
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SRC, OUT = "full_1080p.mp4", "hit_video.mp4"; W, H, FPS, SR = 1920, 1080, 30, 48000
hits = json.load(open("hits.json"))
def roll(img, deg, scale):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), deg, scale * (1 + abs(deg) * 0.02))
    return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
Y = np.arange(H)[:, None]; cy = H * 0.5
STREAK = np.exp(-((Y - cy) / 6) ** 2); GLOW = np.exp(-((Y - cy) / 60) ** 2) * 0.25
COL = np.array([255, 190, 90], np.float32)
def flare(img, a):
    f = img.astype(np.float32); f += ((STREAK + GLOW) * a)[..., None] * COL; return np.clip(f, 0, 255).astype(np.uint8)
def fx(img, t):
    past = [(t - x, i) for i, x in enumerate(hits) if 0 <= t - x < 0.7]
    if not past: return img
    dt, i = min(past)
    rl = (6 if i % 2 == 0 else -6) * math.exp(-dt / 0.18); fl = 0.9 * math.exp(-dt / 0.12)
    z = 1 + 0.15 * math.exp(-dt / 0.15); rgb = int(12 * math.exp(-dt / 0.1))
    img = roll(img, rl, z)
    if fl > 0.02: img = flare(img, fl)
    if rgb >= 1:
        b, g, r = cv2.split(img); img = cv2.merge([np.roll(b, -rgb, 1), g, np.roll(r, rgb, 1)])
    if dt < 0.05: img = cv2.addWeighted(img, 0.5, np.full_like(img, 255), 0.5, 0)
    return img
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
k = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = k / FPS
    enc.stdin.write(fx(f.copy(), t).tobytes() if any(0 <= t - x < 0.7 for x in hits) else b); k += 1
enc.stdin.close(); enc.wait(); print("frames", k)
# audio: the first video's mix (his voice, ducking, music) + bass hit and chime on every shot
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64).copy()
def env(n, at, d): t = np.arange(n) / SR; return np.minimum(1, t / at) * np.exp(-t / d)
n = int(0.7 * SR); t = np.arange(n) / SR; f = 38 + 60 * np.exp(-t / 0.06)
rng = np.random.default_rng(1)
bass = np.tanh(1.6 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.28) + 0.5 * rng.standard_normal(n) * env(n, 0.0005, 0.012))) * 0.9
m = int(0.5 * SR); t2 = np.arange(m) / SR
chime = (0.5 * np.sin(2 * np.pi * 1568 * t2) + 0.35 * np.sin(2 * np.pi * 2349 * t2) + 0.2 * np.sin(2 * np.pi * 3136 * t2)) * env(m, 0.001, 0.12) * 0.55
for x in hits:
    i = int(x * SR); j = min(len(a), i + n); a[i:j] += (bass[:j - i] * 0.45)[:, None]
    i2 = int((x + 0.05) * SR); j2 = min(len(a), i2 + m); a[i2:j2] += (chime[:j2 - i2] * 0.22)[:, None]
a *= 1.25; pk = np.abs(a).max(1); envl = maximum_filter1d(pk, size=480)
g = uniform_filter1d(np.minimum(1.0, 0.82 / np.maximum(envl, 1e-9)), size=240); g = np.minimum(g, np.minimum(1.0, 0.84 / np.maximum(pk, 1e-9)))
(a * g[:, None]).astype(np.float32).tofile("hit_audio.f32")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "hit_audio.f32", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "full_hits_1080p.mp4"], check=True)
print("done")
