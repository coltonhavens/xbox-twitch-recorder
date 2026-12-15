#!/usr/bin/env python3
"""Scan a whole stream for multi-kills and one-shots (Colton Dec 15: "triple kills and double kills and one shot kills
or one shot downs. These can all be used later").

usage: scan_multikills.py VOD OUTDIR [--file local.mp4|.ts --offset VOD_SECONDS_AT_FILE_START]
Gets the video (Twitch HLS pieces joined, or the recorder's Drive copy when Twitch deleted it; Drive needs
XTR_DRIVE_AUTH, i.e. GitHub Actions), then one pass at 3 fps over 1280x720:
  - Warzone: top-right banner (ENEMY DOWNED / ELIMINATED / SQUAD WIPED / TEAMMATE ... / killstreaks) onsets via
    yellow pixels, OCR of the banner text, weapon box at the shot (sniper -> one-shot candidate)
  - Multiplayer: center medal band OCR when bright text appears (DOUBLE/TRIPLE/QUAD KILL, ONE SHOT, LONGSHOT,
    HEADSHOT, COLLATERAL, KILLCHAIN ...)
Writes OUTDIR/<vod>.json (events, clusters, one-shot candidates) and OUTDIR/sheets/<vod>_<t>.jpg contact sheets for
every cluster of 3+ (to check by eye before using). Everything is a CANDIDATE until checked."""
import json, os, re, subprocess, sys, tempfile, urllib.request
import numpy as np, cv2
from PIL import Image
import pytesseract
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import twitch_fetch as tf
SNIPERS = re.compile(r"[MH]OS[IT]N|AGANT|NAGA|KATT|LONGBOW|XRK|KAR98|SPR|FJX|LOCKWOOD|SVD|HDR|AMR|LR 7|VICTUS|ZRG|LA-B|MCPR|SP-X|TYPE 63|SNIPER|KV ?INHIB|BROADSIDE", re.I)
MEDAL = re.compile(r"DOUBLE|TRIPLE|QUAD|FURY|FRENZY|SUPER|MEGA|ONE ?SHOT|LONG ?SHOT|HEAD ?SHOT|COLLAT|KILL ?CHAIN|SQUAD ?WIPE|BLOODTHIRSTY|MERCILESS|RUTHLESS|POINT ?BLANK|BUZZ ?KILL", re.I)
FPS = 3
ENEMY = re.compile(r"EN[EI]?[MH]Y|D[O0]WN|[O0]WNED|ELIMIN|WIPED")
ENEMY_LINE = re.compile(r"EN[EI]?[MH]Y\W{0,3}\S*D[O0]WN|D[O0]WNED|ELIMINATED")
KNOWN = re.compile(ENEMY.pattern + r"|TEAM|UAV|BOMB|ARTILLERY|AIRSTRIKE|PRECISION|MORTAR|CLUSTER")

def ocr(img, scale=3):
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); g = cv2.resize(g, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
    return " ".join(pytesseract.image_to_string(g, config="--psm 6").split())

def drive_full(vod, out):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    import urllib.parse
    creds = Credentials.from_authorized_user_info(json.loads(os.environ["XTR_DRIVE_AUTH"])["oauth"]); creds.refresh(Request())
    H = {"Authorization": f"Bearer {creds.token}"}
    q = f"'{tf.ARCHIVE_FOLDER}' in parents and name = 'MrHype420-{vod}.mp4' and trashed = false"
    files = json.load(urllib.request.urlopen(urllib.request.Request(
        "https://www.googleapis.com/drive/v3/files?" + urllib.parse.urlencode({"q": q, "fields": "files(id,size)"}), headers=H), timeout=60)).get("files", [])
    if not files: raise SystemExit(f"VOD {vod}: not on Twitch and no Drive backup")
    url = f"https://www.googleapis.com/drive/v3/files/{files[0]['id']}?alt=media"
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=600) as r, open(out, "wb") as f:
        while True:
            b = r.read(16 << 20)
            if not b: break
            f.write(b)

def get_video(vod, d):
    try:
        base, frags, live = tf.playlist(vod, "720p")
    except SystemExit:
        p = os.path.join(d, "full.mp4"); drive_full(vod, p); return p, 0.0, "drive"
    if live: raise SystemExit(f"{vod} is still live")
    p = os.path.join(d, "full.ts")
    subprocess.run(["python3", os.path.join(HERE, "rawfetch.py"), vod, "0", "999999", p], check=True)
    return p, 0.0, "twitch"

def scan(path, offset):
    W, H = 1280, 720
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    hist = []; events = []; prev_y = 0; prev_med = 0; pending = []; i = 0; last_stack = [0]
    while True:
        b = rd.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = offset + i / FPS
        hist.append((t, fr)); hist = hist[-4:]
        ban = cv2.resize(fr[60:260, 840:1280], (220, 100))
        y = int(((ban[..., 0] > 200) & (ban[..., 1] > 180) & (ban[..., 2] < 90)).sum())
        if y > 150 and prev_y <= 150:                       # new banner: read it ~0.7 s later, weapon at the shot
            pending.append({"t": round(t, 2), "kind": "banner", "due": t + 0.67,
                            "weapon": ocr(hist[0][1][625:665, 900:1120]) if len(hist) > 1 else ""})
        prev_y = y
        med = fr[150:330, 380:900]
        bright = int(((med.max(axis=2) > 225) & (med.min(axis=2) < 120)).sum() + (med.min(axis=2) > 235).sum())
        if i % FPS == 0 and bright > 900 and abs(bright - prev_med) > 400:
            txt = ocr(med, 2)
            m = MEDAL.findall(txt)
            if m: events.append({"t": round(t, 2), "kind": "medal", "text": txt[:80], "medals": sorted({x.upper() for x in m})})
        if i % FPS == 0: prev_med = bright
        for p in [p for p in pending if t >= p["due"]]:
            txt = ocr(fr[80:140, 1000:1280])
            if not KNOWN.search(txt.upper()) and not p.get("retry"):
                p["retry"] = True; p["due"] = t + 0.67; continue        # banner still animating: read once more
            stack = ocr(fr[60:300, 980:1280], 2).upper()          # the whole banner stack: 2 downs at once = 2 lines
            n_now = len(ENEMY_LINE.findall(stack))
            p["new"] = max(1, n_now - last_stack[0]) if ENEMY.search(txt.upper()) else 0
            last_stack[0] = n_now
            p["text"] = txt; p.pop("due"); p.pop("retry", None); events.append(p); pending.remove(p)
        i += 1
    rd.wait()
    return events, i / FPS

def classify(events):
    downs = []
    for e in events:
        if e["kind"] != "banner": continue
        tx = e.get("text", "").upper()
        if re.search(r"TEAM|T[E3]AMM", tx): e["what"] = "teammate"
        elif ENEMY.search(tx): e["what"] = "enemy"; downs.append(e)
        elif re.search(r"UAV|BOMB|ARTILLERY|AIRSTRIKE|PRECISION|MORTAR|CLUSTER|RUN", tx): e["what"] = "killstreak"
        else: e["what"] = "other"
    clusters = []
    for e in downs:
        if clusters and e["t"] - clusters[-1][-1]["t"] <= 10: clusters[-1].append(e)
        else: clusters.append([e])
    mk = [{"t_first": c[0]["t"], "t_last": c[-1]["t"], "n": sum(max(1, x.get("new", 1)) for x in c), "span": round(c[-1]["t"] - c[0]["t"], 1),
           "banners": [x.get("text", "")[:40] for x in c], "source": "banner"} for c in clusters if sum(max(1, x.get("new", 1)) for x in c) >= 2]
    for e in events:                                       # multiplayer medals
        if e["kind"] == "medal":
            for m, n in (("QUAD", 4), ("TRIPLE", 3), ("DOUBLE", 2), ("FURY", 4), ("FRENZY", 5)):
                if re.search(rf"\b{m}\b(\s*KILL)?" if m in ("FURY", "FRENZY") else rf"\b{m}\s*KILL", e["text"].upper()):
                    mk.append({"t_first": e["t"], "t_last": e["t"], "n": n, "span": None, "banners": [e["text"]], "source": "medal"}); break
    one = [{"t": e["t"], "weapon": e.get("weapon", ""), "banner": e.get("text", "")[:40], "source": "sniper banner"}
           for e in downs if SNIPERS.search(e.get("weapon", ""))]
    one += [{"t": e["t"], "weapon": "", "banner": e["text"], "source": "medal"} for e in events
            if e["kind"] == "medal" and any(re.search(r"ONE ?SHOT", x) for x in e["medals"])]
    return sorted(mk, key=lambda m: m["t_first"]), sorted(one, key=lambda o: o["t"])

def sheets(path, offset, vod, mk, outdir):
    os.makedirs(os.path.join(outdir, "sheets"), exist_ok=True)
    for m in [m for m in mk if m["n"] >= 3]:
        a = max(0, m["t_first"] - 3 - offset); dur = (m["t_last"] - m["t_first"]) + 5
        out = os.path.join(outdir, "sheets", f"{vod}_{int(m['t_first'])}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.2f}", "-i", path, "-t", f"{dur:.2f}", "-vf",
                        f"fps={min(4, 24 / dur):.3f},scale=480:-1,drawtext=text='%{{pts\\:hms\\:{a + offset:.2f}}}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=6x4",
                        "-frames:v", "1", out])
        m["sheet"] = os.path.basename(out)

if __name__ == "__main__":
    vod, outdir = sys.argv[1], sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        if "--file" in sys.argv:
            path = sys.argv[sys.argv.index("--file") + 1]; offset = float(sys.argv[sys.argv.index("--offset") + 1]) if "--offset" in sys.argv else 0.0; src = "file"
        else:
            path, offset, src = get_video(vod, d)
        events, dur = scan(path, offset)
        mk, one = classify(events)
        sheets(path, offset, vod, mk, outdir)
    res = {"vod": vod, "source": src, "scanned_seconds": round(dur, 1), "multikills": mk, "oneshot_candidates": one, "events": events}
    json.dump(res, open(os.path.join(outdir, f"{vod}.json"), "w"), indent=1)
    print(vod, src, "multi-kills:", {n: sum(1 for m in mk if m["n"] == n) for n in sorted({m["n"] for m in mk})}, "one-shot candidates:", len(one))
