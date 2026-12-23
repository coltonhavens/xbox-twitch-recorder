"""One-shot dopamine engine (Colton Dec 23 2026): one source clip -> vertical 1080x1920 edit with the DOPAMINE STACK.
A timeline is a list of pieces; every output frame maps to a source time. Effects are keyed to OUTPUT time.
Pieces: ("play", a, b, speed)  ("freeze", t, dur)  ("rev", a, b, dur)
"""
import subprocess, numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import butter, sosfilt

FPS = 30; SR = 48000; W, H = 1080, 1920
CL = "/home/claude/xbox-twitch-recorder/clipper"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POPP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
YEL = (255, 214, 0); GRN = (0, 210, 90); RED = (235, 40, 40); WHT = (255, 255, 255); CYAN = (41, 182, 216)

# ---------------- source ----------------
class Source:
    def __init__(self, path, t0, t1):
        cap = cv2.VideoCapture(path); self.fps = cap.get(5)
        self.i0 = int(t0 * self.fps); cap.set(cv2.CAP_PROP_POS_FRAMES, self.i0)
        self.frames = []
        for _ in range(int((t1 - t0) * self.fps) + 2):
            ok, f = cap.read()
            if not ok: break
            self.frames.append(f)
        a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        self.audio = np.frombuffer(a, np.float32).reshape(-1, 2).copy()
    def frame(self, t):
        i = int(round(t * self.fps)) - self.i0
        return self.frames[max(0, min(len(self.frames) - 1, i))]
    def aud(self, a, b):
        return self.audio[max(0, int(a * SR)):max(0, int(b * SR))]

# ---------------- timeline ----------------
def build_map(pieces):
    """returns list of src times per output frame, and audio array of game sound, and piece out-starts"""
    ts = []; aud = []; starts = []
    for p in pieces:
        starts.append(len(ts) / FPS)
        if p[0] == "play":
            _, a, b, sp = p; n = int(round((b - a) / sp * FPS))
            ts += [a + k / FPS * sp for k in range(n)]
            seg = SRC.aud(a, b)
            if sp != 1 and len(seg):
                m = int(len(seg) / sp); x = np.linspace(0, len(seg) - 1, m)
                seg = np.stack([np.interp(x, np.arange(len(seg)), seg[:, c]) for c in (0, 1)], 1)
            aud.append(seg[:int(n / FPS * SR)])
            pad = int(n / FPS * SR) - len(aud[-1])
            if pad > 0: aud.append(np.zeros((pad, 2), np.float32))
        elif p[0] == "freeze":
            _, t, d = p; n = int(round(d * FPS)); ts += [t] * n
            aud.append(np.zeros((int(n / FPS * SR), 2), np.float32))
        elif p[0] == "rev":
            _, a, b, d = p; n = int(round(d * FPS))
            ts += [b - (b - a) * k / max(1, n - 1) for k in range(n)]
            seg = SRC.aud(a, b)[::-1]; m = int(n / FPS * SR)
            x = np.linspace(0, len(seg) - 1, m)
            seg = np.stack([np.interp(x, np.arange(len(seg)), seg[:, c]) for c in (0, 1)], 1)
            aud.append((seg * np.linspace(1, 0.2, m)[:, None]).astype(np.float32))
    return ts, np.concatenate(aud).astype(np.float32), starts

def out_time(pieces, src_t):
    """output time where source time src_t first plays"""
    t = 0.0
    for p in pieces:
        if p[0] == "play":
            _, a, b, sp = p
            if a <= src_t < b: return t + (src_t - a) / sp
            t += round((b - a) / sp * FPS) / FPS
        elif p[0] == "freeze": t += round(p[2] * FPS) / FPS
        elif p[0] == "rev": t += round(p[3] * FPS) / FPS
    return None

# ---------------- text ----------------
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

_tc = {}
def text3d(txt, size, color, fontp=ANTON, depth=10, stroke=6):
    k = (txt, size, color, fontp, depth)
    if k in _tc: return _tc[k]
    f = font(fontp, size); bb = f.getbbox(txt, stroke_width=stroke)
    w, h = bb[2] - bb[0] + depth + 20, bb[3] - bb[1] + depth + 20
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 10 - bb[0], 10 - bb[1]
    dark = tuple(int(c * 0.35) for c in color)
    for i in range(depth, 0, -1):
        d.text((ox + i, oy + i), txt, font=f, fill=dark + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    d.text((ox, oy), txt, font=f, fill=color + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    _tc[k] = im; return im

def flat(txt, size, color, fontp=POPP, bg=None, pad=18):
    k = ("flat", txt, size, color, fontp, bg)
    if k in _tc: return _tc[k]
    f = font(fontp, size); bb = f.getbbox(txt)
    w, h = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    im = Image.new("RGBA", (w, h), bg + (235,) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), txt, font=f, fill=color + (255,), stroke_width=0 if bg else 4, stroke_fill=(0, 0, 0, 255))
    _tc[k] = im; return im

def pop_scale(dt):
    """overshoot pop: 1.5 -> 0.92 -> 1.0 in ~0.2s"""
    if dt < 0: return 0
    if dt < 0.08: return 1.5 - (dt / 0.08) * 0.58
    if dt < 0.18: return 0.92 + (dt - 0.08) / 0.10 * 0.08
    return 1.0

def paste_center(canvas, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0 or alpha <= 0: return
    if abs(scale - 1) > 0.01:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1:
        im = im.copy(); a = im.split()[3].point(lambda v: int(v * alpha)); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------------- synth sfx ----------------
def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def sfx_bass(d=0.7):
    n = int(d * SR); t = np.arange(n) / SR; f = 38 + 60 * np.exp(-t / 0.06)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.28)
    x += 0.5 * np.random.randn(n) * env(n, 0.0005, 0.012)
    return np.tanh(1.6 * x) * 0.9
def sfx_chime(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (0.5 * np.sin(2 * np.pi * 1568 * t) + 0.35 * np.sin(2 * np.pi * 2349 * t) + 0.2 * np.sin(2 * np.pi * 3136 * t)) * env(n, 0.001, 0.12) * 0.55
def sfx_whoosh(d=0.35):
    n = int(d * SR); x = np.random.randn(n)
    sos = butter(2, [400, 4000], "band", fs=SR, output="sos"); x = sosfilt(sos, x)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2; return x * e * 0.25
def sfx_riser(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR; x = np.random.randn(n)
    sos = butter(2, 2500, "high", fs=SR, output="sos"); x = sosfilt(sos, x) * (t / d) ** 2 * 0.18
    x += np.sin(2 * np.pi * np.cumsum(300 + 900 * (t / d) ** 2) / SR) * (t / d) ** 2 * 0.12
    return x
def sfx_tape(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; f = 220 * (1 - t / d) + 30
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 * (1 - t / d)
def wav(path):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).copy()
def mono2(x): return np.stack([x, x], 1).astype(np.float32) if x.ndim == 1 else x
def add(buf, x, t, g=1.0):
    x = mono2(x); i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf) or len(x) == 0: return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i] * g
def lowpass_window(x, t0, t1, fc, sr=SR):
    i0, i1 = int(t0 * sr), int(t1 * sr); sos = butter(2, fc, "low", fs=sr, output="sos")
    x[i0:i1] = sosfilt(sos, x[i0:i1], axis=0)

# ---------------- frame fx ----------------
def grade(img, g):
    if not g: return img
    f = img.astype(np.float32)
    if "gain" in g: f *= np.array(g["gain"], np.float32)[::-1]  # rgb -> bgr
    if "contrast" in g: f = (f - 128) * g["contrast"] + 128
    if "sat" in g:
        gray = f.mean(2, keepdims=True); f = gray + (f - gray) * g["sat"]
    if "bright" in g: f *= g["bright"]
    return np.clip(f, 0, 255).astype(np.uint8)

_vig = {}
def vignette(img, s):
    if s <= 0: return img
    h, w = img.shape[:2]
    if (h, w) not in _vig:
        y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]; _vig[(h, w)] = np.clip(np.sqrt(x * x + y * y) / 1.2, 0, 1).astype(np.float32)
    m = 1 - s * _vig[(h, w)] ** 1.6
    return (img * m[..., None]).astype(np.uint8)

def rgb_split(img, k):
    if k <= 0: return img
    out = img.copy(); out[:, k:, 2] = img[:, :-k, 2]; out[:, :-k, 0] = img[:, k:, 0]; return out

def square_crop(fr, cx, cy, side, out=1080):
    side = int(side); x0 = int(np.clip(cx - side / 2, 0, fr.shape[1] - side)); y0 = int(np.clip(cy - side / 2, 0, fr.shape[0] - side))
    return cv2.resize(fr[y0:y0 + side, x0:x0 + side], (out, out), interpolation=cv2.INTER_CUBIC)

def sharpen(img, a=0.6):
    bl = cv2.GaussianBlur(img, (0, 0), 1.2); return cv2.addWeighted(img, 1 + a, bl, -a, 0)

_bgc = {}
def background(fr, key):
    b = cv2.resize(fr, (120, 68)); b = cv2.GaussianBlur(b, (0, 0), 3)
    b = cv2.resize(b, (int(1920 * 16 / 9) + 4, 1920))
    x0 = (b.shape[1] - W) // 2; return (b[:, x0:x0 + W] * 0.38).astype(np.uint8)

def magnifier(canvas_bgr, fr, box, dst, w, border=(0, 214, 255)):
    x0, y0, x1, y1 = box; crop = fr[y0:y1, x0:x1]; h = int(w * (y1 - y0) / (x1 - x0))
    im = sharpen(cv2.resize(crop, (w, h), interpolation=cv2.INTER_CUBIC), 0.5)
    X, Y = dst; X = int(X - w / 2); Y = int(Y - h / 2)
    cv2.rectangle(canvas_bgr, (X - 6, Y - 6), (X + w + 5, Y + h + 5), border, -1)
    canvas_bgr[Y:Y + h, X:X + w] = im

# ---------------- render ----------------
def render(pieces, fx, out, audio_fn, layout="square"):
    """fx: function(t_out, src_t) -> dict of effect params; audio_fn(game_audio, dur) -> mixed stereo"""
    ts, game, _ = build_map(pieces); n = len(ts); dur = n / FPS
    tmp = out + ".v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k, st in enumerate(ts):
        t = k / FPS; e = fx(t, st); fr = SRC.frame(st)
        if layout == "square":
            canvas = np.zeros((H, W, 3), np.uint8) if e.get("bg") == "black" else background(fr, st)
            z = e.get("zoom", 1.0); sx, sy = e.get("shake", (0, 0)); cx, cy = e.get("center", (640, 360))
            fw, fh = e.get("frame", (1080, 1080))
            if (fw, fh) == (1080, 1080):
                main = square_crop(fr, cx + sx, cy + sy, e.get("side", 720) / z)
            else:
                ch = 720 / z; cw = ch * fw / fh
                if cw > 1280: cw = 1280 / z; ch = cw * fh / fw
                x0 = int(np.clip(cx + sx - cw / 2, 0, 1280 - cw)); y0c = int(np.clip(cy + sy - ch / 2, 0, 720 - ch))
                main = cv2.resize(fr[y0c:y0c + int(ch), x0:x0 + int(cw)], (fw, fh), interpolation=cv2.INTER_CUBIC)
            main = sharpen(main, 0.45)
            main = grade(main, e.get("grade"))
            if e.get("post"): main = e["post"](main)
            main = vignette(main, e.get("vig", 0)); main = rgb_split(main, e.get("rgb", 0))
            y0 = e.get("y0", (H - fh) // 2); canvas[y0:y0 + fh] = main
            if e.get("bars"): canvas[:e["bars"]] = 0; canvas[H - e["bars"]:] = 0
        else:
            canvas = e["compose"](fr, st, t)
        for m in e.get("mags", []): magnifier(canvas, SRC.frame(m.get("src_t", st)), m["box"], m["dst"], m["w"], m.get("border", (0, 214, 255)))
        if e.get("flash", 0) > 0:
            canvas = cv2.addWeighted(canvas, 1 - e["flash"], np.full_like(canvas, 255), e["flash"], 0)
        if e.get("black", 0) > 0: canvas = (canvas * (1 - e["black"])).astype(np.uint8)
        ov = e.get("overlays")
        if ov:
            pim = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).convert("RGBA")
            for o in ov: paste_center(pim, *o)
            canvas = cv2.cvtColor(np.array(pim.convert("RGB")), cv2.COLOR_RGB2BGR)
        p.stdin.write(canvas.tobytes())
    p.stdin.close(); p.wait()
    mix = audio_fn(game, dur)
    pk = np.abs(mix).max() + 1e-9
    mix = np.tanh(mix / pk * 1.6) / np.tanh(1.6) * 0.89   # soft limiter, peak -1 dB
    mix = mix.astype(np.float32)
    aw = out + ".a.f32"; mix.tofile(aw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", aw,
                    "-c:v", "libx264", "-preset", "medium", "-b:v", "9M", "-maxrate", "10M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp); os.remove(aw)
    return dur

SRC = None
def load(path, t0, t1):
    global SRC; SRC = Source(path, t0, t1); return SRC
