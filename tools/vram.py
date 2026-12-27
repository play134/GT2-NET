"""vram.py [-i A] OUT.png|OUT.bin : VRAM (1024x512, 15 bit) of a running instance, taken from a save state"""
import importlib.util as u,struct,sys,zlib,os,gzip
H=os.path.dirname(os.path.abspath(__file__));I=sys.argv[sys.argv.index('-i')+1] if '-i' in sys.argv else 'A'
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e);e.INST=I
def vram():
    e.cmd('save');r=e.cmd('statesave vramtmp')
    p=[os.path.join(d,f) for d,_,fs in os.walk(H+'/../emulator') for f in fs if f=='vramtmp.state'][0];b=open(p,'rb').read();os.remove(p)
    for f in(gzip.decompress,zlib.decompress):
        try:b=f(b);break
        except Exception:pass
    # protobuf: field 5 (GPU) / field 3 (VRAM, 2 MB: twice the real one)
    def fields(p,end):
        def var(p):
            n=s=0
            while 1:
                c=b[p];p+=1;n|=(c&127)<<s;s+=7
                if c<128:return n,p
        while p<end:
            t,p=var(p);w=t&7;n=0
            if w==0:_,p=var(p)
            elif w==2:n,p=var(p)
            else:n={1:8,5:4}[w]
            yield t>>3,p,n
            p+=n
    g=next(x for x in fields(0,len(b)) if x[0]==5);k=next(x for x in fields(g[1],g[1]+g[2]) if x[0]==3 and x[2]>=1048576)
    return b[k[1]:k[1]+1048576]
if __name__=='__main__':
    v=vram();o=sys.argv[-1]
    if o.endswith('.bin'):open(o,'wb').write(v)
    else:
        w=struct.unpack('<524288H',v);rows=b''.join(b'\0'+b''.join(bytes(((x&31)<<3,(x>>5&31)<<3,(x>>10&31)<<3)) for x in w[y*1024:y*1024+1024]) for y in range(512))
        c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
        open(o,'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',1024,512,8,2,0,0,0))+c(b'IDAT',zlib.compress(rows))+c(b'IEND',b''))
