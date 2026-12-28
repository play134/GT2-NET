"""t_save.py [STEPS] : in the after-race menu: Save Replay, then one picture after each host button (default CROSS CROSS ...)"""
import sys,struct,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);B=sys.argv[1:];sys.argv=['x']
import play as P
h=P.host();S=lambda:{i:(P.scr(i),)+tuple(P.stat(i)[k] for k in('linked','tick','checks','desync','loads'))+struct.unpack('<2I',P.E[i].read(P.ST[i]+88,8)) for i in 'AB'}
w=lambda:{i:int(P.E[i].cmd('shot',binary=True).split(b' ',1)[0]) for i in 'AB'}
print('start (.., diffs, last)',S(),flush=True)
if w()[h]!=352:
    for n in range(3):
        P.tap(h,'START',1.5);P.tap(h,'DOWN',.8);P.tap(h,'CROSS',1);u=time.time()
        while w()!={'A':352,'B':352} and time.time()-u<13:time.sleep(.4)
        if w()=={'A':352,'B':352}:break
    time.sleep(7)
P.step('shot:sv0')
for n,b in enumerate(B,1):
    b,_,s=b.partition(',');P.tap(h,b,float(s or 1.2));P.step('shot:sv%d'%n);print(n,b,S(),flush=True)
