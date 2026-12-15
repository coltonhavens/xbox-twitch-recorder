# Generic royalty-free bed, 128 BPM. Build (heartbeat + drone + riser) -> dead stop -> bass slam at DROP -> beat to end.
import numpy as np, soundfile as sf, sys
SR = 48000
DROP = float(sys.argv[1]); END = float(sys.argv[2]); OUT = sys.argv[3]
BPM = 128; B = 60 / BPM
n = int(END * SR); t = np.arange(n) / SR
mix = np.zeros(n)
rng = np.random.default_rng(7)

def add(sig, at):
    i = int(at * SR)
    if i >= n: return
    j = min(n, i + len(sig)); mix[i:j] += sig[: j - i]

def kick(f0=150, f1=42, d=0.45, a=1.0):
    tt = np.arange(int(d * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 28)
    return a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7)

def sub808(d=1.6, f=41.2, a=0.9):
    tt = np.arange(int(d * SR)) / SR
    fr = f * (1 + 1.5 * np.exp(-tt * 30))
    s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-tt * 1.6)
    return a * s

def noise(d, decay, a, hp=False):
    s = rng.standard_normal(int(d * SR))
    if hp: s = np.diff(s, prepend=0)
    return a * s * np.exp(-np.arange(len(s)) / SR * decay)

def snare(a=0.5):
    tt = np.arange(int(0.25 * SR)) / SR
    return noise(0.25, 18, a * 0.7, True) + a * 0.5 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25)

def hat(a=0.12): return noise(0.05, 80, a, True)

# --- build: drone + heartbeat that tightens + riser
drone_end = DROP - 0.42
m = t < drone_end
mix[m] += 0.10 * np.sin(2 * np.pi * 55 * t[m]) * np.minimum(1, t[m] / 2)
mix[m] += 0.05 * np.sin(2 * np.pi * 82.4 * t[m] + 0.3 * np.sin(2 * np.pi * 0.2 * t[m]))
x = 0.0
while x < drone_end - 0.2:
    p = x / drone_end
    add(kick(90, 38, 0.3, 0.55 + 0.35 * p), x); add(kick(90, 38, 0.25, 0.35 + 0.3 * p), x + 0.22)
    x += 2 * B if p < 0.5 else (B if p < 0.8 else B / 2)
# riser: filtered noise + up-sweep over the last 3 s of the build
rs = max(0, drone_end - 3.0); L = int((drone_end - rs) * SR)
rt = np.arange(L) / SR; frac = rt / (drone_end - rs)
sweep = np.sin(2 * np.pi * np.cumsum(200 + 1800 * frac ** 2) / SR) * 0.08 * frac
nz = np.convolve(rng.standard_normal(L), np.ones(6) / 6, "same") * 0.12 * frac ** 2
add(sweep + nz, rs)
# --- DROP: slam
add(sub808(2.2), DROP); add(kick(200, 40, 0.6, 1.2), DROP); add(noise(1.8, 2.5, 0.35, True), DROP)  # crash
add(np.convolve(rng.standard_normal(int(2.5 * SR)), np.ones(40) / 40, "same") * 0.6 * np.exp(-np.arange(int(2.5 * SR)) / SR * 1.4), DROP)  # boom tail
# --- beat after drop (half-time trap)
x = DROP + 4 * B; k = 0
while x < END - 0.1:
    if k % 8 in (0, 3): add(kick(150, 42, 0.45, 0.8), x)
    if k % 8 == 0: add(sub808(4 * B * 0.95, [41.2, 41.2, 49, 36.7][(k // 8) % 4], 0.6), x)
    if k % 8 == 4: add(snare(0.45), x)
    add(hat(), x); add(hat(0.07), x + B / 2)
    x += B; k += 1
mix = np.tanh(mix * 1.1) * 0.85
fade = int(0.3 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
sf.write(OUT, np.stack([mix, mix], 1), SR)
print("ok", END)
