"""t_finish.py : in a race: pause, give both cars their last lap (car+634 = the lap it is in, on both consoles), go on; follows the end of the race and takes pictures analysis/fin*.png"""
import sys,struct,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);SECS=float((sys.argv+['60'])[1]);sys.argv=['x']
import play as P
h=P.host();CAR=lambda k:0x800a9428+0xb40*k
S=lambda:{i:(P.scr(i),)+tuple(P.stat(i)[k] for k in('linked','tick','checks','desync')) for i in 'AB'}
mv=lambda:P.E['A'].read(CAR(0),0x1680)
a=mv();time.sleep(.3)
if a!=mv():P.tap(h,'START',1.5)
a=mv();time.sleep(.3);assert a==mv(),'not paused'
n=P.E['A'].read(0x801d563b,1)[0]
for k in(0,1):
    for i in 'AB':P.E[i].cmd('wbytes %08x %02x00'%(CAR(k)+1588,n))
P.tap(h,'CROSS',1);t=time.time();P.both(lambda i:P.E[i].pad('1','CROSS',1))
try:
    q=0;o=None                  # gas only: the walls of an oval lead the cars round; [SECS]
    while time.time()-t<SECS:
        time.sleep(1);r={i:[struct.unpack_from('<h',P.E[i].read(CAR(k)+1588,2))[0] for k in(0,1)]+[P.E[i].read(CAR(k)+1977,1)[0] for k in(0,1)] for i in 'AB'}
        for i in 'AB':P.E[i].pad('1','CROSS',int((time.time()-t)%4>.6))
        if r!=o:
            o=r;print('%5.1f'%(time.time()-t),S(),r,flush=True);P.sys.argv=[];P.step('shot:fin%d'%q);q+=1
finally:P.both(lambda i:P.E[i].pad('1','CROSS',0))
