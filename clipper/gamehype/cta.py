# mrhype420.com call to action for every MrHype420 gaming edit (standing rule, Dec 12 2026).
#  1) "PLAY WITH ME: MRHYPE420.COM" under the green MrHype420 tag for the whole video
#  2) a 2.5 s end card AFTER the video (never cuts the last reaction):
#     WANT TO PLAY WITH ME? / MRHYPE420.COM (green) / rasta stripe / GET MY GAMERTAG / laughing cartoon (kit k2)
# Usage: python3 cta.py final_16x9.mp4 final_vertical.mp4   -> writes *_cta.mp4 next to each (both < 90 MB)
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = CL + "/fonts/Inter-ExtraBold.otf"; KIT = CL + "/kit/k2.png"; MUS = CL + "/music/N2_dubstep_140bpm.mp3"
CARD = 2.5
import shutil
FFMPEG = shutil.which("ffmpeg") or os.path.expanduser("~/bin/ffmpeg")
FFPROBE = shutil.which("ffprobe") or os.path.expanduser("~/bin/ffprobe")
def run(a): subprocess.run([FFMPEG, "-nostdin", "-v", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

def card_png(last, W, H, out):
    bg = Image.open(last).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(18))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.62)
    d = ImageDraw.Draw(bg); v = H > W
    def ctext(y, s, size, fill, stroke):
        f = ImageFont.truetype(FONT, size); tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
        return f
    if v:
        ctext(330, "WANT TO PLAY", 104, (255, 255, 255), 9); ctext(450, "WITH ME?", 104, (255, 255, 255), 9)
        ctext(615, "MRHYPE420.COM", 100, (57, 255, 20), 10); sy, sw = 770, 760
        ctext(830, "GET MY GAMERTAG", 64, (255, 205, 0), 6); cs, cy = 760, 1000
    else:
        ctext(110, "WANT TO PLAY WITH ME?", 96, (255, 255, 255), 9)
        ctext(250, "MRHYPE420.COM", 130, (57, 255, 20), 10); sy, sw = 420, 900
        ctext(470, "GET MY GAMERTAG", 62, (255, 205, 0), 6); cs, cy = 470, 580
    x0 = (W - sw) // 2; h3 = 14
    for i, c in enumerate([(220, 30, 30), (255, 205, 0), (30, 170, 60)]):
        d.rectangle([x0, sy + i * h3, x0 + sw, sy + (i + 1) * h3 - 1], fill=c)
    k = Image.open(KIT).convert("RGBA"); k = k.resize((cs, int(k.height * cs / k.width)))
    bg.paste(k, ((W - cs) // 2, cy), k)
    bg.save(out)

def do(src, vertical, add_tag=True):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    base = os.path.splitext(src)[0]; D = dur(src)
    last = base + "_last.png"; card = base + "_card.png"
    run(["-sseof", "-0.1", "-i", src, "-frames:v", "1", last]); card_png(last, W, H, card)
    if vertical:
        tag = f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=(w-tw)/2:y=1556:fontsize=40:fontcolor=white:borderw=5:bordercolor=black"
    else:
        tag = (f"drawbox=x=1500:y=1052:w=380:h=28:color=black@0.55:t=fill,"
               f"drawtext=fontfile={FONT}:text='PLAY WITH ME\\: MRHYPE420.COM':x=1690-tw/2:y=1055:fontsize=21:fontcolor=white")
    if not add_tag: tag = "null"   # caller already drew the tag line in its own layout (render_clip.py)
    n = round(CARD * 30)
    fc = (f"[0:v]{tag},fps=30,format=yuv420p,setsar=1[m];"
          f"[1:v]loop=loop={n}:size=1:start=0,fps=30,trim=end_frame={n},zoompan=z='1+0.04*on/{n}':d=1:s={W}x{H}:fps=30,"
          f"fade=t=in:st=0:d=0.12:color=white,fade=t=out:st={CARD-0.3}:d=0.3,format=yuv420p,setsar=1[c];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];"
          f"[2:a]aresample=48000,atrim=0:0.45,afade=t=out:st=0.3:d=0.15,apad,atrim=0:{CARD},volume=0.8,aformat=channel_layouts=stereo[a1];"
          f"[m][a0][c][a1]concat=n=2:v=1:a=1[v][a]")
    out = base + "_cta.mp4"; br = "7M" if vertical else "8M"
    T = dur(src) + CARD                                  # Dec 18: long videos (3 min montage) need a lower bitrate to stay < 90 MB
    if T * float(br[:-1]) / 8 > 80: br = f"{max(2.0, 80 * 8 / T - 0.25):.2f}M"
    run(["-i", src, "-loop", "1", "-i", card, "-ss", "13.73", "-i", MUS, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-b:v", br, "-maxrate", "9M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", out])
    for f in (last, card): os.remove(f)
    mb = os.path.getsize(out) / 1e6
    print(out, round(dur(out), 2), "s", round(mb, 1), "MB")
    assert mb < 90, "over 90 MB: lower the bitrate"
    return out

if __name__ == "__main__":
    do(sys.argv[1], False)
    if len(sys.argv) > 2: do(sys.argv[2], True)
