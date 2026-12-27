"""menustate.py INST : boot to the ARCADE MODE menu and save state menu<INST>"""
import importlib.util as u,sys,time,os
H=os.path.dirname(os.path.abspath(__file__));s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e)
I=e.INST=sys.argv[1];ov2=open(H+'/../analysis/extracted/ovl2.bin','rb').read()[0x4000:0x4020];ov1=open(H+'/../analysis/extracted/ovl1.bin','rb').read()[0x4000:0x4020]
def lit():
    h,d=e.cmd('shot',binary=True).split(b'\n',1);w=int(h.split()[0]);
    return w==352 and d[2*(60*352+176)+1]|d[2*(150*352+100)+1]|d[2*(330*352+176)+1]>8   # title/panel pixels
n=0;t0=time.time()
while n<3 and time.time()-t0<80:
    m=e.read(0x80014000,32)
    if m==ov2:n=n+1 if lit() else 0
    else:n=0;e.tap('1','CROSS' if m==ov1 else 'START',150)
    time.sleep(1.5)
e.shot(H+'/../analysis/menu%s.png'%I);e.cmd('save');print(I,n,e.cmd('statesave menu'+I))
