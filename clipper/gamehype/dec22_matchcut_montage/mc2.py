#!/usr/bin/env python3
"""Find the best match-cut point between the end of clip X and the start of clip Y.
Compares, frame by frame: gun/viewmodel look (bottom-right area), camera motion (optical flow), scoped or not.
best_cut(srcX, endX, srcY, startY, end_win=(-0.1, 0.7), start_win=(-0.8, 0.4)) -> (cut_out_time_in_X, cut_in_time_in_Y, score)"""
import subprocess
import numpy as np
import cv2

W, H, FPS = 320, 180, 30

def frames(src, t0, t1):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(max(0, t0)), "-i", src, "-t", str(t1 - max(0, t0)),
                          "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W)

def feats(fr):
    out = []
    prev = None
    for f in fr:
        gun = cv2.resize(f[int(H * 0.45):, int(W * 0.45):], (48, 30)).astype(np.float32)
        gun = (gun - gun.mean()) / (gun.std() + 1e-3)
        c = f[H // 2 - 30:H // 2 + 30, W // 2 - 30:W // 2 + 30].astype(np.float32)
        ring = f[H // 2 - 70:H // 2 + 70, W // 2 - 90:W // 2 + 90].astype(np.float32)
        scoped = float(ring.mean() < 0.6 * f.mean() + 10 and c.mean() > ring.mean())   # dark ring around a lighter center
        if prev is None: flow = np.zeros(2, np.float32)
        else:
            fl = cv2.calcOpticalFlowFarneback(prev, f, None, 0.5, 2, 15, 2, 5, 1.1, 0)
            flow = np.array([np.median(fl[..., 0]), np.median(fl[..., 1])], np.float32)
        prev = f
        lay = cv2.resize(f, (32, 18)).astype(np.float32)
        lay = (lay - lay.mean()) / (lay.std() + 1e-3)
        ce = cv2.Canny(f[H//2-50:H//2+50, W//2-70:W//2+70], 60, 140).astype(np.float32)
        ce = cv2.resize(cv2.GaussianBlur(ce,(9,9),0), (28, 20))
        ce = (ce - ce.mean()) / (ce.std() + 1e-3)
        out.append((gun, flow, scoped, lay, ce))
    return out

def best_cut(srcX, endX, srcY, startY, end_win=(-0.1, 0.7), start_win=(-0.8, 0.4)):
    a0, a1 = endX + end_win[0], endX + end_win[1]
    b0, b1 = startY + start_win[0], startY + start_win[1]
    FX, FY = feats(frames(srcX, a0 - 1 / FPS, a1)), feats(frames(srcY, b0 - 1 / FPS, b1))
    best = (1e9, 0, 0)
    for i in range(1, len(FX)):
        gx, fx, sx, lx, cx = FX[i]
        for j in range(1, len(FY)):
            gy, fy, sy, ly, cy = FY[j]
            look = float(np.mean((gx - gy) ** 2))                     # gun/viewmodel position
            motion = float(np.linalg.norm(fx - fy)) / 3.0             # camera motion direction/speed
            layout = float(np.mean((lx - ly) ** 2))                    # whole-screen layout (scope circle vs open view)
            score = look + motion + 1.2 * layout + 2.0 * abs(sx - sy) + 0.8 * float(np.mean((cx - cy) ** 2))
            if score < best[0]: best = (score, i, j)
    s, i, j = best
    return round(a0 + (i - 1) / FPS, 3), round(b0 + (j - 1) / FPS, 3), round(s, 3)

if __name__ == "__main__":
    import sys
    print(best_cut(sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])))
