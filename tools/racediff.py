"""racediff.py RAMA RAMB : both consoles paused in the same race: which car/config words differ"""
import sys,struct
a,b=(open(p,'rb').read() for p in sys.argv[1:3])
f=lambda x:struct.unpack('<i',x)[0]
def reg(nm,base,n,skip=()):
    d=[o for o in range(0,n,4) if a[base+o:base+o+4]!=b[base+o:base+o+4] and not any(l<=o<h for l,h in skip)]
    print(nm,len(d),[(hex(o),f(a[base+o:base+o+4]),f(b[base+o:base+o+4])) for o in d[:24]])
for k in (0,1):reg('carro%d'%k,0xa9428+0xb40*k,0xb40,((0,4),(0x804,0x818),(0xaa4,0xb28)))
reg('config',0x1d562c,1420);reg('derivados',0x1de68a&~3,900);reg('pads',0xa92c8,0x160)
