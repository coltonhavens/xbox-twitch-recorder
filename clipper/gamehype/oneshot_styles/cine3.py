"""K5 (roll + flare) and K3 (heartbeat, color comes back on the shot) as a 3-play montage (Colton Dec 23 2026:
"5k is my favorite... I also like k3 the heartbeat color change, it makes it easier to see what is happening.
Let's try these in a clip that has 3 different clips... find the next two from other maps").
Each play is ONE TAKE (no black, no skipped time inside a play); plays join with a whip (K5) or a hard cut (K3).
No "no misses" text: the picture shows it.
usage: cine3.py COMBINED.mp4 PLAYS.json OUTDIR [m5 m3]
PLAYS.json: [{"name", "a", "shots": [...], "ban": t_banner_big}, ...]  (times in COMBINED.mp4)"""
import sys, os, math, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
COMB, PJ, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]; WANT = sys.argv[4:] or ["m5", "m3"]
sys.argv = [sys.argv[0], COMB, OUTD]          # cine.py reads argv at import
import cine as C
from cine import E, TL, FR, SR, roll, flare, whip, edge_blur, heartbeat, breath, ring, sub_drop, stack, gamebuf, lp
PLAYS = json.load(open(PJ))
HEAD = os.environ.get("HEADLINE", "")
from PIL import Image, ImageDraw
def headline_box(txt):
    f = E.font(E.POPP, 64); lines = txt.split("|"); ws = [f.getlength(l) for l in lines]
    w = int(max(ws) + 80); h = 40 + 80 * len(lines)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 28, fill=(255, 255, 255, 245))
    for i, l in enumerate(lines): d.text(((w - ws[i]) / 2, 22 + 80 * i), l, font=f, fill=(0, 0, 0, 255))
    return im
BRAND = []
if HEAD: BRAND.append((headline_box(HEAD), 540, 150, 1.0))
BRAND += [(E.text3d("MrHype420", 86, (40, 220, 90), depth=6, stroke=5), 540, 1715, 1.0),
          (E.flat("PLAY WITH ME: MRHYPE420.COM", 42, E.WHT), 540, 1830, 1.0)]
def brand(e):
    e["overlays"] = e.get("overlays", []) + BRAND; return e
# KILL FEED MAGNIFIER (Colton Dec 24 2026: "let's do it to all videos"): the game's kill feed enlarged on every multi-kill play,
# from its first hit to the end of the play. PLAYS.json may set "feed": [x0,y0,x1,y1] (1280x720) for other HUDs, "collateral": true for 1-shot doubles.
FEED_MP = [0, 360, 360, 480]
def feed_mag(e, t, st, M):
    for k, p in enumerate(PLAYS):
        if (len(p["shots"]) >= 2 or p.get("collateral")) and M[f"imp{k}_0"] + 0.12 <= t < M[f"end{k}"]:
            e["mags"] = [{"box": p.get("feed", FEED_MP), "dst": (540, 540), "w": 760, "src_t": st, "border": (216, 182, 41)}]
    return e
E.load(COMB, 0, float(os.environ.get("COMB_LEN", "28")) + 0.5)
TAG = os.environ.get("TAG", "")

def plays_tl(tl, tens, tens_sp, post, post_sp, gap_sp, run_sp, hold=0.35):
    for k, p in enumerate(PLAYS):
        S = p["shots"]; tl.mark(f"p{k}"); t = p["a"]
        for i, s in enumerate(S):
            tl.play(t, s - tens, 1.0 if i == 0 else gap_sp); tl.mark(f"t{k}_{i}")
            tl.play(s - tens, s, tens_sp); tl.mark(f"imp{k}_{i}")
            tl.play(s, s + post, post_sp); t = s + post
        tl.play(t, S[-1] + 0.6); tl.mark(f"run{k}")
        if p.get("ban"):
            tl.play(S[-1] + 0.6, p["ban"] - 0.12, run_sp); tl.play(p["ban"] - 0.12, p["ban"])
            tl.mark(f"ban{k}"); tl.freeze(p["ban"], hold); tl.play(p["ban"], p["ban"] + 0.4)
        else: tl.play(S[-1] + 0.6, S[-1] + 0.9); tl.mark(f"ban{k}")
        tl.mark(f"end{k}")
    return [tl.m[f"imp{k}_{i}"] for k, p in enumerate(PLAYS) for i in range(len(p["shots"]))]

def out(n): os.makedirs(OUTD, exist_ok=True); return os.path.join(OUTD, n)

def m5():
    tl = TL(); imps = plays_tl(tl, 0.1, 0.6, 0.25, 0.3, 1.4, 3.0); M = tl.m; n = len(PLAYS)
    joins = [M[f"end{k}"] for k in range(n - 1)]     # whip from play k into play k+1
    last = imps[-1]
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "grade": {"contrast": 1.12, "sat": 1.15}}
        rl = fl = wp = 0
        for k in range(n):
            if M[f"run{k}"] <= t < M[f"ban{k}"]: wp = max(wp, 16)
            if M[f"ban{k}"] <= t < M[f"ban{k}"] + 0.08: e["flash"] = 0.35
        for j in joins:
            d = t - j
            if -0.14 <= d < 0: wp = 70 * (d + 0.14) / 0.14; e["shake"] = (wp * 2.2, 0)
            if 0 <= d < 0.14: wp = 70 * (1 - d / 0.14); e["shake"] = (-wp * 2.2, 0)
        for i, x in enumerate(imps):
            dt = t - x; big = x == last
            if 0 <= dt < 0.7:
                rl = (7 if i % 2 == 0 else -7) * math.exp(-dt / 0.18) * (1.5 if big else 1); fl = 0.9 * math.exp(-dt / 0.12)
                e["zoom"] = 1 + 0.15 * math.exp(-dt / 0.15); e["rgb"] = int(10 * math.exp(-dt / 0.1))
            if 0 <= dt < 0.05: e["flash"] = 0.5
        e["post"] = lambda m, w=wp, r=rl, f=fl: flare(roll(whip(m, w), r), f)
        return brand(feed_mag(e, t, st, M))
    def audio(game, dur):
        m = E.wav(E.CL + "/music/phonk_1.mp3"); st = 13.77 - last; mus = np.zeros((int(dur * SR) + 1, 2), np.float32)
        seg = m[int(max(0, st) * SR):]; o = int(max(0, -st) * SR); nn = min(len(seg), len(mus) - o); mus[o:o + nn] = seg[:nn]
        if st < 0:   # track too short before its drop: loop the intro section underneath
            pre = m[int(1.0 * SR):int(13.77 * SR)]; k = 0
            while o > 0: L = min(o, len(pre)); mus[o - L:o] = pre[-L:]; o -= L
        L = []
        for x in imps: L += [(E.sfx_bass(0.8), x, 1.0), (E.sfx_chime(), x + 0.05, 0.4)]
        for j in joins: L.append((E.sfx_whoosh(0.35), j - 0.18, 1.2))
        for k in range(n): L.append((E.sfx_whoosh(0.4), M[f"run{k}"], 0.6))
        return gamebuf(game, dur, 0.8) + mus * 0.32 + stack(dur, L)
    return E.render(tl.p, fx, out(f"M5_roll_flare{TAG}.mp4"), audio)

def m3():
    tl = TL(); imps = plays_tl(tl, 0.15, 0.5, 0.4, 0.35, 1.0, 2.5); M = tl.m; n = len(PLAYS)
    def bpm(t):
        nxt = min([x for x in imps if x > t] or [99]); return 150 if nxt - t < 1.2 else 110
    beats = []; tt = 0.0
    while tt < 60: beats.append(tt); tt += 60 / bpm(tt)
    def clear_at(t): return any(0 <= t - x < 0.8 for x in imps) or any(M[f"ban{k}"] - 0.15 <= t < M[f"end{k}"] for k in range(n))
    def fx(t, st):
        ph = min([t - b for b in beats if b <= t] or [1]); pulse = math.exp(-ph / 0.12)
        e = {"bg": "black", "frame": FR}
        if not clear_at(t):
            e["post"] = lambda m, p=pulse: edge_blur(m, 0.75 + 0.25 * p); e["vig"] = 0.45 + 0.25 * pulse
            e["grade"] = {"sat": 0.7, "bright": 0.9}; e["zoom"] = 1 + 0.015 * pulse
        else: e["grade"] = {"sat": 1.15, "contrast": 1.08}
        for x in imps:
            dt = t - x
            if 0 <= dt < 0.08: e["flash"] = 0.55
            if 0 <= dt < 0.5: e["zoom"] = 1 + 0.1 * math.exp(-dt / 0.15); e["shake"] = (10 * math.exp(-dt / 0.1) * math.sin(dt * 90), 8 * math.exp(-dt / 0.1) * math.cos(dt * 70))
        return brand(feed_mag(e, t, st, M))
    def audio(game, dur):
        g = gamebuf(game, dur, 1.0); muff = lp(g, 450) * 0.55
        mask = np.ones(len(g), np.float32)
        for x in imps: mask[int(x * SR):int((x + 0.8) * SR)] = 0
        for k in range(n): mask[int((M[f"ban{k}"] - 0.15) * SR):int(M[f"end{k}"] * SR)] = 0
        mask = np.convolve(mask, np.ones(2400) / 2400, "same")[:, None]
        L = [(heartbeat(bpm, dur - 0.5), 0, 1.0)]
        for x in imps: L += [(breath(0.9), x - 1.0, 0.8), (ring(1.4), x + 0.02, 1.0), (sub_drop(0.9), x, 0.7)]
        return muff * mask + g * (1 - mask) * 1.1 + stack(dur, L)
    return E.render(tl.p, fx, out(f"M3_heartbeat{TAG}.mp4"), audio)

sys.path.insert(0, E.CL + "/gamehype"); import cta
for v in WANT:
    d = globals()[v](); print(v, round(d, 2), "s")
    if os.environ.get("CTA"):
        f = out(f"{'M5_roll_flare' if v == 'm5' else 'M3_heartbeat'}{TAG}.mp4"); cta.do(f, True, add_tag=False)
        os.replace(f.replace(".mp4", "_cta.mp4"), f.replace(".mp4", "_final.mp4"))
