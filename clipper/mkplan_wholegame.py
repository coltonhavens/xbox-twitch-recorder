#!/usr/bin/env python3
"""Whole-game count-up plan builder (Jan 2 2027). Input json: vod, off (window start), ticks (local HUD kill ticks), lines (long-video cfg line strings WORD@s-e, local),
extra [[a,b]], cut [[a,b]], replay [[a,b,speed]], zooms [[a,b]], covers [[t0,t1,from]], moods [[a,b,mood]], title, setup, meaning, story, caption, name.
usage: mkplan_wholegame.py game.json plan.json  (all local times; off is added)"""
import json, sys, re
def build(g):
    off = g["off"]; iv = []
    for t in g["ticks"]: iv.append([t - g.get("pre", 3.5), t + g.get("post", 1.8)])
    words = []; boost = []; bleep = []
    for ln in g["lines"]:
        ws = []
        for tok in ln.split():
            w, tt = tok.rsplit("@", 1); s, e = map(float, tt.split("-"))
            ws.append((w, s, e))
        s0, e0 = ws[0][1], ws[-1][2]
        iv.append([s0 - 0.5, e0 + 0.7]); boost.append([round(s0 - 0.1 + off, 2), round(e0 + 0.15 + off, 2)])
        for k, (w, s, e) in enumerate(ws):
            wd = w.lower()
            wd = re.sub(r"^i(?=$|[',.!?])", "I", wd)
            if k == 0 or (words and words[-1]["w"][-1:] in ".!?" and words[-1]["spk"] == "me"): wd = wd[:1].upper() + wd[1:]
            words.append({"w": wd, "s": round(s + off, 2), "e": round(e + off, 2), "spk": "me"})
            if "*" in w: bleep.append([round(s + off, 2), round(e + off, 2)])
    for a, b in g.get("extra", []): iv.append([a, b])
    iv.sort(); m = []
    for a, b in iv:
        if m and a <= m[-1][1] + g.get("gap", 2.5): m[-1][1] = max(m[-1][1], b)
        else: m.append([a, b])
    for c in g.get("cut", []):       # remove ranges inside pieces
        n = []
        for a, b in m:
            if c[1] <= a or c[0] >= b: n.append([a, b])
            else:
                if a < c[0]: n.append([a, c[0]])
                if c[1] < b: n.append([c[1], b])
        m = n
    ticks = g["ticks"]
    for i, t in enumerate(ticks):
        s = t - 0.15
        if i + 1 < len(ticks) and ticks[i + 1] - t < 0.5: e = ticks[i + 1] - 0.17
        else: e = t + 0.6
        words.append({"w": f"{i + 1}!", "s": round(s + off, 2), "e": round(e + off, 2), "spk": "callout"})
    words.sort(key=lambda w: w["s"])
    P = [[round(a + off, 1), round(b + off, 1)] for a, b in m]
    for a, b, sp in g.get("replay", []):
        i = max(k for k, p in enumerate(P) if p[0] <= a + off)
        P.insert(i + 1, [round(a + off, 2), round(b + off, 2), sp])
    plan = {"vod": g["vod"], "pieces": P, "title": g["title"], "meaning": g["meaning"], "story": g["story"], "type": "gameplay",
            "setup": g["setup"], "words": words, "zooms": [{"t0": round(a + off, 2), "t1": round(b + off, 2), "box": "feed"} for a, b in g.get("zooms", [])],
            "moods": [[round(a + off, 1), round(b + off, 1), md] for a, b, md in g["moods"]], "boost": boost, "bleep": bleep,
            "caption": g["caption"], "name": g["name"]}
    if g.get("covers"): plan["covers"] = [{"t0": round(a + off, 2), "t1": round(b + off, 2), "from": round(f + off, 2)} for a, b, f in g["covers"]]
    tot = sum((p[1] - p[0]) / (p[2] if len(p) > 2 else 1) for p in P)
    return plan, tot
if __name__ == "__main__":
    g = json.load(open(sys.argv[1])); p, tot = build(g)
    json.dump(p, open(sys.argv[2], "w"), indent=1)
    print(sys.argv[2], "pieces", len(p["pieces"]), "len %.1f s" % tot)
    for q in p["pieces"]: print("  ", q, round(q[1] - q[0], 1))
