# Re-transcribe each vault line with small.en (better names like "Mr. Hype"), 1 s of context each side, keep words inside the line.
import csv, subprocess, numpy as np
from faster_whisper import WhisperModel
P = "/tmp/vault/MrHype420 Soundbite Vault/vault.csv"; R = list(csv.DictReader(open(P)))
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2)
for i, r in enumerate(R):
    s = float(r["time_s"]); d = float(r["length_s"]); a = max(0, s - 1.0)
    x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.2f}","-t",f"{d+2.0:.2f}","-i",f"/tmp/vault/a_{r['stream']}.wav","-af","highpass=f=150,lowpass=f=6000,dynaudnorm=f=100:g=9","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(x, word_timestamps=True, beam_size=3, condition_on_previous_text=False, initial_prompt="Call of Duty voice chat. Mr. Hype, MrHype420.")
    ws = [w for g in segs for w in g.words if a + w.end > s - 0.2 and a + w.start < s + d + 0.2]
    if ws: r["line_small"] = "".join(w.word for w in ws).strip()
    else: r["line_small"] = ""
    if i % 50 == 0: print(i, flush=True)
with open(P, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(R[0].keys()) + ([] if "line_small" in R[0] else ["line_small"])); w.writeheader(); w.writerows(R)
print("done")
