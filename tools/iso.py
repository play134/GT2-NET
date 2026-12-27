"""iso.py BIN OUTDIR : list a MODE2/2352 image and extract everything except GT2.VOL/streams > 40 MB"""
import struct,sys,os
f=open(sys.argv[1],'rb');out=sys.argv[2]
def sec(l,n=1):
    f.seek(l*2352);d=f.read(2352*n);return b''.join(d[i*2352+24:i*2352+24+2048] for i in range(n))
p=sec(16);root=struct.unpack_from('<I',p,156+2)[0],struct.unpack_from('<I',p,156+10)[0]
print(p[40:72])
def walk(l,s,pre):
    d=sec(l,(s+2047)//2048)
    for b in range(0,len(d),2048):
        o=b
        while o<b+2048 and d[o]:
            L=d[o];lb,=struct.unpack_from('<I',d,o+2);sz,=struct.unpack_from('<I',d,o+10);fl=d[o+25];nm=d[o+33:o+33+d[o+32]]
            if nm not in(b'\0',b'\1'):
                n=nm.decode('latin1').split(';')[0];n=os.path.basename(n);print('%8d %10d %s%s'%(lb,sz,pre,n))
                if fl&2:walk(lb,sz,pre+n+'/')
                elif sz<40<<20:open(os.path.join(out,n),'wb').write(sec(lb,(sz+2047)//2048)[:sz])
            o+=L
walk(*root,'')
