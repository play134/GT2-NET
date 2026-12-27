"""crs.py : course lists of both consoles: counts 800f36fc.., availability (+28) of the course tables"""
import importlib.util as u,os,struct
H=os.path.dirname(os.path.abspath(__file__));M={}
for n in 'AB':
    s=u.spec_from_file_location(n,H+'/emu.py');m=u.module_from_spec(s);s.loader.exec_module(m);m.INST=n;M[n]=m
    print(n,'counts',struct.unpack('<8h',m.read(0x800f36fc,16)),'cursor',struct.unpack('<2h',m.read(0x800f3688,4)),'flags',m.read(0x801c96b0+184,48).hex())
a,b=(M[n].read(0x8005098c,0x1200) for n in 'AB')
print('course tables differ at',[hex(0x8005098c+i) for i in range(len(a)) if a[i]!=b[i]][:40])
