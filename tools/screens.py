"""screens.py INST STEP... : like nav.py, but prints the ArcadeMenu state after each step"""
import importlib.util as u,struct,sys,time,os
H=os.path.dirname(os.path.abspath(__file__))
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e)
e.INST=sys.argv[1]
def st():
    d=e.read(0x801ff9f0,1024);g=lambda o:struct.unpack_from('<I',d,o)[0]
    n=struct.unpack_from('<b',d,528)[0];cur=g(464+4*n) if 0<=n<14 else 0
    w=struct.unpack('<8I',e.read(cur,32)) if cur>>24==0x80 else ()
    return 'depth %d stack %s cur %08x t530=%d f540=%d f544=%d busy=%d cb=%08x fns %s'%(n,['%08x'%g(464+4*i) for i in range(max(n,0)+1)],cur,struct.unpack_from('<h',d,530)[0],g(540),g(544),d[112],g(116),['%08x'%x for x in w])
for a in sys.argv[2:]:
    b,_,w=a.partition('@');b,_,p=b.partition(':')
    if b=='LOAD':e.cmd('stateget '+p);e.cmd('load')
    elif b!='WAIT':e.tap(p or '1',b,150)
    time.sleep(float(w or 1));print(a,st())
