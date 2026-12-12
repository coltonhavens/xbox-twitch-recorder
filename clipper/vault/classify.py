# Split transcripts into lines, score each against Colton's voice, tag mood, cut each non-Colton candidate to a wav.
import json, sys, os, re, subprocess, numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav
enc = VoiceEncoder("cpu")
ME = np.load("/home/claude/xbox-twitch-recorder/clipper/kit/colton_voice.npy")
MOOD = {
 "hype":  r"\b(w snipe|w shot|nice|let'?s go|mr\.? ?hype|hype|crazy|insane|good one|sheesh|holy|clean|beast|goat|carry|went crazy|oh my god)\b",
 "salty": r"\b(hate|cheat|cheater|report|reported|quit|stop|camp|camping|lag|lagging|bro come on|how did|how you|what the|bs|bull)\b",
 "trash": r"\b(bitch|trash|ass|jackass|garbage|bot|noob|clown|loser)\b",
 "beg":   r"\b(please|hurry|help|come on)\b",
 "funny": r"\b(ha ha|haha|lol|embarrass|government name|alcohol)\b",
}
def lines(tr):
    out = []
    for d in map(json.loads, open(tr)):
        cur = []
        for s, e, w, p in d["w"]:
            if cur and (s - cur[-1][1] > 0.6 or e - cur[0][0] > 6): out.append(cur); cur = []
            cur.append((s, e, w.strip(), p))
            if w.strip().endswith((".", "!", "?")) and e - cur[0][0] > 0.6: out.append(cur); cur = []
        if cur: out.append(cur)
    return out
def main(vod, tr):
    wav = f"/tmp/vault/a_{vod}.wav"; os.makedirs(f"/tmp/vault/lines/{vod}", exist_ok=True); res = []
    for L in lines(tr):
        s, e = L[0][0], L[-1][1]; text = " ".join(w for _, _, w, _ in L); words = re.findall(r"[a-z']+", text.lower())
        if e - s < 0.5 or len(words) < 2: continue
        conf = float(np.mean([p for *_, p in L]))
        if conf < 0.35: continue
        a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",f"{max(0,s-0.1):.2f}","-t",f"{e-s+0.2:.2f}","-i",wav,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
        if len(a) < 8000: a = np.pad(a, (0, 8000 - len(a)))
        try: emb = enc.embed_utterance(preprocess_wav(a, source_sr=16000)); sim = float(emb @ ME / (np.linalg.norm(emb) * np.linalg.norm(ME)))
        except Exception: sim = 1.0
        rms = float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9))
        moods = [k for k, r in MOOD.items() if re.search(r, text.lower())]
        res.append({"vod": vod, "s": round(s, 2), "e": round(e, 2), "text": text, "conf": round(conf, 2), "me_sim": round(sim, 3), "rms": round(rms, 1), "moods": moods})
    json.dump(res, open(f"/tmp/vault/lines_{vod}.json", "w"), indent=0)
    sims = np.array([r["me_sim"] for r in res]); print(vod, len(res), "lines; me_sim pct 10/50/90:", np.percentile(sims, [10, 50, 90]).round(3))
if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
