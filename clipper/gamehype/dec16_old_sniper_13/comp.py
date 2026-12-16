import json,subprocess,os,re
S=open("/home/claude/w/b/compose.py").read()
S=S.replace('W+"/b"','W+"/v"').replace('M=json.load(open("mixargs.json")); fc=open("mix_fc.txt").read()','M=json.load(open("m.json"))')
S=re.sub(r'args=M\["args"\].*?"mix\.wav"\]\)\n','',S,flags=re.S)
S=re.sub(r'AAR=TOT-[^\n]*','AAR=TOT+9',S).replace("SNOWBALL'","13 DOWNS'").replace("FOR THE WIN","SNIPER MONTAGE").replace("fontsize=120","fontsize=104")
open("compose.py","w").write(S); exec(compile(S,"compose.py","exec"))
