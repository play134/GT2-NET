"""t_ghostlook.py I NAME : from the ARCADE MODE menu, Time Trial: a ghost lap that stands for 4 s before it goes; Try Again backing away from it, pictures analysis/NAME_k_I.png"""
import sys,time,os,struct,subprocess;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);I,N=sys.argv[1:3];sys.argv=['x']
import play as P
e=P.E[I];one=lambda *a:subprocess.run([sys.executable,H+'/t_one.py',I,*a],check=True,stdout=subprocess.DEVNULL)
C=0x800a9428+1588;lap=lambda:struct.unpack('<h',e.read(C,2))[0];w=lambda:e.cmd('shot',binary=True)[:3]
def tap(b,s):P.tap(I,b,s)
P.until(I,('main',),60)
while P.cursor(I)!=0:tap('UP',.6)
one('CROSS,4',*(['DOWN']*2),'CROSS,4','CROSS,3','CROSS,3','CROSS,3','CROSS,3','CROSS,3','until:race','wait:8')
def out():                              # race -> replay -> results
    for _ in range(4):
        if w()==b'352':break
        tap('START',1.5);tap('DOWN',1);tap('CROSS',9)
    time.sleep(1)
out();tap('CROSS',5);tap('DOWN',1.2);one('@%s_menu'%N);tap('CROSS',.2)
while w()==b'352':pass
t=time.time()
while lap()!=0 and time.time()-t<20:pass
t=time.time()
while lap()<2 and time.time()-t<30:
    if lap()==0:e.cmd('wbytes %08x 0100'%C)
    if time.time()-t>4:e.pad('1','CROSS',1)
time.sleep(1);e.pad('1','CROSS',0);print(I,'lap',lap(),flush=True);out();one('@%s_name'%N)
tap('RIGHT',.8);tap('CROSS',.8);tap('START',1.5);tap('CROSS',6);tap('CROSS',5);tap('DOWN',1.2);one('@%s_again'%N);tap('CROSS',.2)
while w()==b'352':pass
t=time.time()
while lap()!=0 and time.time()-t<20:pass
e.pad('1','SQUARE',1)
for k in range(8):time.sleep(.5);e.shot(H+'/../analysis/%s_%d_%s.png'%(N,k,I))
e.pad('1','SQUARE',0)
