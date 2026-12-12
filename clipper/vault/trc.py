# chunked transcription (20 min pieces, keeps memory low). usage: trc.py in.wav out.jsonl
import sys, json, subprocess, numpy as np, time
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]; CH = 1200
dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
m = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
with open(out, "w") as f:
    a = 0.0
    while a < dur:
        x = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(CH),"-i",src,"-af","highpass=f=150,lowpass=f=6000,dynaudnorm=f=150:g=15:p=0.9","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
        segs, _ = m.transcribe(x, word_timestamps=True, vad_filter=False, no_speech_threshold=0.5, compression_ratio_threshold=2.2, beam_size=1, condition_on_previous_text=False)
        for s in segs:
            f.write(json.dumps({"s": round(a+s.start,2), "e": round(a+s.end,2), "t": s.text.strip(), "p": round(s.avg_logprob,2),
                                "w": [[round(a+w.start,2), round(a+w.end,2), w.word, round(w.probability,2)] for w in s.words]}) + "\n")
        f.flush(); print("chunk", a, flush=True); a += CH
print("done")
