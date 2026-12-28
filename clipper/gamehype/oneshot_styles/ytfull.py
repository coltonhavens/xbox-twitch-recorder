"""Long-form YouTube sniper montage (16:9, 2-5 min) in Colton's approved K5 (roll + flare) style, K3 heartbeat for the finale.
Colton Dec 23 2026: "do this but for a full youtube video not just a short... 2 to 5 min... keyword driven (SEO and AEO)... 1 a day".
Each play renders on its own (memory), then everything is joined, the music bed is laid under it and cta.py adds the end card.
usage: ytlong.py plan.json OUTDIR
plan.json: {"title_card": "...", "plays": [{"src","a","b","shots":[..],"ban":t|null,"chapter":"..."|null,"style":"k5"|"k3","hook":bool}]}
All times are seconds in each src file, shots checked by eye (muzzle flash + ammo count)."""
import sys, os, json, math, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
PLAN, OUTD = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], json.load(open(PLAN))["plays"][0]["src"], OUTD]
import cine as C
from cine import E, TL, SR, roll, flare, whip, edge_blur, heartbeat, breath, ring, sub_drop, stack, gamebuf, lp, spaced, fade
plan = json.load(open(PLAN)); os.makedirs(OUTD, exist_ok=True)
VERT = bool(plan.get("vertical"))          # vertical Short version: 1080x1920, 4:5 game frame, text in the top/bottom bars
if VERT:
    E.W, E.H = 1080, 1920; FR = (1080, 1350)
    POS = dict(tag=(540, 1715), tag2=(540, 1830), hook=(540, 150), title=(540, 150), lt=(540, 1480), lt2=(540, 1560), rep=(540, 330), hook_sz=78, title_sz=64)
    TAG = E.text3d("MrHype420", 86, (40, 220, 90), depth=6, stroke=5); TAG2 = E.flat("PLAY WITH ME: MRHYPE420.COM", 42, E.WHT)
else:
    E.W, E.H = 1920, 1080; FR = (1920, 1080)
    POS = dict(tag=(140, 1030), tag2=(1700, 1040), hook=(960, 160), title=(960, 150), lt=(960, 900), lt2=(960, 985), rep=(110, 60), hook_sz=110, title_sz=84)
    TAG = E.text3d("MrHype420", 54, (40, 220, 90), depth=4, stroke=4); TAG2 = E.flat("PLAY WITH ME: MRHYPE420.COM", 28, E.WHT)

from PIL import Image as _I, ImageDraw as _D
def _headbox(txt):
    f = E.font(E.POPP, 58); w = int(f.getlength(txt) + 70); im = _I.new("RGBA", (w, 110), (0, 0, 0, 0)); d = _D.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 109], 26, fill=(255, 255, 255, 245)); d.text((35, 18), txt, font=f, fill=(0, 0, 0, 255)); return im
HEADBOX = _headbox(plan["headline"]) if plan.get("headline") else None
def lower_third(txt, sub=None):
    return [(E.flat(txt, 54, E.WHT, E.POPP, bg=(200, 30, 30)), *POS["lt"], 1.0)] + ([(E.flat(sub, 34, E.WHT, E.POPP, bg=(15, 15, 25)), *POS["lt2"], 1.0)] if sub else [])

FEED_MP = [0, 360, 360, 480]      # MW4 multiplayer kill feed in a 1280x720 frame (left, above the minimap stack); set "feed" per play for other HUDs
MAG = plan.get("feed_mag", True)
MAG_DST, MAG_W = ((540, 540), 760) if VERT else ((330, 640), 600)
def render_play(k, p):
    E.load(p["src"], max(0, p["a"] - 1.0), max(p["b"], (p.get("ban") or 0) + 0.5) + 1.6)
    S = p["shots"]; k3 = p.get("style") == "k3"
    tens, tens_sp, post, post_sp, gap_sp = (0.15, 0.5, 0.4, 0.35, 1.0) if k3 else (0.1, 0.6, 0.25, 0.3, 1.25)
    slow = bool(p.get("hook") or p.get("slowmo") or (p.get("replay") and not p.get("replay_after")))   # Colton Dec 24: slow-mo ONLY on collaterals; everything else real speed
    # "replay_after": true = play at real speed, then the slow-mo replay (Colton Dec 24: long-shot throwing knives "slow motion after the fact")
    if not slow: tens_sp = post_sp = gap_sp = 1.0
    tl = TL(); t = p["a"]
    if p.get("hook"):            # cold open: the shot itself in slow motion, then the play from the top
        s = S[0]; tl.play(s - 0.5, s, 0.5); tl.mark("hookimp"); tl.freeze(s + 0.034, 0.5); tl.play(s, s + 0.6, 0.3); tl.mark("hookend")
    for i, s in enumerate(S):
        tl.play(t, s - tens, 1.0 if i == 0 else gap_sp); tl.mark(f"t{i}")
        tl.play(s - tens, s, tens_sp); tl.mark(f"imp{i}")
        tl.play(s, s + post, post_sp); t = s + post
    if p.get("ban") and slow:
        tl.play(t, S[-1] + 0.6); tl.mark("run"); tl.play(S[-1] + 0.6, p["ban"] - 0.12, 3.0); tl.play(p["ban"] - 0.12, p["ban"])
        tl.mark("ban"); tl.freeze(p["ban"], 0.35); tl.play(p["ban"], p["ban"] + 0.4)
    else:
        tl.play(t, p["b"] if slow or not p.get("ban") else min(p["b"], S[-1] + 0.9)); tl.mark("run"); tl.mark("ban")
    tl.mark("rep")
    if p.get("replay", False):    # instant replay only for one-bullet multi-kills (collaterals), Colton Dec 24
        for i, s in enumerate(S):
            tl.play(s - 0.35, s, 0.3); tl.mark(f"rimp{i}"); tl.freeze(s + 0.034, 0.15); tl.play(s, s + 0.35, 0.3)
    tl.mark("end"); M = tl.m
    imps = [M[f"imp{i}"] for i in range(len(S))] + ([M["hookimp"]] if "hookimp" in M else []) + [M[f"rimp{i}"] for i in range(len(S)) if f"rimp{i}" in M]
    beats = []; tt = 0.0
    def bpm(x):
        nxt = min([y for y in imps if y > x] or [99]); return 150 if nxt - x < 1.2 else 110
    while tt < 60: beats.append(tt); tt += 60 / bpm(tt)
    def fx(t, st):
        e = {"bg": "black", "frame": FR}
        if k3:
            clear = any(0 <= t - x < 0.8 for x in imps) or t >= M["ban"] - 0.15
            ph = min([t - b for b in beats if b <= t] or [1]); pulse = math.exp(-ph / 0.12)
            if not clear:
                e["post"] = lambda m, q=pulse: edge_blur(m, 0.75 + 0.25 * q); e["vig"] = 0.45 + 0.25 * pulse; e["grade"] = {"sat": 0.7, "bright": 0.9}
            else: e["grade"] = {"sat": 1.15, "contrast": 1.08}
            for x in imps:
                dt = t - x
                if 0 <= dt < 0.08: e["flash"] = 0.55
                if 0 <= dt < 0.5: e["zoom"] = 1 + 0.1 * math.exp(-dt / 0.15); e["shake"] = (12 * math.exp(-dt / 0.1) * math.sin(dt * 90), 9 * math.exp(-dt / 0.1) * math.cos(dt * 70))
        else:
            e["grade"] = {"contrast": 1.12, "sat": 1.15}; rl = fl = 0
            wp = 16 if M["run"] <= t < M["ban"] else 0
            if t < 0.12: wp = 60 * (1 - t / 0.12); e["shake"] = (-wp * 2, 0)
            if M["end"] - 0.12 <= t: wp = 60 * (t - M["end"] + 0.12) / 0.12; e["shake"] = (wp * 2, 0)
            for i, x in enumerate(imps):
                dt = t - x
                if 0 <= dt < 0.7:
                    rl = (6 if i % 2 == 0 else -6) * math.exp(-dt / 0.18); fl = 0.9 * math.exp(-dt / 0.12)
                    e["zoom"] = 1 + 0.15 * math.exp(-dt / 0.15); e["rgb"] = int(12 * math.exp(-dt / 0.1))
                if 0 <= dt < 0.05: e["flash"] = 0.5
            if "ban" in M and M["ban"] <= t < M["ban"] + 0.08: e["flash"] = 0.35
            e["post"] = lambda m, w=wp, r=rl, f=fl: flare(roll(whip(m, w), r), f)
        if M["rep"] <= t < M["end"]:
            e["zoom"] = e.get("zoom", 1.0) * 1.3; e.setdefault("grade", {})["sat"] = 1.25
        ov = [(TAG, *POS["tag"], 1.0), (TAG2, *POS["tag2"], 1.0)]
        if M["rep"] <= t < M["end"]: ov.append((E.flat("REPLAY", 40, E.WHT, E.POPP, bg=(200, 30, 30)), *POS["rep"], 1.0))
        if p.get("hook") and t < M.get("hookend", 0) + 0.6:
            ov.append((E.text3d(p["hook_text"], POS["hook_sz"], E.WHT), *POS["hook"], E.pop_scale(t - 0.1)))
        if p.get("title") and 0.3 <= t < 3.3: ov.append((E.text3d(p["title"], POS["title_sz"], E.YEL), *POS["title"], E.pop_scale(t - 0.3)))
        if VERT and plan.get("headline") and not (p.get("hook") and t < M.get("hookend", 0) + 0.6) and not (p.get("title") and 0.3 <= t < 3.3):
            ov.append((HEADBOX, 540, 150, 1.0))
        if p.get("chapter") and t < 2.6: ov += lower_third(p["chapter"], p.get("chapter_sub"))
        # KILL FEED MAGNIFIER (Colton Dec 24 2026: "you're missing that feature... in slow motion you can't tell they're double kills"):
        # on every multi-kill or collateral, the game's own kill feed enlarged from the first hit to the end of the play;
        # during the replay it holds the feed as it looks after the last kill so all the lines are readable.
        if MAG and (len(S) >= 2 or p.get("replay")) and t >= M["imp0"] + 0.12:
            box = p.get("feed", FEED_MP)
            src_t = S[-1] + 0.7 if M["rep"] <= t < M["end"] else st
            e["mags"] = [{"box": box, "dst": MAG_DST, "w": MAG_W, "src_t": src_t, "border": (216, 182, 41)}]
        e["overlays"] = ov; return e
    def audio(game, dur):
        g = gamebuf(game, dur, 0.9); L = []
        if k3:
            muff = lp(g, 450) * 0.55; mask = np.ones(len(g), np.float32)
            for x in imps: mask[int(x * SR):int((x + 0.8) * SR)] = 0
            mask[int(max(0, M["ban"] - 0.15) * SR):] = 0
            mask = np.convolve(mask, np.ones(2400) / 2400, "same")[:, None]; g = muff * mask + g * (1 - mask) * 1.1
            L += [(heartbeat(bpm, dur - 0.3), 0, 1.0)]
            for x in imps: L += [(breath(0.9), x - 1.0, 0.8), (ring(1.4), x + 0.02, 1.0), (sub_drop(0.9), x, 0.8)]
        else:
            for x in imps: L += [(E.sfx_bass(0.8), x, 1.0), (E.sfx_chime(), x + 0.05, 0.4)]
            L += [(E.sfx_whoosh(0.3), dur - 0.2, 1.0)]
        return g + stack(dur, L)
    out = os.path.join(OUTD, f"p{k:02d}.mp4")
    d = E.render(tl.p, fx, out, audio)
    json.dump({"p": tl.p, "m": M, "d": d}, open(os.path.join(OUTD, f"p{k:02d}.json"), "w"))
    return out, d, k3

parts = []
for k, p in enumerate(plan["plays"]):
    jp = os.path.join(OUTD, f"p{k:02d}.json")
    if os.path.exists(jp): o, d, k3 = os.path.join(OUTD, f"p{k:02d}.mp4"), json.load(open(jp))["d"], p.get("style") == "k3"
    else: o, d, k3 = render_play(k, p)
    parts.append((o, d, k3)); print(k, os.path.basename(p["src"]), round(d, 2), flush=True)

# join (re-encode for exact timing), then the music bed
lst = os.path.join(OUTD, "list.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(o)}'\n" for o, _, _ in parts))
joined = os.path.join(OUTD, "joined.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", joined], check=True)
total = sum(d for _, d, _ in parts)
m = E.wav(E.CL + "/music/N2_dubstep_140bpm.mp3"); loop = m[int(13.73 * SR):int(56.0 * SR)]
DROP_AT = float(plan.get("drop_at") or 1.0)           # output second of the hook shot: the N2 slam (13.73 s) lands there
bed = m[int(max(0.0, 13.73 - DROP_AT) * SR):int(56.0 * SR)]
while len(bed) < total * SR + SR: bed = np.concatenate([bed, loop])
bed = bed[:int(total * SR) + 1] * float(plan.get("music_vol", 0.22))
t0 = 0.0
for o, d, k3 in parts:
    if k3: bed[int(t0 * SR):int((t0 + d) * SR)] *= 0.25
    t0 += d
f = int(2.0 * SR); bed[-f:] *= np.linspace(1, 0, f)[:, None]
game = subprocess.run(["ffmpeg", "-v", "error", "-i", joined, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
g = np.frombuffer(game, np.float32).reshape(-1, 2); n = min(len(g), len(bed)); mix = g[:n] + bed[:n]
pk = np.abs(mix).max() + 1e-9; mix = (np.tanh(mix / pk * 1.6) / np.tanh(1.6) * 0.89).astype(np.float32)
aw = os.path.join(OUTD, "mix.f32"); mix.tofile(aw)
final = os.path.join(OUTD, "long_nocta.mp4")
br = "6M" if total < 200 else "4.5M"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", aw, "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "medium", "-b:v", br, "-maxrate", "8M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", final], check=True)
print("total", round(total, 1), "s (no card yet)")
