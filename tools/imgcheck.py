"""imgcheck.py : cd_patched against disc: only sectors of SCUS_944.55 may differ; SYSTEM.CNF; EXE read back"""
import importlib.util as u,os
H=os.path.dirname(os.path.abspath(__file__));s=u.spec_from_file_location('i',H+'/../../DUKE-NET/tools/inject_exe.py');m=u.module_from_spec(s);s.loader.exec_module(m)
n='Gran Turismo 2 (Arcade Mode) (v1.1).bin';o=H+'/../disc/'+n;p=H+'/../cd_patched/'+n
rd=lambda f,l,z:b''.join((f.seek((l+i)*2352+24),f.read(2048))[1] for i in range((z+2047)//2048))[:z]
with open(o,'rb') as a,open(p,'rb') as b:
    print('tamanho igual',os.path.getsize(o)==os.path.getsize(p))
    l,z=m.find_file(b,'SCUS_944.55');print('EXE',l,z,'= build:',rd(b,l,z)==open(H+'/../build/gt2_net.exe','rb').read())
    print(rd(b,*m.find_file(b,'SYSTEM.CNF')))
    a.seek(0);b.seek(0);d=[];k=0
    while True:
        x=a.read(2352*4096);y=b.read(2352*4096)
        if not x:break
        if x!=y:d+=[k+i for i in range(len(x)//2352) if x[i*2352:i*2352+2352]!=y[i*2352:i*2352+2352]]
        k+=4096
    print('setores diferentes',len(d),'todos no EXE:',all(l<=q<l+(z+2047)//2048 for q in d))
    bad=0
    for q in d:b.seek(q*2352);r=b.read(2352);bad+=bytes(m.fix_mode2_form1(bytearray(r)))!=r
    print('EDC/ECC ruins',bad)
