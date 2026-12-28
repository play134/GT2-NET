"""t_again.py : in a race: Exit, Try Again; the new race runs on both consoles (analysis/again*.png)"""
import sys,struct,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.argv=['x']
import play as P
h=P.host();S=lambda:{i:(P.scr(i),)+tuple(P.stat(i)[k] for k in('linked','tick','checks','desync')) for i in 'AB'}
w=lambda:{i:int(P.E[i].cmd('shot',binary=True).split(b' ',1)[0]) for i in 'AB'}
clk=lambda i:struct.unpack('<i',P.E[i].read(0x800a9428+1588,4))[0]&0xffff
if w()[h]!=352:
    t=time.time()
    for n in range(3):          # the race, then maybe its replay
        P.tap(h,'START',1.5);P.step('shot:pause%d'%n);P.tap(h,'DOWN',.8);P.tap(h,'CROSS',1);u=time.time()
        while w()!={'A':352,'B':352} and time.time()-u<13:time.sleep(.4)
        if w()=={'A':352,'B':352}:break
    print('after-race menu %.0f s'%(time.time()-t),w(),flush=True);time.sleep(7)
P.step('shot:again0');P.tap(h,'DOWN',.9);P.step('shot:again1');P.tap(h,'CROSS',1);t=time.time()
while 352 in w().values() and time.time()-t<30:time.sleep(.4)
print('racing again after %.0f s'%(time.time()-t),w(),S(),flush=True);time.sleep(1.5);P.step('shot:again2')
