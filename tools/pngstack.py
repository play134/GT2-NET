"""pngstack.py OUT IN... : pictures of play.py shot: one above the other, 720 x 240 of each"""
import zlib,struct,sys
def rd(p):
    d=open(p,'rb').read();o=8;z=b''
    while o<len(d):
        n,=struct.unpack_from('>I',d,o);t=d[o+4:o+8]
        if t==b'IHDR':w,h=struct.unpack_from('>II',d,o+8)
        if t==b'IDAT':z+=d[o+8:o+8+n]
        o+=12+n
    r=zlib.decompress(z);return w,h,[r[y*(w*3+1)+1:(y+1)*(w*3+1)] for y in range(h)]
R=[]
for p in sys.argv[2:]:
    w,h,x=rd(p);st=2 if h>300 else 1;R+=[(l+bytes(2160))[:2160] for l in x[::st][:240]]
c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(sys.argv[1],'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',720,len(R),8,2,0,0,0))+c(b'IDAT',zlib.compress(b''.join(b'\0'+l for l in R)))+c(b'IEND',b''))
