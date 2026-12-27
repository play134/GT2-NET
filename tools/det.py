"""det.py INST NAME FRAMES MAXDELAY SEED [STATE] : one scripted 2P run -> analysis/det_NAME.pkl"""
import importlib.util as u,struct,sys,time,pickle,os
H=os.path.dirname(os.path.abspath(__file__))
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e)
e.INST=sys.argv[1];name=sys.argv[2];N,P,S=map(int,sys.argv[3:6]);st=sys.argv[6] if len(sys.argv)>6 else 'race2p'
e.cmd('reload');print(e.cmd('stateget '+st));e.cmd('patch');e.cmd('acts 4 8 1 2')
t=time.time();print(e.cmd('test %d %d %d 800a92a4:384 800a9428:5760'%(N,P,S)))
while time.time()-t<110:
    time.sleep(.5)
    if e.cmd('teststatus')=='%d/%d'%(N,N):break
else:print('timeout',e.cmd('teststatus'))
log=e.cmd('testdump',binary=True);ram=e.cmd('testram',binary=True);e.cmd('teststop')
r=[];o=0
while o<len(log):
    n,=struct.unpack_from('<I',log,o);r.append(log[o+4:o+4+n]);o+=4+n
pickle.dump((r,ram),open(H+'/../analysis/det_%s.pkl'%name,'wb'));print(name,len(r),'frames %.0fs'%(time.time()-t))
