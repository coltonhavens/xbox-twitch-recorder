"""5 CINEMATIC one-shot styles (Colton Dec 23 2026: "try 5 new editing styles... think like cinematic").
Same clip as styles.py (Shipment quickscope KINGSLAYER triple). usage: cine.py RAW.mp4 OUTDIR [c1..c5]
Rule from his review of styles v1-v5: no tier cards, no fake TV graphics, very little text. Sound design + picture do the work."""
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import engine as E
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFont

RAW, OUT = sys.argv[1], sys.argv[2]; WANT = sys.argv[3:] or ["c1", "c2", "c3", "c4", "c5"]
S = [9.176, 12.045, 14.047]; BANF = 17.74
E.load(RAW, 7.5, 19.5)
FR = (1080, 1350); SR = E.SR
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LIGHT = "/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf"

class TL:
    def __init__(s): s.p = []; s.t = 0.0; s.m = {}
    def play(s, a, b, sp=1.0):
        if b > a: s.p.append(("play", a, b, sp)); s.t += round((b - a) / sp * E.FPS) / E.FPS
    def freeze(s, t, d): s.p.append(("freeze", t, d)); s.t += round(d * E.FPS) / E.FPS
    def mark(s, k): s.m[k] = s.t; return s.t

def spaced(txt, size, color=(255, 255, 255), fontp=LIGHT, track=0.25):
    f = E.font(fontp, size); ws = [f.getlength(c) for c in txt]; gap = size * track
    w = int(sum(ws) + gap * (len(txt) - 1) + 20); h = int(size * 1.5)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 10
    for c, cw in zip(txt, ws): d.text((x, 5), c, font=f, fill=color + (255,)); x += cw + gap
    return im

def fade(t, a, b, fi=0.25, fo=0.25):
    if t < a or t > b: return 0
    return max(0, min(1, (t - a) / fi, (b - t) / fo))

# ---------- picture post fx ----------
_grain = [np.random.default_rng(k).normal(0, 1, (FR[1] // 2, FR[0] // 2)).astype(np.float32) for k in range(6)]
def grain(img, amt, k):
    g = cv2.resize(_grain[k % 6], (img.shape[1], img.shape[0]))
    return np.clip(img.astype(np.float32) + g[..., None] * amt, 0, 255).astype(np.uint8)
def teal_orange(img, s=1.0):
    f = img.astype(np.float32) / 255; l = f.mean(2, keepdims=True)
    sh = np.array([0.10, 0.05, -0.06], np.float32) * s       # BGR: shadows teal
    hi = np.array([-0.08, 0.02, 0.10], np.float32) * s       # highlights orange
    f = f + sh * (1 - l) * 0.6 + hi * l * 0.6
    f = (f - 0.5) * 1.12 + 0.5
    return np.clip(f * 255, 0, 255).astype(np.uint8)
def color_pop(img):
    f = img.astype(np.float32); b, g, r = f[..., 0], f[..., 1], f[..., 2]
    red = np.clip((r - np.maximum(g, b) * 1.35) / 40, 0, 1)[..., None]
    gray = (0.3 * r + 0.59 * g + 0.11 * b)[..., None]; gray = np.clip((gray - 128) * 1.25 + 120, 0, 255)
    out = gray * (1 - red) + f * red
    out[..., 2] = np.where(red[..., 0] > 0, np.clip(out[..., 2] * 1.15, 0, 255), out[..., 2])
    return out.astype(np.uint8)
_emask = {}
def edge_blur(img, s):
    if s <= 0: return img
    h, w = img.shape[:2]
    if (h, w) not in _emask:
        y, x = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]; _emask[(h, w)] = np.clip((np.sqrt(x * x * 1.2 + y * y) - 0.45) / 0.6, 0, 1).astype(np.float32)[..., None]
    bl = cv2.GaussianBlur(img, (0, 0), 14); m = _emask[(h, w)] * s
    return (img * (1 - m) + bl * m).astype(np.uint8)
def roll(img, deg, scale=1.0):
    if abs(deg) < 0.05 and scale == 1: return img
    h, w = img.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, scale * (1 + abs(deg) * 0.02))
    return cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)
def whip(img, px):
    if px < 2: return img
    k = np.zeros((1, int(px)), np.float32); k[:] = 1 / int(px); return cv2.filter2D(img, -1, k)
def flare(img, a):
    if a <= 0: return img
    h, w = img.shape[:2]; f = img.astype(np.float32); y = np.arange(h)[:, None]; cy = h * 0.5
    streak = np.exp(-((y - cy) / 6) ** 2) * a; glow = np.exp(-((y - cy) / 60) ** 2) * a * 0.25
    col = np.array([255, 190, 90], np.float32)                 # BGR blue-ish anamorphic streak
    f += (streak + glow)[..., None] * col; return np.clip(f, 0, 255).astype(np.uint8)

# ---------- sound design ----------
def lp(x, fc): return sosfilt(butter(2, fc, "low", fs=SR, output="sos"), x, axis=0)
def hp(x, fc): return sosfilt(butter(2, fc, "high", fs=SR, output="sos"), x, axis=0)
def drone(d, f0=55):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f0 * m * t + m) / m for m in (1, 2, 3, 1.5)) * 0.12
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t); return lp(x, 900) * np.minimum(1, t / 1.0)
def braaam(d=2.2, f0=43.65):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for det in (-0.6, 0, 0.7): ph = 2 * np.pi * (f0 + det) * t; x += 2 * (ph / (2 * np.pi) % 1) - 1
    x = lp(x, 700) * np.minimum(1, t / 0.05) * np.exp(-t / 1.1); return np.tanh(x * 1.4) * 0.6
def sub_drop(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR; f = 90 * np.exp(-t / 0.35) + 28
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7) * 0.9
def heartbeat(bpm_fn, d):
    n = int(d * SR); x = np.zeros(n); t = 0.0
    while t < d - 0.4:
        for off, g in ((0, 1.0), (0.16, 0.7)):
            i = int((t + off) * SR); m = min(n - i, int(0.2 * SR))
            if m > 0: tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * np.pi * 48 * tt) * np.exp(-tt / 0.05) * g * 0.9
        t += 60 / bpm_fn(t)
    return x
def breath(d=1.0):
    n = int(d * SR); x = hp(lp(np.random.randn(n), 1800), 300); return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.12
def ring(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 3900 * t) * np.exp(-t / 0.6) * 0.06
def rev_swell(d=0.6):
    n = int(d * SR); x = lp(np.random.randn(n), 3000) * np.exp(-np.arange(n) / SR / 0.18); return x[::-1] * 0.35

def stack(dur, layers):
    buf = np.zeros((int(dur * SR) + 1, 2), np.float32)
    for x, t, g in layers: E.add(buf, np.asarray(x, np.float32), t, g)
    return buf

def gamebuf(game, dur, g=1.0):
    b = np.zeros((int(dur * SR) + 1, 2), np.float32); x = game[:len(b)]; b[:len(x)] = x * g; return b

def out(name): os.makedirs(OUT, exist_ok=True); return os.path.join(OUT, name)

# =================== C1 FILM ===================
def c1():
    """4:5 film frame on black, teal/orange + grain, slow push-in through each scope-in, speed ramp to 0.2x on the hit,
    cut to black + silence between kills, drone + boom only. End: banner, fade, letter-spaced line."""
    tl = TL(); tl.play(8.6, S[0] - 0.35)
    for i, s in enumerate(S):
        if i: tl.mark(f"blk{i}"); tl.freeze(s, 0.28); tl.play(s - 0.9, s - 0.35)
        tl.mark(f"push{i}"); tl.play(s - 0.35, s, 0.5); tl.mark(f"imp{i}")
        tl.play(s, s + 0.12, 0.2); tl.play(s + 0.12, s + 0.45, 0.5); tl.mark(f"end{i}")
    tl.mark("blk3"); tl.freeze(BANF, 0.25); tl.play(BANF - 0.05, BANF + 0.6); tl.mark("fade"); tl.freeze(BANF + 0.6, 2.0)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    line = spaced("3 SHOTS.  3 KILLS.  0 MISSES.", 60, fontp=E.POPP, track=0.15)
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "zoom": 1.0}
        for i in range(3):
            if M[f"push{i}"] <= t < imps[i]: e["zoom"] = 1 + 0.12 * (t - M[f"push{i}"]) / (imps[i] - M[f"push{i}"])
            dt = t - imps[i]
            if 0 <= dt < 0.9: e["zoom"] = 1.12 + 0.06 * math.exp(-dt / 0.2); e["shake"] = (6 * math.exp(-dt / 0.1) * math.sin(dt * 80), 0)
            if 0 <= dt < 0.07: e["flash"] = 0.25
        k = int(t * 24) % 6
        e["post"] = lambda m, k=k: grain(teal_orange(m), 9, k)
        e["vig"] = 0.45
        for b in ("blk1", "blk2", "blk3"):
            if M[b] <= t < M[b] + 0.27: e["black"] = 1.0
        if t >= M["fade"]: e["black"] = min(1, (t - M["fade"]) / 0.6)
        e["overlays"] = [(line, 540, 960, fade(t, M["fade"] + 0.5, 99, 0.4))] if t >= M["fade"] else []
        return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.9)
        for b in ("blk1", "blk2", "blk3"): i0 = int(M[b] * SR); g[i0:i0 + int(0.27 * SR)] = 0
        i0 = int(M["fade"] * SR); g[i0:] *= np.linspace(1, 0, len(g) - i0)[:, None]
        L = [(drone(dur), 0, 1.0)]
        for x in imps: L += [(sub_drop(), x, 1.0), (rev_swell(0.5), x - 0.5, 0.8)]
        L += [(braaam(2.5), M["fade"] + 0.4, 0.9)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("C1_film.mp4"), audio)

# =================== C2 RED ONLY / BULLET TIME ===================
def c2():
    """Black and white, only blood stays red. Each hit = bullet-time freeze with a slow dolly-in on the frozen frame."""
    tl = TL(); tl.play(8.6, S[0] - 0.2)
    for i, s in enumerate(S):
        if i: tl.play(s - 0.75, s - 0.2)
        tl.play(s - 0.2, s + 0.06, 0.5); tl.mark(f"fz{i}"); tl.freeze(s + 0.1, 0.7 if i < 2 else 1.1); tl.mark(f"go{i}")
        tl.play(s + 0.1, s + 0.5, 0.35)
    tl.play(BANF - 0.1, BANF + 0.7); tl.mark("end"); tl.freeze(BANF + 0.7, 1.4)
    M = tl.m
    red_txt = E.text3d("ZERO MISSES", 110, (230, 30, 30), depth=6, stroke=4)
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "post": color_pop, "vig": 0.35}
        for i in range(3):
            a, b = M[f"fz{i}"], M[f"go{i}"]
            if a <= t < b:
                p = (t - a) / (b - a); e["zoom"] = 1 + 0.18 * (1 - (1 - p) ** 2); e["rgb"] = 3
            if 0 <= t - a < 0.06: e["flash"] = 0.6
            if b <= t < b + 0.25: e["zoom"] = 1.18 - 0.18 * (t - b) / 0.25
        e["overlays"] = [(red_txt, 540, 1720, E.pop_scale(t - M["end"]))] if t >= M["end"] else []
        return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.85)
        L = []
        for i in range(3):
            a = M[f"fz{i}"]; L += [(sub_drop(1.6), a, 1.0), (rev_swell(0.6), M[f"go{i}"] - 0.6, 0.9), (ring(1.0), a, 0.8)]
            i0, i1 = int(a * SR), int(M[f"go{i}"] * SR); g[i0:i1] = lp(g[i0:i1], 300) * 0.5
        L += [(braaam(2.0), M["end"], 0.8)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("C2_red_only_bullet_time.mp4"), audio)

# =================== C3 HEARTBEAT POV ===================
def c3():
    """You are him: muffled underwater game sound, heartbeat speeding up, breathing, blurred edges and pulsing vignette.
    On each shot the full sound snaps back, ringing ears, 0.35x for a beat. Nothing on screen but the game."""
    tl = TL(); tl.play(8.2, S[0] - 0.15)
    for i, s in enumerate(S):
        if i: tl.play(s - 1.0, s - 0.15)
        tl.mark(f"t{i}"); tl.play(s - 0.15, s, 0.5); tl.mark(f"imp{i}"); tl.play(s, s + 0.4, 0.35); tl.play(s + 0.4, s + 0.6)
        tl.mark(f"end{i}")
    tl.play(BANF - 0.05, BANF + 1.2); tl.mark("end")
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    def bpm(t):
        nxt = min([x for x in imps if x > t] or [99]); return 150 if nxt - t < 1.2 else 105
    beats = []; tt = 0.0
    while tt < 30: beats.append(tt); tt += 60 / bpm(tt)
    def fx(t, st):
        clear = any(0 <= t - x < 0.8 for x in imps) or t >= M["end"] - 1.2
        ph = min([t - b for b in beats if b <= t] or [1]); pulse = math.exp(-ph / 0.12)
        e = {"bg": "black", "frame": FR}
        if not clear:
            e["post"] = lambda m, p=pulse: edge_blur(m, 0.75 + 0.25 * p); e["vig"] = 0.45 + 0.25 * pulse
            e["grade"] = {"sat": 0.7, "bright": 0.9}; e["zoom"] = 1 + 0.015 * pulse
        else:
            e["grade"] = {"sat": 1.15, "contrast": 1.08}
        for x in imps:
            dt = t - x
            if 0 <= dt < 0.08: e["flash"] = 0.55
            if 0 <= dt < 0.5: e["zoom"] = 1 + 0.1 * math.exp(-dt / 0.15); e["shake"] = (10 * math.exp(-dt / 0.1) * math.sin(dt * 90), 8 * math.exp(-dt / 0.1) * math.cos(dt * 70))
        return e
    def audio(game, dur):
        g = gamebuf(game, dur, 1.0); muff = lp(g, 450) * 0.55
        mask = np.ones(len(g), np.float32)
        for x in imps: mask[int(x * SR):int((x + 0.8) * SR)] = 0
        mask[int((M["end"] - 1.2) * SR):] = 0
        mask = np.convolve(mask, np.ones(2400) / 2400, "same")[:, None]
        mix = muff * mask + g * (1 - mask) * 1.1
        L = [(heartbeat(bpm, dur), 0, 1.0)]
        for i, x in enumerate(imps): L += [(breath(0.9), x - 1.0, 1.0), (ring(1.4), x + 0.02, 1.0), (sub_drop(0.9), x, 0.7)]
        return mix + stack(dur, L)
    return E.render(tl.p, fx, out("C3_heartbeat_pov.mp4"), audio)

# =================== C4 TRAILER ===================
def c4():
    """Movie trailer: black title cards between the shots (ONE SCOPE. / ONE BULLET. / NO MISSES.), braaam on every card,
    riser, last shot in slow-mo, title card MRHYPE420."""
    cards = ["ONE SCOPE.", "ONE BULLET.", "NO MISSES."]
    tl = TL()
    for i, s in enumerate(S):
        tl.mark(f"card{i}"); tl.freeze(s - 0.7, 0.85)
        tl.mark(f"sh{i}"); tl.play(s - 0.7 if i else 8.9, s - 0.05); tl.mark(f"imp{i}")
        if i < 2: tl.play(s - 0.05, s + 0.45, 0.6)
        else: tl.play(s - 0.05, s + 0.5, 0.25)
    tl.play(BANF - 0.05, BANF + 0.6); tl.mark("title"); tl.freeze(BANF + 0.6, 2.0)
    M = tl.m
    imgs = [spaced(c, 130, fontp=LORA, track=0.1) for c in cards]
    title = spaced("MRHYPE420", 120, (255, 255, 255), fontp=E.ANTON, track=0.18); sub = spaced("QUICKSCOPE  KINGSLAYER  TRIPLE", 34, (200, 200, 200), track=0.3)
    def fx(t, st):
        e = {"bg": "black", "frame": (1080, 1100), "post": lambda m: grain(teal_orange(m, 0.7), 6, int(t * 24))}
        ov = []
        for i in range(3):
            if M[f"card{i}"] <= t < M[f"sh{i}"]:
                e["black"] = 1.0; ov.append((imgs[i], 540, 960, fade(t, M[f"card{i}"], M[f"sh{i}"], 0.12, 0.12)))
            dt = t - M[f"imp{i}"]
            if 0 <= dt < 0.6: e["zoom"] = 1 + 0.12 * math.exp(-dt / 0.2); e["shake"] = (8 * math.exp(-dt / 0.1) * math.sin(dt * 90), 0)
            if 0 <= dt < 0.05: e["flash"] = 0.4
        if t >= M["title"]:
            e["black"] = 1.0; ov += [(title, 540, 920, fade(t, M["title"], 99, 0.3)), (sub, 540, 1040, fade(t, M["title"] + 0.3, 99, 0.3))]
        e["overlays"] = ov; return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.9)
        for i in range(3): i0, i1 = int(M[f"card{i}"] * SR), int(M[f"sh{i}"] * SR); g[i0:i1] = 0
        g[int(M["title"] * SR):] = 0
        L = [(drone(dur, 41.2), 0, 0.8)]
        for i in range(3): L += [(braaam(1.8, [43.65, 49.0, 36.7][i]), M[f"card{i}"], 1.0), (sub_drop(), M[f"imp{i}"], 0.9)]
        L += [(E.sfx_riser(1.2), M["imp2"] - 1.2, 1.0), (braaam(3.0, 32.7), M["title"], 1.1)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("C4_trailer.mp4"), audio)

# =================== C5 WHIP + ROLL ===================
def c5():
    """Phonk beat. Whip-pan blur carries you from kill to kill, every hit rolls the camera (Dutch tilt) with an
    anamorphic flare and chromatic split, speed ramps 1x -> 0.3x -> 1x. Third kill lands on the drop."""
    tl = TL(); tl.play(8.7, S[0] - 0.1)
    for i, s in enumerate(S):
        if i: tl.mark(f"win{i}"); tl.play(s - 0.55, s - 0.1)
        tl.play(s - 0.1, s, 0.6); tl.mark(f"imp{i}"); tl.play(s, s + 0.25, 0.3); tl.play(s + 0.25, s + 0.5); tl.mark(f"wout{i}")
    tl.play(BANF - 0.05, BANF + 0.9); tl.mark("end")
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "grade": {"contrast": 1.12, "sat": 1.15}}
        wp = 0; rl = 0; fl = 0
        for i in range(3):
            if f"wout{i}" in M and i < 2 and M[f"wout{i}"] - 0.14 <= t < M[f"wout{i}"]: wp = 60 * (t - M[f"wout{i}"] + 0.14) / 0.14; e["shake"] = (wp * 2, 0)
            if f"win{i}" in M and M[f"win{i}"] <= t < M[f"win{i}"] + 0.14: wp = 60 * (1 - (t - M[f"win{i}"]) / 0.14); e["shake"] = (-wp * 2, 0)
            dt = t - imps[i]
            if 0 <= dt < 0.7:
                rl = (7 if i % 2 == 0 else -7) * math.exp(-dt / 0.18) * (1.5 if i == 2 else 1); fl = 0.9 * math.exp(-dt / 0.12)
                e["zoom"] = 1 + 0.15 * math.exp(-dt / 0.15); e["rgb"] = int(10 * math.exp(-dt / 0.1))
            if 0 <= dt < 0.05: e["flash"] = 0.5
        e["post"] = lambda m, w=wp, r=rl, f=fl: flare(roll(whip(m, w), r), f)
        return e
    def audio(game, dur):
        m = E.wav(E.CL + "/music/phonk_1.mp3"); st = 13.77 - imps[2]; mus = np.zeros((int(dur * SR) + 1, 2), np.float32)
        seg = m[int(max(0, st) * SR):]; o = int(max(0, -st) * SR); n = min(len(seg), len(mus) - o); mus[o:o + n] = seg[:n]
        mus *= 0.32
        L = []
        for i, x in enumerate(imps): L += [(E.sfx_bass(0.8), x, 1.0), (E.sfx_chime(), x + 0.05, 0.4)]
        for k in ("wout0", "wout1"): L.append((E.sfx_whoosh(0.3), M[k] - 0.18, 1.2))
        return gamebuf(game, dur, 0.8) + mus + stack(dur, L)
    return E.render(tl.p, fx, out("C5_whip_and_roll.mp4"), audio)

if __name__ == "__main__":
    for v in WANT:
        d = globals()[v](); print(v, round(d, 2), "s")
