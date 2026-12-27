"""flowsave.py INST ROLE DELAY SEED FRAMES CAR1 CAR2 : 2P race with cars of the real save (state card<INST>, both garages loaded by the game).
ROLE 1: P1 from Home, P2 from Guest. ROLE 2: P1 from Guest, P2 from Home. CARn = index in the garage list."""
import importlib.util as u,struct,sys,time,pickle,os
H=os.path.dirname(os.path.abspath(__file__))
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e)
I=sys.argv[1];role,P,S,N,c1,c2=map(int,sys.argv[2:8]);e.INST=I;TAG=os.environ.get('TAG','s')
SH=H+'/../analysis/flow%s_%s_%%d.png'%(TAG,I)
def t(b,p=1,w=.6,n=1):
    for _ in range(n):e.tap(str(p),b,150);time.sleep(w)
e.cmd('stateget card'+I);e.cmd('patch');e.cmd('load');time.sleep(2)
t('UP',1,.8,2);t('CROSS',1,5);t('CROSS',1,5)
t('DOWN',1,.6,3 if role==1 else 4);t('DOWN',2,.6,4 if role==1 else 3)
t('CROSS',1,2);t('CROSS',2,3);t('DOWN',1,.6,c1);t('DOWN',2,.6,c2);e.shot(SH%1)
t('CROSS',1,3);t('CROSS',2,3);e.shot(SH%2)
e.cmd('reload');e.cmd('acts 4 8 1 2')
e.cmd('test %d %d %d fresh 801d562c:1420 801de68a:896 800a92a4:384 800a9428:5760'%(N,P,S))
t0=time.time();k=0
while time.time()-t0<110:
    st=e.cmd('teststatus')
    if st=='%d/%d'%(N,N):break
    if st.startswith('0/') and k<14:t('CROSS',1+k%2,1.5);k+=1
    time.sleep(.3)
print(I,st,'taps',k);e.shot(SH%3)
log=e.cmd('testdump',binary=True);ram=e.cmd('testram',binary=True) if st=='%d/%d'%(N,N) else b'';e.cmd('teststop')
R=[];o=0
while o<len(log):
    n,=struct.unpack_from('<I',log,o);R.append(log[o+4:o+4+n]);o+=4+n
pickle.dump((R,ram),open(H+'/../analysis/det_flow%s.pkl'%(TAG+I),'wb'))
