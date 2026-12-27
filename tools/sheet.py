"""sheet.py OUT.png IN.png... : 4-per-row contact sheet of emu.py screenshots"""
import struct,zlib,sys
def rd(p):
    b=open(p,'rb').read();o=8;d=b''
    while o<len(b):
        n,=struct.unpack('>I',b[o:o+4]);t=b[o+4:o+8]
        if t==b'IHDR':w,h=struct.unpack('>II',b[o+8:o+16])
        if t==b'IDAT':d+=b[o+8:o+8+n]
        o+=12+n
    r=zlib.decompress(d);return w,h,[r[i*(w*3+1)+1:(i+1)*(w*3+1)] for i in range(h)]
ims=[rd(f) for f in sys.argv[2:]];rows=[]
W=max(i[0] for i in ims);H=max(i[1] for i in ims)
for k in range(0,len(ims),4):
    for y in range(H):
        rows.append(b'\0'+b''.join((im[2][y] if y<im[1] else b'').ljust(W*3,b'\0') for im in ims[k:k+4]).ljust(W*12,b'\0'))
def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(sys.argv[1],'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W*4,len(rows),8,2,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(rows)))+ch(b'IEND',b''))
