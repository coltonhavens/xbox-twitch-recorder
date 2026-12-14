import subprocess, numpy as np, json
# yellow pixels in the top-right banner zone (ENEMY DOWNED / ELIMINATED / TEAMMATE banners) at 4 fps
W, H = 220, 100
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "G.mp4", "-vf", "fps=4,crop=440:200:840:60,scale=220:100",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
res = []
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(int)
    res.append(int(((a[..., 0] > 200) & (a[..., 1] > 180) & (a[..., 2] < 90)).sum()))
json.dump(res, open("yel.json", "w")); print(len(res))
