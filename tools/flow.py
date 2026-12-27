"""flow.py INST ROLE DELAY SEED FRAMES : from power-on to a 2P race with one car per garage, logging every step.
ROLE 1: P1 car in home garage, P2 car in guest. ROLE 2: the other way round (P1 picks Guest, P2 picks Home)."""
import importlib.util as u,struct,sys,time,pickle,os
H=os.path.dirname(os.path.abspath(__file__))
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e)
I,role,P,S,N=sys.argv[1],*map(int,sys.argv[2:6]);e.INST=I
SH=H+'/../analysis/flow_%s_%s.png'
def t(b,p=1,w=1.5,n=1):
    for _ in range(n):e.tap(str(p),b,150);time.sleep(w)
r=open(H+'/../analysis/race_garage.ram','rb').read()
def rec(i): # 164-byte garage record rebuilt from the 208-byte race entry
    c=r[0x1d5688+208*i:][:208];b=bytearray(c[8:140]);b[122]&=~0x40
    return c[0:8]+bytes(b)+c[0:4]+bytes(20)
print(e.cmd('stateget menu'+I));e.cmd('patch');e.cmd('load');time.sleep(2)
e.shot(SH%(I,1))
C=[x.split(':') for x in os.environ.get('CANARY','').split(',') if x]
for a,n in C:print(a,e.cmd('canary %s %s'%(a,n)))
own,peer=(0,1) if role==1 else (1,0)
for base,i in((0x801cd324,own),(0x801d134c,peer)):
    e.cmd('wbytes %x %s'%(base,(struct.pack('<I',1)+rec(i)).hex()))
t('DOWN',1,2);t('CROSS',1,5);t('CROSS',1,5)
t('DOWN',1,.6,3 if role==1 else 4);t('DOWN',2,.6,4 if role==1 else 3);e.shot(SH%(I,2))
t('CROSS',1,2);t('CROSS',2,2);t('CROSS',1,4);t('CROSS',2,4);e.shot(SH%(I,3))
e.cmd('reload');e.cmd('acts 4 8 1 2')
for f in os.environ.get('FORCE','').split(','):
    if f:print(e.cmd('force '+f.replace(':',' ')))
print(e.cmd('test %d %d %d fresh 801d562c:1420 801de68a:896 800a92a4:384 800a9428:5760'%(N,P,S)))
t0=time.time();k=0
while time.time()-t0<100:
    st=e.cmd('teststatus')
    if st=='%d/%d'%(N,N):break
    if st.isascii() and st.startswith('0/') and k<14:t('CROSS',1+k%2,1.5);k+=1
    time.sleep(.3)
print(I,st,'taps',k);e.shot(SH%(I,4))
for a,n in C:print(a,n,e.cmd('canarychk %s %s'%(a,n)))
log=e.cmd('testdump',binary=True);ram=e.cmd('testram',binary=True) if st=='%d/%d'%(N,N) else b'';e.cmd('teststop')
R=[];o=0
while o<len(log):
    n,=struct.unpack_from('<I',log,o);R.append(log[o+4:o+4+n]);o+=4+n
pickle.dump((R,ram),open(H+'/../analysis/det_flow%s.pkl'%(os.environ.get('TAG','')+I),'wb'))
