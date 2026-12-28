"""t_round.py : from a race or the after-race menu: Try Again, the last lap set on the grid of both consoles, gas to the flag and past the results, Exit, both at the ARCADE MODE menu (analysis/rd*.png)"""
import sys,struct,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.argv=['x']
import play as P
h=P.host();t0=time.time();CAR=0x800a9428;num=[0]
S=lambda:{i:(P.scr(i),)+tuple(P.stat(i)[k] for k in('linked','tick','checks','badcrc','end'))+struct.unpack('<2I',P.E[i].read(P.ST[i]+88,8)) for i in 'AB'}
w=lambda:{int(P.E[i].cmd('shot',binary=True).split(b' ',1)[0]) for i in 'AB'}
cur=lambda:P.E[h].read(0x8005ad82,1)[0]
def say(t):P.step('shot:rd%d'%num[0]);num[0]+=1;print('%5.1f %s'%(time.time()-t0,t),S(),flush=True)
def menu():                     # leave the race / replay, then the results
    for n in range(3):
        if w()=={352}:break
        P.tap(h,'START',1.5);P.tap(h,'DOWN',.8);P.tap(h,'CROSS',1);u=time.time()
        while w()!={352} and time.time()-u<12:time.sleep(.4)
    time.sleep(4)
def pick(k):
    for _ in range(12):
        if cur()==k:break
        P.tap(h,'DOWN',.8)
    assert cur()==k,cur()
    P.tap(h,'CROSS',1)
menu();pick(1);u=time.time()
while 352 in w() and time.time()-u<25:time.sleep(.3)
time.sleep(1);say('Try Again')
for i in 'AB':P.E[i].cmd('wbytes %08x 0200'%(CAR+1588));P.E[i].cmd('wbytes %08x 0200'%(CAR+0xb40+1588))
P.both(lambda i:P.E[i].pad('1','CROSS',1));u=time.time()
while time.time()-u<25 and P.E[h].read(CAR+1588,1)[0]+P.E[h].read(CAR+0xb40+1588,1)[0]<5:time.sleep(.3)
P.both(lambda i:P.E[i].pad('1','CROSS',0));time.sleep(3);say('flag');time.sleep(3)
menu();say('menu')
P.tap(h,'CROSS',4);say('Next')        # the results screen
pick(3);P.both(lambda i:P.until(i,('main',),25));time.sleep(1);say('main')
