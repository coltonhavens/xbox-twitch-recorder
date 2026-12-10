BL=60/140; N="/tmp/mus/N2.mp3"
def b(n): return n*BL
segs=[]  # (src_start, dur, vol_expr) concatenated
segs.append((13.73-b(10), b(30), f"if(lt(t,{b(10):.3f}),0.65,if(lt(t,{b(12):.3f}),0.9,0.65))"))
hook_tail = b(9)   # slow 3b + freeze 2b + outline 4b handled separately (tape-stop then silence)
segs_body=[(13.73,b(33),f"if(lt(t,{b(2):.3f}),0.9,0.62)"),
           (13.73-b(12),b(18),f"if(lt(t,{b(12):.3f}),0.55,if(lt(t,{b(14):.3f}),0.9,0.62))"),
           (96.05-b(12),b(15),f"if(lt(t,{b(12):.3f}),0.55,if(lt(t,{b(14):.3f}),0.9,0.62))")]
riser=b(5); sil=b(3)
fc=[]
fc.append(f"[1:a]aresample=48000,atrim=start={segs[0][0]:.4f}:duration={segs[0][1]:.4f},asetpts=PTS-STARTPTS,volume='{segs[0][2]}':eval=frame[m0]")
fc.append(f"[1:a]aresample=48000,atrim=start={segs[0][0]+segs[0][1]:.4f}:duration={b(3)*0.7:.4f},asetpts=PTS-STARTPTS,asetrate=48000*0.7,aresample=48000,lowpass=f=700,volume=0.55,afade=t=out:st={b(3)-0.2:.3f}:d=0.2,apad=pad_dur={b(6):.4f},atrim=0:{hook_tail:.4f}[m1]")
for i,(s,d,v) in enumerate(segs_body):
    fc.append(f"[1:a]aresample=48000,atrim=start={s:.4f}:duration={d:.4f},asetpts=PTS-STARTPTS,volume='{v}':eval=frame[mb{i}]")
fc.append(f"[1:a]aresample=48000,atrim=start={11.45-riser:.4f}:end=11.45,asetpts=PTS-STARTPTS,volume='0.35+0.4*t/{riser:.3f}':eval=frame,apad=pad_dur={sil:.4f},atrim=0:{riser+sil:.4f}[mp0]")
fc.append(f"[1:a]aresample=48000,atrim=start=13.73:duration={b(5):.4f},asetpts=PTS-STARTPTS,volume=0.9,afade=t=out:st={b(5)-0.6:.3f}:d=0.6[mp1]")
fc.append("[m0][m1][mb0][mb1][mb2][mp0][mp1]concat=n=7:v=0:a=1[mus0]")
VW=[(2.60,4.20),(23.90,26.10),(29.55,31.40)]
duck="+".join(f"between(t,{a},{c})" for a,c in VW)
fc.append(f"[mus0]volume='if(gt({duck},0),0.03,1)':eval=frame[mus]")
fc.append(f"[0:a]volume='if(gt({duck},0),0.05,1)':eval=frame[g]")
# impacts
fc.append(f"[1:a]aresample=48000,atrim=start=13.73:duration=0.45,asetpts=PTS-STARTPTS,apad=pad_dur=1.6,aecho=0.8:0.75:70|140|280:0.5|0.35|0.22,afade=t=out:st=0.6:d=1.4,volume=1.3,asplit[ia][ib]")
fc.append(f"[ia]adelay={int(b(35)*1000)}|{int(b(35)*1000)}[i1]")
fc.append(f"[ib]atrim=0:{b(3):.3f},areverse,afade=t=in:d=0.5,volume=0.9,adelay={int(b(110)*1000)}|{int(b(110)*1000)}[i2]")
# voices
V=[(183.25,184.70,2.69),(187.75,189.86,23.95),(827.85,829.62,29.60)]
fc.append(f"[2:a]aresample=48000,highpass=f=180,lowpass=f=5000,acompressor=threshold=-30dB:ratio=6:attack=3:release=80:makeup=14,asplit=3[s0][s1][s2]")
for i,(a,c,at) in enumerate(V):
    fc.append(f"[s{i}]atrim=start={a}:end={c},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={c-a-0.1:.3f}:d=0.1,volume=4.5,pan=stereo|c0=c0|c1=c0,adelay={int(at*1000)}|{int(at*1000)}[v{i}]")
fc.append("[g][mus][i1][i2][v0][v1][v2]amix=inputs=7:duration=first:normalize=0[mx]")
fc.append(f"[mx]volume='if(gt({duck},0),1.0,0.68)':eval=frame,alimiter=limit=0.97[a]")
H=b(35)
vf=(f"[0:v]crop=w='iw-40*between(t,{H},{H}+0.2)':h='ih-24*between(t,{H},{H}+0.2)':x='20*between(t,{H},{H}+0.2)+14*sin(t*90)*between(t,{H},{H}+0.2)':"
    f"y='12*between(t,{H},{H}+0.2)+9*cos(t*80)*between(t,{H},{H}+0.2)',scale=1920:1080,setsar=1,eq=brightness='0.55*between(t,{H},{H}+0.067)':eval=frame[v]")
open("/tmp/v2/mix.sh","w").write(f'''ffmpeg -nostdin -v error -y -i game.mp4 -i {N} -i /tmp/sb/s2952625718.wav -filter_complex "{vf};{';'.join(fc)}" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2 mixed.mp4\n''')
