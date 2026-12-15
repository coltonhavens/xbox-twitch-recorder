# remix only: new mix.wav swapped into the finished *_cta.mp4 files, end-card sound kept
import json,subprocess,numpy as np
M=json.load(open('mixargs.json'))
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*M["args"],"-filter_complex",open('mix_fc.txt').read(),"-map","[a]","-c:a","pcm_s16le","mix.wav"],check=True)
for k in ("16x9","vertical"):
    f=f"../out/zodiac_snowball_win_hype_{k}_cta.mp4"; o=f"final_{'16x9' if k=='16x9' else 'vertical'}_cta.mp4"
    fc=f"[1:a]apad=whole_dur=62.6,atrim=0:62.6,aformat=sample_rates=48000:channel_layouts=stereo[x];[0:a]atrim=start=62.6,asetpts=PTS-STARTPTS[c];[x][c]concat=n=2:v=0:a=1[a]"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",o,"-i","mix.wav","-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",f],check=True)
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","../out/zodiac_snowball_win_hype_16x9_cta.mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout,np.int16)/32768
print(len(x)/16000,[round(20*np.log10(np.sqrt((x[int(t*16000):int((t+.5)*16000)]**2).mean())+1e-9)) for t in np.arange(0,65,.5)])
