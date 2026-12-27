"""png.py : minimal PNG writer. rows = list of lists of (r,g,b)"""
import struct,zlib
def write(p,rows):
    c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',len(rows[0]),len(rows),8,2,0,0,0))+c(b'IDAT',zlib.compress(b''.join(b'\0'+bytes(v for q in r for v in q) for r in rows)))+c(b'IEND',b''))
