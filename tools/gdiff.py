"""gdiff.py INST : bytes of the Home garage that differ from the card (car, offset, card -> RAM)"""
import importlib.util as u,struct,os,sys
H=os.path.dirname(os.path.abspath(__file__));s=u.spec_from_file_location('e',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e);i=e.INST=sys.argv[1]
f=open(H+'/../analysis/save/'+('B/' if i=='B' else '')+'BASCUS-94455GAME','rb').read()[0x3e74:];r=e.read(0x801cd324,16424);n=struct.unpack_from('<I',f)[0]
print(i,'count',n,struct.unpack_from('<I',r)[0]);d=[k for k in range(4+164*n) if r[k]!=f[k]];print(len(d),[( (k-4)//164,hex((k-4)%164),f[k],r[k]) for k in d[:20]])
