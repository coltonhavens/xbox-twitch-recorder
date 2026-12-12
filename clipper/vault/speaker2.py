# Find the voice-chat speaker icon anywhere on the right 60% of the screen, OCR the gamertag next to it.
import json, sys, subprocess, numpy as np, cv2, pytesseract, re
TPL = cv2.cvtColor(cv2.imread("/tmp/vault/tpl.png"), cv2.COLOR_BGR2GRAY)
def frame(ts, t):
    b = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",ts,"-frames:v","1","-vf","scale=1280:720","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(720, 1280, 3) if len(b) == 720*1280*3 else None
def names(f):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    reg = g[40:640, 500:1260]
    res = cv2.matchTemplate(reg, TPL, cv2.TM_CCOEFF_NORMED)
    ys, xs = np.where(res >= 0.66); out = []; used = []
    for y, x in sorted(zip(ys, xs), key=lambda p: -res[p[0], p[1]]):
        if any(abs(y - u) < 10 and abs(x - v) < 20 for u, v in used): continue
        used.append((y, x)); Y, X = y + 40, x + 500
        strip = g[max(0, Y - 3):Y + 17, X + 16:min(1280, X + 250)]
        if strip.size == 0: continue
        s = cv2.resize(strip, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        _, b = cv2.threshold(s, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        t = pytesseract.image_to_string(b, config="--psm 7").strip()
        t = re.sub(r"[^\w\[\]\-\. ]", "", t).strip()
        if sum(ch.isalnum() for ch in t) >= 4: out.append(t)
        if len(used) >= 3: break
    return out
if __name__ == "__main__":
    vod, ts = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3:
        for t in sys.argv[3:]: print(t, names(frame(ts, float(t))))
        sys.exit()
    P = f"/tmp/vault/lines_{vod}.json"; R = json.load(open(P))
    for r in R:
        seen = {}
        for t in (r["s"] + 0.25, (r["s"] + r["e"]) / 2, r["e"] - 0.15):
            f = frame(ts, t)
            if f is not None:
                for n in names(f): seen[n] = seen.get(n, 0) + 1
        r["speaker_tags"] = sorted(seen, key=lambda k: -seen[k])
    json.dump(R, open(P, "w"), indent=0)
    print(vod, len(R), "lines,", sum(1 for r in R if r["speaker_tags"]), "with a speaker tag")
