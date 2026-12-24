"""RANK IT (Colton approved Dec 23 2026: "v4 is super fun like that... do videos like that with full clips").
3 full plays stacked A/B/C (vertical 1080x1920). Each plays in turn (others dimmed), then ALL 3 AT ONCE lined up
on each play's final kill, then "COMMENT A, B or C?" and the mrhype420.com end card (cta.py).
usage: rankit.py config.json OUT.mp4
config: {"title": "RANK THESE", "sub": "3 snipes, 3 plays, same game",
         "panels": [{"src": raw.mp4, "a": 10.2, "b": 14.0, "keys": [11.28, 12.18, 13.2], "label": "3 SNIPES IN 2 SECONDS"}, x3]}
keys = shot/kill times (source seconds) checked by eye: each gets a panel flash + bass + chime. Labels: only what the game shows."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import engine as E

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
P = cfg["panels"]; assert len(P) == 3
SRCS = [E.Source(p["src"], p["a"] - 3.0, p["b"] + 1.5) for p in P]
PH = 500; Y = [290, 800, 1310]
# ---- timeline ----
seq = []; t = 0.0
for i, p in enumerate(P):
    d = p["b"] - p["a"]; seq.append((t, t + d, i)); t += d
T_ALL = t
PRE, POST, SLOW = 2.4, 0.9, 0.4           # all-at-once: 2.4 s before each final kill, slow-mo 0.3 s either side
def all_src(i, d):                          # d = seconds since T_ALL -> source time in panel i
    k = P[i]["keys"][-1]; s0 = k - PRE
    real1 = PRE - 0.3                       # 1x until 0.3 s before the kill
    if d < real1: return s0 + d
    d2 = d - real1
    if d2 < 0.6 / SLOW: return k - 0.3 + d2 * SLOW
    return k + 0.3 + (d2 - 0.6 / SLOW)
ALL_LEN = (PRE - 0.3) + 0.6 / SLOW + (POST - 0.3)
ALL_KILL = T_ALL + (PRE - 0.3) + 0.3 / SLOW   # output time of the lined-up kills
END = 2.0; DUR = T_ALL + ALL_LEN + END

def state(i, t):
    """(src_time, live, out_time_of_each_key)"""
    a, b, _ = seq[i]
    if a <= t < b: return P[i]["a"] + (t - a), True
    if T_ALL <= t < T_ALL + ALL_LEN: return all_src(i, t - T_ALL), True
    if t >= T_ALL + ALL_LEN: return all_src(i, ALL_LEN - 0.04), False
    return (P[i]["b"] - 0.04 if t >= b else P[i]["a"]), False
KEY_OUT = [[seq[i][0] + (k - P[i]["a"]) for k in P[i]["keys"]] for i in range(3)]

# K5 DOPAMINE HIT STACK (Colton Dec 24 2026: "I want all my edits to have the dopamine added on it... I like it the best"):
# same look as the Sniper Montage (ytlong.py K5): white flash, camera roll, anamorphic flare, punch zoom, colour split on every kill.
def _roll(img, deg):
    if abs(deg) < 0.05: return img
    h, w = img.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1 + abs(deg) * 0.02)
    return cv2.warpAffine(img, M, (w, h), borderMode=cv2.BORDER_REFLECT)
def _flare(img, a):
    if a <= 0.01: return img
    h, w = img.shape[:2]; f = img.astype(np.float32); y = np.arange(h)[:, None]; cy = h * 0.5
    streak = np.exp(-((y - cy) / 5) ** 2) * a; glow = np.exp(-((y - cy) / 45) ** 2) * a * 0.25
    f += (streak + glow)[..., None] * np.array([255, 190, 90], np.float32); return np.clip(f, 0, 255).astype(np.uint8)
def _zoom(img, z):
    if z <= 1.002: return img
    h, w = img.shape[:2]; ch, cw = int(h / z), int(w / z); y0, x0 = (h - ch) // 2, (w - cw) // 2
    return cv2.resize(img[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
def _rgb(img, px):
    if px < 1: return img
    o = img.copy(); o[:, px:, 2] = img[:, :-px, 2]; o[:, :-px, 0] = img[:, px:, 0]; return o
def k5_hit(im, dts):
    live = [(i, d) for i, d in enumerate(dts) if 0 <= d < 0.7]
    if not live: return im
    i, dt = min(live, key=lambda x: x[1])
    im = _zoom(im, 1 + 0.15 * np.exp(-dt / 0.15))
    im = _flare(_roll(im, (6 if i % 2 == 0 else -6) * np.exp(-dt / 0.18)), 0.9 * np.exp(-dt / 0.12))
    im = _rgb(im, int(12 * np.exp(-dt / 0.1)))
    if dt < 0.05: im = cv2.addWeighted(im, 0.5, np.full_like(im, 255), 0.5, 0)
    return im

def panel(fr):
    y0 = (720 - 593) // 2; return E.sharpen(cv2.resize(fr[y0:y0 + 593, :], (1080, PH), interpolation=cv2.INTER_CUBIC), 0.4)

def compose(_fr, _st, t):
    c = np.zeros((E.H, E.W, 3), np.uint8); c[:] = (18, 18, 18)
    for i in range(3):
        st, live = state(i, t); im = panel(SRCS[i].frame(st))
        hits = KEY_OUT[i] + ([ALL_KILL] if t >= T_ALL else [])
        im = k5_hit(im, [t - h for h in hits])
        if not live: im = (im * 0.35).astype(np.uint8)
        c[Y[i]:Y[i] + PH] = im
        # KILL FEED MAGNIFIER (Colton Dec 24 2026): multi-kill / collateral panels show the game's kill feed enlarged while live
        ks = P[i]["keys"]
        if live and (len(ks) >= 2 or P[i].get("collateral")) and st >= ks[0] + 0.12 and t < T_ALL + ALL_LEN:
            E.magnifier(c, SRCS[i].frame(st), P[i].get("feed", [0, 360, 360, 480]), (884, Y[i] + 78), 360, (216, 182, 41))   # small on Rank It (Colton Dec 24: "a little smaller")
        cv2.rectangle(c, (0, Y[i]), (E.W - 1, Y[i] + PH - 1), (0, 214, 255) if live else (70, 70, 70), 6)
    if t >= T_ALL + ALL_LEN: c = (c * 0.45).astype(np.uint8)
    return c

def fx(t, st):
    ov = [(E.text3d(cfg.get("title", "RANK THESE"), 110, E.WHT), 540, 100, 1.0), (E.flat(cfg.get("sub", ""), 44, E.YEL), 540, 225, 1.0),
          (E.flat("PLAY WITH ME: MRHYPE420.COM", 40, E.WHT), 540, 1862, 1.0)]
    for i, L in enumerate("ABC"):
        live = state(i, t)[1]; a, b, _ = seq[i]
        ov.append((E.text3d(L, 130, E.YEL if live else E.WHT), 90, Y[i] + 90, E.pop_scale(t - a) if a <= t < b else 1.0))
        if a <= t < b or t >= T_ALL + ALL_LEN:
            ov.append((E.flat(P[i]["label"], 46, E.WHT, E.POPP, bg=(20, 20, 20)), 600, Y[i] + PH - 50, 1.0))
    if T_ALL <= t < T_ALL + 0.8: ov.append((E.text3d("ALL 3 AT ONCE", 110, E.YEL), 540, 1060, E.pop_scale(t - T_ALL)))
    if t >= T_ALL + ALL_LEN:
        d = t - T_ALL - ALL_LEN
        ov.append((E.flat("COMMENT", 80, E.WHT, E.POPP, bg=(200, 30, 30)), 540, 880, E.pop_scale(d)))
        ov.append((E.text3d("A,  B  or  C ?", 150, E.YEL), 540, 1060, E.pop_scale(d - 0.15)))
    return {"overlays": ov, "compose": compose}

def audio(_g, d):
    buf = np.zeros((int(d * E.SR) + 1, 2), np.float32)
    for (a, b, i) in seq: E.add(buf, SRCS[i].aud(P[i]["a"], P[i]["b"]), a, 0.9)
    for i in range(3):   # all-at-once game audio, slowed through the kill like the picture
        k = P[i]["keys"][-1]; x = SRCS[i].aud(k - PRE, k - 0.3); E.add(buf, x, T_ALL, 0.4)
        s = SRCS[i].aud(k - 0.3, k + 0.3); n = int(len(s) / SLOW); xs = np.linspace(0, len(s) - 1, n)
        s = np.stack([np.interp(xs, np.arange(len(s)), s[:, c]) for c in (0, 1)], 1); E.add(buf, s, T_ALL + PRE - 0.3, 0.45)
    m = E.wav(E.CL + "/music/N2_dubstep_140bpm.mp3"); st = 13.73 - ALL_KILL; mus = np.zeros_like(buf)
    if st >= 0: seg = m[int(st * E.SR):int(st * E.SR) + len(mus)]; mus[:len(seg)] = seg
    else: o = int(-st * E.SR); seg = m[:len(mus) - o]; mus[o:o + len(seg)] = seg
    mus *= 0.24; E.lowpass_window(mus, 0, T_ALL, 700)
    ev = []
    for i in range(3):
        for h in KEY_OUT[i]: ev += [(E.sfx_bass(0.6), h, 0.7), (E.sfx_chime(0.4), h + 0.05, 0.4)]
        ev.append((E.sfx_whoosh(), seq[i][0] - 0.1 if i else 0, 0.6))
    ev += [(E.sfx_riser(0.9), ALL_KILL - 0.9, 0.9), (E.sfx_bass(1.1), ALL_KILL, 1.1), (E.wav(E.CL + "/music/boom.wav"), ALL_KILL, 0.8),
           (E.sfx_whoosh(), T_ALL + ALL_LEN, 0.8)]
    for x, tt, g in ev: E.add(buf, x, tt, g)
    return buf + mus

E.SRC = SRCS[0]
raw = OUT.replace(".mp4", "_nocta.mp4")
E.render([("freeze", P[0]["a"], DUR)], fx, raw, audio, layout="compose")
sys.path.insert(0, E.CL + "/gamehype"); import cta
cta.do(raw, True, add_tag=False)
os.replace(raw.replace(".mp4", "_cta.mp4"), OUT); os.remove(raw)
print(OUT, round(DUR + cta.CARD, 2), "s")
