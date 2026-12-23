"""Cinematic styles v2 - ONE CONTINUOUS TAKE (Colton Dec 23 2026: "you're skipping darkness into the next clip, which
doesn't allow my brain to know that it's all in the same clip").
Rule: from his first scope-in to the last kill the footage never cuts, never goes to black, never skips time.
Only speed changes (slow-mo ramps, short fast-forward through dead running) and in-place freezes. Black only after the end.
usage: cine2.py RAW.mp4 OUTDIR [k1..k5]"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import cine as C
from cine import E, TL, S, BANF, FR, SR, spaced, fade, grain, teal_orange, color_pop, edge_blur, roll, flare, whip
from cine import drone, braaam, sub_drop, heartbeat, breath, ring, rev_swell, stack, gamebuf, lp, LORA
WANT = sys.argv[3:] or ["k1", "k2", "k3", "k4", "k5"]
START = 8.55          # running in, just before the first scope-in (9.04)
LAST_END = 14.65      # 0.6 s after kill 3
RUN_TO = 17.62        # he runs on until the game's TRIPLE KILL banner (17.74)

def take(tl, tens=0.15, tens_sp=0.5, post=0.4, post_sp=0.3, gap_sp=1.0, freeze=None, run_sp=3.0, ban_hold=0.45):
    """the whole play as one take. marks: t{i} (slow-down start), imp{i} (shot), go{i} (after freeze), ban, banfz, end"""
    t = START
    for i, s in enumerate(S):
        tl.play(t, s - tens, 1.0 if i == 0 else gap_sp); tl.mark(f"t{i}")
        tl.play(s - tens, s, tens_sp); tl.mark(f"imp{i}")
        if freeze: tl.freeze(s + 0.034, freeze[i])
        tl.mark(f"go{i}"); tl.play(s, s + post, post_sp); t = s + post
    tl.play(t, LAST_END, 1.0); tl.mark("run"); tl.play(LAST_END, RUN_TO, run_sp)
    tl.mark("ban"); tl.play(RUN_TO, BANF); tl.mark("banfz"); tl.freeze(BANF, ban_hold); tl.play(BANF, BANF + 0.5); tl.mark("end")

def clock(t, M, tl_pieces=None):
    return None

def out(n): os.makedirs(C.OUT, exist_ok=True); return os.path.join(C.OUT, n)

# real elapsed game time since the first shot, shown small: proves it is one unbroken play
def src_elapsed(st): return max(0.0, st - S[0])

# =================== K1 FILM (one take) ===================
def k1():
    tl = TL(); take(tl, tens=0.35, tens_sp=0.5, post=0.45, post_sp=0.25, gap_sp=1.0)
    tl.mark("fade"); tl.freeze(BANF + 0.5, 2.0)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    line = spaced("3 SHOTS.  3 KILLS.  0 MISSES.", 60, fontp=E.POPP, track=0.15)
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "vig": 0.45}
        for i in range(3):
            if M[f"t{i}"] <= t < imps[i]: e["zoom"] = 1 + 0.12 * (t - M[f"t{i}"]) / (imps[i] - M[f"t{i}"])
            dt = t - imps[i]
            if 0 <= dt < 0.9: e["zoom"] = 1.12 * (1 - min(1, dt / 0.9)) + 1.0 * min(1, dt / 0.9) + 0.05 * math.exp(-dt / 0.15); e["shake"] = (6 * math.exp(-dt / 0.1) * math.sin(dt * 80), 0)
            if 0 <= dt < 0.07: e["flash"] = 0.25
        k = int(t * 24) % 6; e["post"] = lambda m, k=k: grain(teal_orange(m), 9, k)
        ov = []
        if t < M["fade"]:
            el = src_elapsed(st)
            if st >= S[0] - 0.01 and t < M["end"]: ov.append((E.flat(f"{el:0.2f}s", 40, (235, 235, 235), E.POPP), 540, 250, 1.0))
        else:
            e["black"] = min(1, (t - M["fade"]) / 0.6); ov.append((line, 540, 960, fade(t, M["fade"] + 0.5, 99, 0.4)))
        e["overlays"] = ov; return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.9); i0 = int(M["fade"] * SR); g[i0:] *= np.linspace(1, 0, len(g) - i0)[:, None]
        L = [(drone(dur), 0, 1.0)]
        for x in imps: L += [(sub_drop(), x, 1.0), (rev_swell(0.5), x - 0.5, 0.8)]
        L += [(braaam(2.5), M["fade"] + 0.4, 0.9)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("K1_film_one_take.mp4"), audio)

# =================== K2 RED ONLY / BULLET TIME (one take) ===================
def k2():
    tl = TL(); take(tl, tens=0.2, tens_sp=0.5, post=0.4, post_sp=0.35, freeze=[0.7, 0.7, 1.1])
    tl.mark("tail"); tl.freeze(BANF + 0.5, 1.3)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    red_txt = E.text3d("ZERO MISSES", 110, (230, 30, 30), depth=6, stroke=4)
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "post": color_pop, "vig": 0.35}
        for i in range(3):
            a, b = imps[i], M[f"go{i}"]
            if a <= t < b: p = (t - a) / (b - a); e["zoom"] = 1 + 0.18 * (1 - (1 - p) ** 2); e["rgb"] = 3
            if 0 <= t - a < 0.06: e["flash"] = 0.6
            if b <= t < b + 0.25: e["zoom"] = 1.18 - 0.18 * (t - b) / 0.25
        e["overlays"] = [(red_txt, 540, 1720, E.pop_scale(t - M["tail"]))] if t >= M["tail"] else []
        return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.85); L = []
        for i in range(3):
            a, b = imps[i], M[f"go{i}"]; L += [(sub_drop(1.6), a, 1.0), (rev_swell(0.6), b - 0.6, 0.9), (ring(1.0), a, 0.8)]
            g[int(a * SR):int(b * SR)] = lp(g[int(a * SR):int(b * SR)], 300) * 0.5
        L += [(braaam(2.0), M["tail"], 0.8)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("K2_red_only_one_take.mp4"), audio)

# =================== K3 HEARTBEAT POV (one take) ===================
def k3():
    tl = TL(); take(tl, tens=0.15, tens_sp=0.5, post=0.4, post_sp=0.35, run_sp=2.5)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    def bpm(t):
        nxt = min([x for x in imps if x > t] or [99]); return 150 if nxt - t < 1.2 else 110
    beats = []; tt = 0.0
    while tt < 30: beats.append(tt); tt += 60 / bpm(tt)
    def fx(t, st):
        clear = any(0 <= t - x < 0.8 for x in imps) or t >= M["ban"]
        ph = min([t - b for b in beats if b <= t] or [1]); pulse = math.exp(-ph / 0.12)
        e = {"bg": "black", "frame": FR}
        if not clear:
            e["post"] = lambda m, p=pulse: edge_blur(m, 0.75 + 0.25 * p); e["vig"] = 0.45 + 0.25 * pulse
            e["grade"] = {"sat": 0.7, "bright": 0.9}; e["zoom"] = 1 + 0.015 * pulse
        else: e["grade"] = {"sat": 1.15, "contrast": 1.08}
        for x in imps:
            dt = t - x
            if 0 <= dt < 0.08: e["flash"] = 0.55
            if 0 <= dt < 0.5: e["zoom"] = 1 + 0.1 * math.exp(-dt / 0.15); e["shake"] = (10 * math.exp(-dt / 0.1) * math.sin(dt * 90), 8 * math.exp(-dt / 0.1) * math.cos(dt * 70))
        return e
    def audio(game, dur):
        g = gamebuf(game, dur, 1.0); muff = lp(g, 450) * 0.55
        mask = np.ones(len(g), np.float32)
        for x in imps: mask[int(x * SR):int((x + 0.8) * SR)] = 0
        mask[int(M["ban"] * SR):] = 0
        mask = np.convolve(mask, np.ones(2400) / 2400, "same")[:, None]
        L = [(heartbeat(bpm, M["ban"]), 0, 1.0)]
        for x in imps: L += [(breath(0.9), x - 1.0, 1.0), (ring(1.4), x + 0.02, 1.0), (sub_drop(0.9), x, 0.7)]
        return muff * mask + g * (1 - mask) * 1.1 + stack(dur, L)
    return E.render(tl.p, fx, out("K3_heartbeat_one_take.mp4"), audio)

# =================== K4 TRAILER (one take, words in the letterbox) ===================
def k4():
    """the play never stops; the trailer words sit in the black letterbox above it, one per kill, with a horn hit"""
    tl = TL(); take(tl, tens=0.2, tens_sp=0.5, post=0.45, post_sp=0.3)
    tl.mark("title"); tl.freeze(BANF + 0.5, 2.0)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    words = [spaced(c, 120, fontp=LORA, track=0.1) for c in ["ONE SCOPE.", "ONE BULLET.", "NO MISSES."]]
    title = spaced("MRHYPE420", 120, fontp=E.ANTON, track=0.18); sub = spaced("QUICKSCOPE  KINGSLAYER  TRIPLE", 34, (200, 200, 200), track=0.3)
    def fx(t, st):
        e = {"bg": "black", "frame": (1080, 1100), "post": lambda m: grain(teal_orange(m, 0.7), 6, int(t * 24))}
        ov = []
        for i in range(3):
            a = M[f"t{i}"] - 0.5; b = (M[f"t{i+1}"] - 0.5) if i < 2 else M["title"]
            if a <= t < b: ov.append((words[i], 540, 230, fade(t, a, b, 0.15, 0.2)))
            dt = t - imps[i]
            if 0 <= dt < 0.6: e["zoom"] = 1 + 0.12 * math.exp(-dt / 0.2); e["shake"] = (8 * math.exp(-dt / 0.1) * math.sin(dt * 90), 0)
            if 0 <= dt < 0.05: e["flash"] = 0.4
        if t >= M["title"]:
            e["black"] = min(1, (t - M["title"]) / 0.4)
            ov += [(title, 540, 920, fade(t, M["title"] + 0.3, 99, 0.3)), (sub, 540, 1040, fade(t, M["title"] + 0.6, 99, 0.3))]
        e["overlays"] = ov; return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.9); g[int(M["title"] * SR):] *= 0.2
        L = [(drone(dur, 41.2), 0, 0.8)]
        for i in range(3): L += [(braaam(1.6, [43.65, 49.0, 36.7][i]), M[f"t{i}"] - 0.5, 0.8), (sub_drop(), imps[i], 0.9)]
        L += [(braaam(3.0, 32.7), M["title"], 1.1)]
        return g + stack(dur, L)
    return E.render(tl.p, fx, out("K4_trailer_one_take.mp4"), audio)

# =================== K5 ROLL + FLARE (one take) ===================
def k5():
    """phonk; no fake whip cuts. Between kills the play speeds up 1.4x (never cut), every hit rolls the camera with a flare."""
    tl = TL(); take(tl, tens=0.1, tens_sp=0.6, post=0.25, post_sp=0.3, gap_sp=1.4, run_sp=3.0)
    M = tl.m; imps = [M[f"imp{i}"] for i in range(3)]
    def fx(t, st):
        e = {"bg": "black", "frame": FR, "grade": {"contrast": 1.12, "sat": 1.15}}
        rl = 0; fl = 0; wp = 0
        if M["run"] <= t < M["ban"]: wp = 18
        for i in range(3):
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
        L = []
        for x in imps: L += [(E.sfx_bass(0.8), x, 1.0), (E.sfx_chime(), x + 0.05, 0.4)]
        L.append((E.sfx_whoosh(0.4), M["run"], 0.9))
        return gamebuf(game, dur, 0.8) + mus * 0.32 + stack(dur, L)
    return E.render(tl.p, fx, out("K5_roll_flare_one_take.mp4"), audio)

for v in WANT:
    d = globals()[v](); print(v, round(d, 2), "s")
