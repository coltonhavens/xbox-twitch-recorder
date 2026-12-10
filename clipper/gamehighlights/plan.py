import json, sys
sys.path.insert(0,"/tmp/g3b"); import matchcut
TS="/tmp/rep/full.ts"
C=[ # name, start, end, kills, labels, end_limit(after which he dies) or None, extra
 ("st",1003.81,1028.87,[1006.81,1011.86,1021.85,1024.67,1025.87],["ONE SHOT","KINGSLAYER","QUICK SCOPE","ROSE AGAIN","WALDO AGAIN"],None),
 ("s1",1037.75,1043.75,[1040.75],["ONE SHOT"],None),
 ("s2",1046.93,1052.93,[1049.93],["POINT BLANK"],None),
 ("db",1067.0,1073.4,[1070.0,1072.3],["ONE","DOUBLE!"],1073.4),
 ("d1",979.5,983.4,[982.5],["TRADE"],983.4),
 ("lu",1095.2,1101.2,[1098.2],["39-KILL LUNA"],None),
 ("d2",1162.98,1169.2,[1165.98],["QUICK SCOPE"],None),
 ("l2",1196.43,1201.6,[1199.43],["LUNA AGAIN"],1201.6),
 ("t1",1239.15,1245.66,[1242.15,1244.10],["ONE","TWO"],None)]
cuts=[]
for i in range(len(C)-1):
    X,Y=C[i],C[i+1]
    ew=(-0.5,0.0) if X[5] else (-0.5,0.5)
    co,ci,sc=matchcut.best_cut(TS,X[2],TS,Y[1],end_win=ew,start_win=(-0.5,0.5))
    cuts.append((X[0],Y[0],round(co,3),round(ci,3),round(sc,3)))
    print(f"{X[0]}->{Y[0]}: out {co:.2f} (was {X[2]:.2f})  in {ci:.2f} (was {Y[1]:.2f})  score {sc:.3f}")
json.dump({"C":C,"cuts":cuts},open("plan.json","w"))
