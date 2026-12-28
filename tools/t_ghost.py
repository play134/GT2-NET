"""t_ghost.py I : in the Time Trial's after-race menu (cursor kept): Try Again, lap 1 marked as done on the grid, over the line: a short lap, so the game keeps a ghost (801da170). Prints the ghost's header"""
import sys,struct,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);I=sys.argv[1];sys.argv=['x']
import play as P
e=P.E[I];C=0x800a9428+1588;lap=lambda:struct.unpack('<h',e.read(C,2))[0]
def show(t):
    g=e.read(0x801da170,512);print(I,t,'lap',lap(),'ghost laps',struct.unpack('<4h',g[:8]),'times',struct.unpack('<2I',g[0xd0:0xd8]),'stream',struct.unpack('<6H',g[0xf0:0xfc]),flush=True)
w=lambda:e.cmd('shot',binary=True)[:3]
P.tap(I,'CROSS',.2);t=time.time();log=[]
while w()==b'352' and time.time()-t<20:pass
e.pad('1','CROSS',1);t=time.time()
while time.time()-t<25:
    l=lap()
    if not log or log[-1]!=l:log.append(l)
    if l==0:e.cmd('wbytes %08x 0100'%C)
    if l>=2:break
time.sleep(4);e.pad('1','CROSS',0);print(I,'laps seen',log);show('after');e.shot(H+'/../analysis/gh_%s.png'%I)
