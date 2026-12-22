import sys, json; sys.path.insert(0,'/home/claude/xbox-twitch-recorder/clipper'); sys.path.insert(0,".");import mc2 as M
G='/home/claude/w/g2v/G.mp4'
P=[ # first shot, last kill, label
 (358.2,363.15,'triple'),(373.3,374.75,'double'),(409.6,410.85,'double'),(477.4,479.35,'double'),
 (159.0,159.25,'collat'),(206.8,213.8,'triple'),(58.9,60.85,'triple')]
cuts=[]
for (f1,l1,_),(f2,l2,_) in zip(P,P[1:]):
    o,i,s=M.best_cut(G,l1+1.25,G,f2-1.0,end_win=(-0.45,1.6),start_win=(-2.3,0.75))
    cuts.append((o,i,s)); print(f"{l1:.2f} -> out {o:.2f} (+{o-l1:.2f}) | in {i:.2f} ({i-f2:+.2f}) score {s}",flush=True)
json.dump({"P":P,"cuts":cuts},open('cuts.json','w'))
