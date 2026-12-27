"""own.py : does each console hold its own Home garage and options again? compares with its memory card"""
import importlib.util as u,struct,os
H=os.path.dirname(os.path.abspath(__file__))
for i,p in(('A','analysis/save/BASCUS-94455GAME'),('B','analysis/save/B/BASCUS-94455GAME')):
    s=u.spec_from_file_location('e',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e);e.INST=i
    f=open(H+'/../'+p,'rb').read();n=struct.unpack_from('<I',f,0x3e74)[0];l=4+164*n
    o=e.read(0x801c96b0,536);d=[k for k in range(536) if o[k]!=f[0x200+k]]
    print(i,'Home %d carros, igual ao cartao: %s; opcoes: %d bytes diferentes %s'%(n,e.read(0x801cd324,l)==f[0x3e74:0x3e74+l],len(d),d[:12]))
