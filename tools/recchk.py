"""recchk.py [A=map B=map] : is the driver's code intact, and how full are the two replay recordings"""
import importlib.util as u,os,struct,re,sys
H=os.path.dirname(os.path.abspath(__file__));X=dict(a.split('=') for a in sys.argv[1:])
for n in 'AB':
    s=u.spec_from_file_location(n,H+'/emu.py');m=u.module_from_spec(s);s.loader.exec_module(m);m.INST=n
    v=X.get(n,'gt2_net');e=open(H+'/../build/%s.exe'%v,'rb').read();ta=struct.unpack_from('<I',e,0x18)[0]
    o=0x800+0x80034100-ta;t=open(H+'/../build/%s.map'%v,encoding='latin-1').read();L=int(re.search(r'([0-9A-F]{8})\s+__bss_org\s',t,re.I).group(1),16)-0x801da270
    r=m.read(0x801da270,L);bad=[i for i in range(0,L,4) if r[i:i+4]!=e[o+i:o+i+4]]
    W=lambda a:struct.unpack('<I',m.read(a,4))[0];h=lambda a:struct.unpack('<4H',m.read(a+12,8))
    p=[W(0x800a9428+0xb40*k+28-0) if 0 else W(0x800a9428+0xb40*k+28) for k in(0,1)]
    print(n,'driver',L,'bytes, diferentes',len(bad),'| x19',struct.unpack('<I',m.read(int(re.search(r'([0-9A-F]{8})\s+th_stats\s',t,re.I).group(1),16)+76,4))[0],'| buffers',[hex(x) for x in p],'cheio/pos/tam/max',[h(x) for x in p if x>>24==0x80])
