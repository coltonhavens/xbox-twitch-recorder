"""HOUSE MIX: the one audio mix every MrHype420 edit uses (Colton's standing rules, RUNBOOK Dec 9 SOUNDBITE MIX LEVELS + Dec 22).
- Music only ENHANCES the game: bed well under the game sound, never louder than it.
- When Colton (or a teammate line we use) talks: music almost gone, game ducked, his voice cleaned + compressed and ~10 dB over the game.
- Announcer / streak freezes: music almost gone, announcer on top.
- Fade the music in over the first 1.5 s; nothing slams in at the start.
usage: mix(video_in, out, voice=[(t0,t1),..], announcer=[(t0,t1),..], music=path, music_start=13.73)
  times are seconds in video_in. Video is copied untouched."""
import subprocess
MUSIC_BED = 0.10      # music under gameplay (game ~0.85)
MUSIC_DUCK = 0.02     # music under his voice / announcer
GAME = 0.85
GAME_UNDER_VOICE = 0.45
VOICE_GAIN = 2.4      # on top of the cleaned voice chain -> ~9-12 dB over the game
def _ex(w, pad=(0.12, 0.25)):
    return "+".join(f"between(t,{a-pad[0]:.2f},{b+pad[1]:.2f})" for a, b in w) or "0"
def mix(vin, out, voice=(), announcer=(), music=None, music_start=13.73):
    D = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",vin],capture_output=True,text=True).stdout)
    V, A = _ex(voice), _ex(announcer, (0.05, 0.1))
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit[g][vx];"
          f"[g]volume='if(gt({V},0),{GAME_UNDER_VOICE},{GAME})':eval=frame[gd];"
          f"[vx]highpass=f=180,lowpass=f=5000,acompressor=threshold=0.03:ratio=6:attack=5:release=120:makeup=5,"
          f"volume='if(gt({V},0),{VOICE_GAIN},0)':eval=frame[vb];")
    ins = ["-i", vin]
    if music:
        ins += ["-stream_loop", "-1", "-i", music]
        fc += (f"[1:a]atrim=start={music_start},asetpts=PTS-STARTPTS,atrim=0:{D:.2f},aresample=48000,aformat=channel_layouts=stereo,"
               f"volume='if(gt({V}+{A},0),{MUSIC_DUCK},{MUSIC_BED})':eval=frame,afade=t=in:st=0:d=1.5,afade=t=out:st={max(0,D-1.2):.2f}:d=1.2[m];"
               f"[gd][vb][m]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]")
    else:
        fc += "[gd][vb]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*ins,"-filter_complex",fc,"-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{D:.3f}",out],check=True)
