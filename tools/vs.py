"""vs.py OUT IN1 IN2 : stack two sheets"""
import importlib.util as u,sys,os,struct,zlib
src=open(os.path.dirname(os.path.abspath(__file__))+'/sheet.py').read().split('ims=')[0];ns={};exec(src,ns);rd=ns['rd']
a=[rd(p) for p in sys.argv[2:]];w=a[0][0]//2;rows=[b'\0'+r[:w*3] for i in a for r in i[2]]
ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
open(sys.argv[1],'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,len(rows),8,2,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(rows)))+ch(b'IEND',b''))
