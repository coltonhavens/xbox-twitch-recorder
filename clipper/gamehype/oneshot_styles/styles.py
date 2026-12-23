"""5 one-shot dopamine styles on the same clip (Shipment quickscope KINGSLAYER triple, VOD 2958328566 ~836-846).
usage: styles.py RAW.mp4 OUTDIR [v1 v2 v3 v4 v5]
Source times are seconds in RAW (fetch window 828-850). Verified by eye Dec 23 2026:
 shots (muzzle flash) 9.176, 12.045, 14.047; ammo 6->5->4->3 (one bullet each, zero misses);
 XP 120 / 245 / 465; shot 3 medals BUZZKILL, REVENGE, QUICK SCOPE, KINGSLAYER; game banner TRIPLE KILL 17.70-18.4."""
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import engine as E
from PIL import Image

RAW, OUT = sys.argv[1], sys.argv[2]; WANT = sys.argv[3:] or ["v1", "v2", "v3", "v4", "v5"]
S = [9.176, 12.045, 14.047]; BAN = 17.62
VO = "/home/claude/work/oneshot_test/vo"; KIT = E.CL + "/kit"
E.load(RAW, 7.5, 19.5)
AMMO = (930, 585, 1120, 655); FEED = (0, 330, 360, 470); BANBOX = (400, 120, 880, 215); MEDBOX = (650, 215, 890, 340)
BEAT140 = 60 / 140

class TL:
    def __init__(s): s.p = []; s.t = 0.0; s.marks = {}
    def play(s, a, b, sp=1.0): s.p.append(("play", a, b, sp)); s.t += round((b - a) / sp * E.FPS) / E.FPS
    def freeze(s, t, d): s.p.append(("freeze", t, d)); s.t += round(d * E.FPS) / E.FPS
    def rev(s, a, b, d): s.p.append(("rev", a, b, d)); s.t += round(d * E.FPS) / E.FPS
    def mark(s, k): s.marks[k] = s.t; return s.t

def banner(tl):
    tl.mark("ban"); tl.play(BAN, 17.74); tl.mark("banfz"); tl.freeze(17.74, 0.45); tl.play(17.74, 18.45)

def shot(tl, i, lead, freeze=0.1, post=0.35, post_sp=0.4, tail=0.15, tens=0.13, tens_sp=0.45):
    s = S[i]
    tl.mark(f"lead{i}"); tl.play(s - lead, s - tens, 1.0)
    tl.mark(f"tens{i}"); tl.play(s - tens, s, tens_sp)
    tl.mark(f"imp{i}"); tl.freeze(s + 0.034, freeze)
    tl.play(s + 0.034, s + 0.034 + post, post_sp)
    if tail > 0: tl.play(s + 0.034 + post, s + 0.034 + post + tail, 1.0)
    tl.mark(f"end{i}")

def impact(dt, big=False):
    """dopamine release params dt seconds after impact"""
    e = {}
    if dt < 0 or dt > 0.6: return e
    fr = int(dt * E.FPS)
    e["flash"] = [0.85, 0.35, 0.1][fr] if fr < 3 else 0
    if big and fr in (4, 5): e["flash"] = 0.5
    e["rgb"] = 12 if fr < 2 else (6 if fr < 4 else 0)
    e["zoom"] = 1 + (0.24 if big else 0.17) * math.exp(-dt / 0.14)
    a = (22 if big else 15) * math.exp(-dt / 0.11)
    e["shake"] = (a * math.sin(dt * 90), a * math.cos(dt * 70))
    return e

def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            if k == "overlays" or k == "mags": out.setdefault(k, []); out[k] += v
            elif k == "zoom": out[k] = out.get(k, 1) * v
            elif k == "shake":
                o = out.get(k, (0, 0)); out[k] = (o[0] + v[0], o[1] + v[1])
            else: out[k] = v
    return out

def n2_at(drop_out, dur, vol=0.28):
    """N2 bed placed so its 13.73 s slam lands at drop_out (output seconds)"""
    m = E.wav(E.CL + "/music/N2_dubstep_140bpm.mp3"); st = 13.73 - drop_out
    buf = np.zeros((int(dur * E.SR) + 1, 2), np.float32)
    if st >= 0: seg = m[int(st * E.SR):int(st * E.SR) + len(buf)]; buf[:len(seg)] = seg
    else: seg = m[:len(buf) - int(-st * E.SR)]; buf[int(-st * E.SR):int(-st * E.SR) + len(seg)] = seg
    return buf * vol

def vo(name, a, b):
    x = E.wav(f"{VO}/{name}.wav"); return x[int(a * E.SR):int(b * E.SR)]
VOA = {"ONE": (0.25, 1.0), "TWO": (1.62, 2.3), "THREE": (2.55, 3.3), "SCOPING": (3.65, 5.15), "SHOT1": (5.82, 6.55), "DOWN1": (6.78, 7.32),
       "SHOT2": (7.56, 8.4), "DOWN2": (8.62, 9.15), "SHOT3": (9.47, 10.3), "KINGSLAYER": (10.55, 11.4), "REPLAY": (11.65, 12.78)}
def A(k): return vo("A", *VOA[k])
def B(k): return vo("B", *{"SCOPE": (0.22, 2.2), "STATS": (3.0, 6.5)}[k])
def kitwav(n): return E.wav(f"{KIT}/announcer/{n}.wav")
def cartoon(n, size=330):
    im = Image.open(f"{KIT}/{n}.png").convert("RGBA"); return im.resize((size, size), Image.LANCZOS)

def stack(game, dur, music, events, game_gain=1.0):
    buf = np.zeros((int(dur * E.SR) + 1, 2), np.float32)
    g = game[:len(buf)]; buf[:len(g)] += g * game_gain
    if music is not None: buf += music[:len(buf)]
    for x, t, gain in events: E.add(buf, x, t, gain)
    return buf

def finish(path):
    os.makedirs(OUT, exist_ok=True); return os.path.join(OUT, path)

# =========================== V1 ONE TAP COUNTER ===========================
def v1():
    tl = TL(); tl.play(8.45, 8.62, 1.0)
    shot(tl, 0, lead=S[0] - 8.62)
    # shot 2 + 3 land exactly 4 beats apart
    for i in (1, 2):
        big = i == 2
        lead_needed = 4 * BEAT140 - (tl.t - tl.marks[f"imp{i-1}"]) - 0.13 / 0.45 + 0.13
        shot(tl, i, lead=max(0.35, lead_needed), freeze=0.2 if big else 0.1, post=0.55 if big else 0.35, post_sp=0.3 if big else 0.4)
    banner(tl); tl.mark("loop"); tl.play(8.45, 8.62, 1.0)
    M = tl.marks; imps = [M["imp0"], M["imp1"], M["imp2"]]
    def fx(t, st):
        e = {}
        cnt = sum(1 for x in imps if t >= x)
        e = merge(e, impact(t - M["banfz"]))
        for i, x in enumerate(imps):
            dt = t - x; e = merge(e, impact(dt, big=(i == 2)))
            if M[f"tens{i}"] <= t < x: e["vig"] = 0.65 * (t - M[f"tens{i}"]) / (x - M[f"tens{i}"] + 1e-6)
        ov = []
        # counter
        last = max([x for x in imps if t >= x], default=None)
        sc = E.pop_scale(t - last) if last is not None else 1
        ov.append((E.flat("ONE SHOTS", 54, E.WHT, E.POPP), 540, 120, 1.0))
        ov.append((E.text3d(str(cnt), 230, E.YEL if cnt < 3 else E.GRN), 540, 290, sc * (1.25 if cnt == 3 and t >= M["ban"] else 1)))
        for i, x in enumerate(imps):
            if x <= t < x + 0.9: ov.append((E.text3d(["ONE TAP", "ONE TAP", "QUICKSCOPE"][i], 150, E.WHT if i < 2 else E.YEL), 540, 1640, E.pop_scale(t - x)))
        if t >= M["ban"] and t < M["loop"]:
            ov.append((E.text3d("TRIPLE KILL", 160, E.GRN), 540, 1640, E.pop_scale(t - M["ban"])))
            ov.append((E.text3d("0 MISSES", 90, E.WHT), 540, 1790, E.pop_scale(t - M["ban"] - 0.25)))
        e["overlays"] = ov
        return e
    def audio(game, dur):
        mus = n2_at(imps[2], dur, 0.30)
        for i, x in enumerate(imps):   # tension: muffle music before each impact
            E.lowpass_window(mus, M[f"tens{i}"] - 0.25, x, 500)
        ev = []
        for i, x in enumerate(imps):
            ev += [(E.sfx_riser(0.5), x - 0.5, 0.8), (E.sfx_bass(), x, 1.0), (E.sfx_chime(), x + 0.06, 0.6), (A(["ONE", "TWO", "THREE"][i]), x + 0.12, 1.3),
                   (E.sfx_whoosh(), M[f"end{i}"] - 0.15, 0.8)]
        ev += [(kitwav("TRIPLE"), M["ban"] + 0.1, 1.2), (E.wav(E.CL + "/music/boom.wav"), imps[2], 0.7)]
        return stack(game, dur, mus, ev, 0.9)
    return E.render(tl.p, fx, finish("V1_one_tap_counter.mp4"), audio)

# =========================== V2 SLOW TRUTH ===========================
def v2():
    tl = TL(); tl.play(8.3, S[0] - 0.13)
    for i, s in enumerate(S):
        if i: tl.play(s - 0.75, s - 0.13)
        tl.mark(f"real{i}"); tl.play(s - 0.13, s + 0.6)
        tl.mark(f"rew{i}"); tl.rev(s - 0.18, s + 0.6, 0.35)
        tl.mark(f"rep{i}"); tl.play(s - 0.18, s, 0.25); tl.mark(f"imp{i}"); tl.freeze(s + 0.034, 0.25); tl.play(s + 0.034, s + 0.3, 0.25)
        if i == 2:
            tl.mark("rep2b"); tl.play(s - 0.2, s, 0.2); tl.mark("imp2b"); tl.freeze(s + 0.034, 0.3); tl.play(s + 0.034, s + 0.35, 0.2)
        tl.mark(f"end{i}")
    banner(tl); tl.mark("stats"); tl.freeze(18.45, 2.0)
    M = tl.marks; dur_total = tl.t
    def fx(t, st):
        e = merge({"grade": {"sat": 0.75, "contrast": 1.12, "bright": 0.92, "gain": (0.95, 1.0, 1.08)}}, impact(t - M["banfz"]))
        ov = []; mags = []
        for i in range(3):
            if M[f"rew{i}"] <= t < M[f"rep{i}"]:
                ov.append((E.flat("REWIND", 64, E.WHT, E.POPP, bg=(200, 30, 30)), 540, 1600, 1.0)); e["rgb"] = 5
            if M[f"rep{i}"] <= t < M[f"end{i}"]:
                ov.append((E.flat(f"SHOT {i+1}  x0.25", 54, E.WHT, E.POPP, bg=(20, 20, 20)), 540, 1560, 1.0))
                ov.append((E.flat("1 BULLET", 64, E.YEL, E.POPP), 540, 1680, 1.0))
                mags.append({"box": AMMO, "dst": (540, 250), "w": 560, "border": (255, 255, 255)})
                ks = [f"imp{i}"] + (["imp2b"] if i == 2 else [])
                for k in ks:
                    dt = t - M[k]; e = merge(e, impact(dt, big=(k == "imp2b")))
                    if -0.08 <= dt < 0.22: e["tracer"] = True
                if i == 2 and t >= M["rep2b"]: e["zoom"] = e.get("zoom", 1) * 1.45
            if M[f"real{i}"] <= t < M[f"rew{i}"]:
                ov.append((E.flat("REAL SPEED", 50, E.WHT, E.POPP, bg=(20, 20, 20)), 540, 1560, 1.0))
        if t >= M["stats"]:
            e["grade"]["bright"] = 0.45
            for j, (a, b) in enumerate([("3", "SHOTS"), ("3", "KILLS"), ("0", "MISSES")]):
                d = t - M["stats"] - j * 0.35
                if d >= 0:
                    ov.append((E.text3d(a, 220, E.GRN if j < 2 else E.YEL), 220 + j * 320, 900, E.pop_scale(d)))
                    ov.append((E.flat(b, 54, E.WHT), 220 + j * 320, 1060, 1.0))
            ov.append((E.flat("AMMO 6 > 3. NO MISSES.", 46, E.WHT), 540, 1250, 1.0))
        e["overlays"] = ov; e["mags"] = mags
        return e
    # tracer drawn as overlay image: muzzle (bottom right of scope) to crosshair centre in canvas coords
    tr = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    from PIL import ImageDraw
    d = ImageDraw.Draw(tr)
    for w, a in [(26, 50), (12, 140), (4, 255)]: d.line([(760, 1080), (540, 540)], fill=(255, 230, 120, a), width=w)
    base_fx = fx
    def fx2(t, st):
        e = base_fx(t, st)
        if e.pop("tracer", False): e["overlays"].insert(0, (tr, 540, 960, 1.0))
        return e
    def audio(game, dur):
        m = E.wav(E.CL + "/music/trap_slow_1.mp3")[int(2.0 * E.SR):]; mus = np.zeros((int(dur * E.SR) + 1, 2), np.float32)
        mus[:min(len(m), len(mus))] = m[:len(mus)] * 0.26
        ev = []
        for i in range(3):
            ev += [(E.sfx_tape(0.4), M[f"rew{i}"], 0.9)]
            for k in [f"imp{i}"] + (["imp2b"] if i == 2 else []):
                ev += [(E.sfx_bass(1.0), M[k], 1.0), (E.sfx_chime(0.7), M[k] + 0.08, 0.5)]
                E.lowpass_window(mus, M[k] - 0.6, M[k], 350)
        ev += [(kitwav("TRIPLE"), M["ban"] + 0.1, 1.1), (B("STATS"), M["stats"] + 0.2, 1.4)]
        return stack(game, dur, mus, ev, 0.9)
    return E.render(tl.p, fx2, finish("V2_slow_truth.mp4"), audio)

# =========================== V3 THE LADDER ===========================
def v3():
    tl = TL(); tl.mark("hook"); tl.freeze(8.62, 0.0); tl.play(8.0, 8.62)
    shot(tl, 0, lead=S[0] - 8.62)
    tl.play(S[0] + 0.55, S[0] + 0.75)
    shot(tl, 1, lead=0.95)
    tl.mark("silence"); tl.freeze(S[2] - 1.0, 0.45)   # dead stop before the top tier
    shot(tl, 2, lead=0.9, freeze=0.25, post=0.6, post_sp=0.3)
    banner(tl)
    M = tl.marks; imps = [M["imp0"], M["imp1"], M["imp2"]]
    tiers = [("TIER 1", "ONE SHOT", (0.8, 0.95, 1.15), 0.6), ("TIER 2", "ONE SHOT AGAIN", (1.0, 1.0, 1.0), 1.0), ("TIER 3", "QUICKSCOPE KINGSLAYER", (1.18, 0.95, 0.75), 1.25)]
    def fx(t, st):
        lvl = 0 if t < M["end0"] else (1 if t < M["silence"] else 2)
        tn, tl_, gain, sat = tiers[lvl]
        e = merge({"grade": {"gain": gain, "sat": sat, "contrast": 1.0 + 0.08 * lvl}}, impact(t - M["banfz"]))
        ov = []
        if t < 0.9: ov.append((E.text3d("IT GETS", 120, E.WHT), 540, 150, E.pop_scale(t))); ov.append((E.text3d("CRAZIER", 150, E.YEL), 540, 300, E.pop_scale(t - 0.15)))
        else:
            ov.append((E.flat(tn, 60, E.WHT, E.POPP, bg=(200, 30, 30) if lvl == 2 else (20, 20, 20)), 540, 140, 1.0))
            ov.append((E.text3d(tl_, 100 if lvl < 2 else 84, [E.WHT, E.YEL, E.GRN][lvl]), 540, 300, E.pop_scale(t - [0.9, M["end0"], M["silence"]][lvl])))
        for i, x in enumerate(imps):
            e = merge(e, impact(t - x, big=(i == 2)))
            if M[f"tens{i}"] <= t < x: e["vig"] = 0.5 + 0.2 * i
        if M["silence"] <= t < M["lead2"]: e["black"] = 0.75
        if imps[2] <= t < M["ban"]: e["mags"] = [{"box": MEDBOX, "dst": (540, 1690), "w": 760}]
        if t >= M["ban"]:
            ov.append((E.text3d("TRIPLE KILL", 160, E.GRN), 540, 1660, E.pop_scale(t - M["ban"])))
        e["overlays"] = ov; return e
    def audio(game, dur):
        mus = n2_at(imps[2], dur, 0.30)
        E.lowpass_window(mus, 0, M["end0"], 350); E.lowpass_window(mus, M["end0"], M["silence"], 1500)
        i0, i1 = int(M["silence"] * E.SR), int(imps[2] * E.SR); mus[i0:i1] *= 0.0
        ev = [(E.sfx_riser(0.9), imps[2] - 0.9, 1.0)]
        for i, x in enumerate(imps):
            ev += [(E.sfx_bass(0.8 + 0.3 * i), x, 0.8 + 0.15 * i), (E.sfx_chime(), x + 0.06, 0.5)]
        ev += [(A("ONE"), imps[0] + 0.12, 1.1), (A("TWO"), imps[1] + 0.12, 1.2), (kitwav("KINGSLAYER"), imps[2] + 0.25, 1.3),
               (E.wav(E.CL + "/music/boom.wav"), imps[2], 0.9), (kitwav("TRIPLE"), M["ban"] + 0.1, 1.3)]
        g = game.copy(); i0, i1 = int(M["silence"] * E.SR), int(M["lead2"] * E.SR); g[i0:i1] *= 0
        return stack(g, dur, mus, ev, 0.9)
    return E.render(tl.p, fx, finish("V3_the_ladder.mp4"), audio)

# =========================== V4 RANK IT ===========================
def v4():
    # A plays, then B, then C, then all three together lined up on the shot
    PH = 500; Y = [290, 800, 1310]
    seq = []  # (t0, t1, which, src_a, speed)
    t = 0.0
    for i in range(3):
        seq.append((t, t + 1.5, i, S[i] - 0.9, 1.0)); t += 1.5
    t_all = t; seq_all_len = 3.2
    dur = t_all + seq_all_len + 1.6
    T = np.arange(int(dur * E.FPS)) / E.FPS
    def panel(fr, st):
        y0 = (720 - 593) // 2; im = cv2.resize(fr[y0:y0 + 593, :], (1080, PH), interpolation=cv2.INTER_CUBIC); return E.sharpen(im, 0.4)
    def src_time(i, t):
        for a, b, w, sa, sp in seq:
            if w == i and a <= t < b: return sa + (t - a) * sp, True
        if t >= t_all:
            d = t - t_all; rt = S[i] - 0.5 + min(d, 0.5) + max(0, min(d - 0.5, 2.0)) * 0.3
            return min(rt, S[i] + 0.9), True
        done = any(w == i and t >= b for a, b, w, _, _ in seq)
        return (S[i] + 0.6 if done else S[i] - 0.9), False
    # timeline for engine: map every frame to a dummy source time; compose draws the 3 panels itself
    tl_src = [8.5] * len(T)
    def compose(fr, st, t):
        c = np.zeros((E.H, E.W, 3), np.uint8); c[:] = (18, 18, 18)
        for i in range(3):
            stt, live = src_time(i, t); im = panel(E.SRC.frame(stt), stt)
            dt = t - (seq[i][0] + 0.9) if t < t_all else t - (t_all + 0.5)
            if live and 0 <= dt < 0.12: im = cv2.addWeighted(im, 0.3, np.full_like(im, 255), 0.7, 0)
            if not live: im = (im * 0.35).astype(np.uint8)
            c[Y[i]:Y[i] + PH] = im
            col = (0, 214, 255) if live else (80, 80, 80)
            cv2.rectangle(c, (0, Y[i]), (E.W - 1, Y[i] + PH - 1), col, 6)
        return c
    def fx(t, st):
        ov = [(E.text3d("RANK THESE", 110, E.WHT), 540, 100, 1.0), (E.flat("3 shots, 3 kills, same life", 44, E.YEL), 540, 225, 1.0)]
        for i, L in enumerate("ABC"):
            live = src_time(i, t)[1]
            ov.append((E.text3d(L, 130, E.YEL if live else E.WHT), 90, Y[i] + 90, E.pop_scale(t - seq[i][0]) if t < t_all else 1.0))
            if i < 2 and seq[i][0] + 0.9 <= t < seq[i][0] + 1.5: ov.append((E.text3d("ONE TAP", 90, E.WHT), 760, Y[i] + PH - 80, E.pop_scale(t - seq[i][0] - 0.9)))
            if i == 2 and seq[2][0] + 0.9 <= t < seq[2][0] + 1.5: ov.append((E.text3d("KINGSLAYER", 80, E.GRN), 760, Y[i] + PH - 80, E.pop_scale(t - seq[2][0] - 0.9)))
        if t_all <= t < t_all + 0.6: ov.append((E.text3d("ALL 3 AT ONCE", 110, E.YEL), 540, 960, E.pop_scale(t - t_all)))
        if t >= t_all + seq_all_len:
            ov.append((E.flat("COMMENT", 70, E.WHT, E.POPP, bg=(200, 30, 30)), 540, 1865, E.pop_scale(t - t_all - seq_all_len)))
            ov.append((E.text3d("A  B  or  C ?", 120, E.YEL), 540, 960, E.pop_scale(t - t_all - seq_all_len - 0.15)))
        return {"overlays": ov, "compose": compose}
    pieces = [("freeze", 8.5, dur)]
    def audio(game, d):
        buf = np.zeros((int(d * E.SR) + 1, 2), np.float32)
        for a, b, w, sa, sp in seq: E.add(buf, E.SRC.aud(sa, sa + (b - a)), a, 0.9)
        for i in range(3): E.add(buf, E.SRC.aud(S[i] - 0.5, S[i] + 0.5), t_all, 0.45)
        mus = n2_at(t_all + 0.5, d, 0.26); E.lowpass_window(mus, 0, t_all, 700)
        ev = [(E.sfx_bass(), seq[i][0] + 0.9, 0.8) for i in range(3)] + [(E.sfx_chime(), seq[i][0] + 0.95, 0.5) for i in range(3)]
        ev += [(A("REPLAY"), t_all - 0.9, 1.0), (E.sfx_bass(1.1), t_all + 0.5, 1.1), (E.wav(E.CL + "/music/boom.wav"), t_all + 0.5, 0.8), (E.sfx_whoosh(), t_all + seq_all_len, 0.8)]
        return stack(np.zeros((1, 2), np.float32), d, mus + buf, ev)
    return E.render(pieces, fx, finish("V4_rank_it.mp4"), audio, layout="compose")

# =========================== V5 HYPE BROADCAST ===========================
def v5():
    tl = TL(); tl.mark("open"); tl.play(7.9, S[0] - 0.13)
    shot(tl, 0, lead=0.13, tail=0.5)
    shot(tl, 1, lead=1.3, tail=0.4)
    shot(tl, 2, lead=1.3, freeze=0.15, tail=0.3)
    tl.mark("replay"); tl.play(S[2] - 0.45, S[2], 0.3); tl.mark("rimp"); tl.freeze(S[2] + 0.034, 0.3); tl.play(S[2] + 0.034, S[2] + 0.6, 0.3)
    banner(tl); tl.mark("stats"); tl.freeze(18.45, 3.6)
    M = tl.marks; imps = [M["imp0"], M["imp1"], M["imp2"]]
    k4, k3 = cartoon("k4"), cartoon("k3")
    def fx(t, st):
        e = merge({"grade": {"contrast": 1.06, "sat": 1.1}}, impact(t - M["banfz"]))
        ov = [(E.flat("  LIVE  ", 40, E.WHT, E.POPP, bg=(210, 30, 30)), 110, 330, 1.0),
              (E.flat("MRHYPE420  |  SHIPMENT  |  DOMINATION", 38, E.WHT, E.POPP, bg=(15, 15, 25)), 600, 330, 1.0),
              (E.text3d("QUICKSCOPE WATCH", 96, E.YEL), 540, 170, 1.0)]
        for i, x in enumerate(imps):
            e = merge(e, impact(t - x, big=(i == 2)))
            if M[f"tens{i}"] <= t < x: e["vig"] = 0.55
            if x <= t < M[f"end{i}"] + 0.2:
                lab = ["SHOT 1  |  KILL", "SHOT 2  |  KILL", "SHOT 3  |  KINGSLAYER"][i]
                ov.append((E.flat(lab, 56, E.WHT, E.POPP, bg=(200, 30, 30) if i == 2 else (15, 15, 25)), 540, 1560, E.pop_scale(t - x)))
        cnt = sum(1 for x in imps if t >= x)
        ov.append((E.flat(f"KILLS {cnt}   MISSES 0", 44, E.GRN, E.POPP, bg=(15, 15, 25)), 540, 1660, 1.0))
        if M["replay"] <= t < M["ban"]:
            e["zoom"] = e.get("zoom", 1) * 1.5; e["grade"]["sat"] = 0.6
            ov.append((E.flat("INSTANT REPLAY", 64, E.WHT, E.POPP, bg=(200, 30, 30)), 540, 480, 1.0))
            e = merge(e, impact(t - M["rimp"], True))
        if imps[1] <= t < imps[1] + 1.6: ov.append((k3, 900, 1380, E.pop_scale(t - imps[1])))
        if t >= M["ban"]:
            ov.append((k4, 900, 1380, E.pop_scale(t - M["ban"])))
        if t >= M["stats"]:
            e["grade"]["bright"] = 0.4
            ov.append((E.flat("FINAL STATS", 70, E.WHT, E.POPP, bg=(200, 30, 30)), 540, 760, 1.0))
            for j, (a, b) in enumerate([("3", "SHOTS"), ("3", "KILLS"), ("0", "MISSES")]):
                d = t - M["stats"] - j * 0.3
                if d >= 0: ov.append((E.text3d(a, 220, E.GRN if j < 2 else E.YEL), 220 + j * 320, 980, E.pop_scale(d))); ov.append((E.flat(b, 54, E.WHT), 220 + j * 320, 1140, 1.0))
        e["overlays"] = ov; return e
    def audio(game, dur):
        mus = n2_at(imps[2], dur, 0.18)
        ev = [(A("SCOPING"), M["open"] + 0.15, 1.2)]
        for i, x in enumerate(imps):
            ev += [(E.sfx_bass(), x, 0.9), (E.sfx_chime(), x + 0.06, 0.5), (A(["DOWN1", "DOWN2", "KINGSLAYER"][i]), x + 0.15, 1.3)]
        ev += [(B("SCOPE"), M["end1"] - 0.1, 1.3), (A("REPLAY"), M["replay"] - 0.2, 1.2), (E.sfx_bass(1.0), M["rimp"], 1.0),
               (kitwav("TRIPLE"), M["ban"] + 0.1, 1.1), (B("STATS"), M["stats"] + 0.2, 1.4)]
        g = game.copy()
        return stack(g, dur, mus, ev, 0.75)
    return E.render(tl.p, fx, finish("V5_hype_broadcast.mp4"), audio)

for v in WANT:
    d = globals()[v](); print(v, round(d, 2), "s")
