"""vol.py [PATH OUT] : list GT2.VOL to analysis/vol.txt, or extract one path (gunzipped when .gz)"""
import struct,zlib,sys
f=open('disc/Gran Turismo 2 (Arcade Mode) (v1.1).bin','rb')
def sec(l,n):
    f.seek(l*2352);d=f.read(2352*n);return b''.join(d[i*2352+24:i*2352+2072] for i in range(n))
h=sec(473,600)
n1=(0xa800-0x14)//4;off=struct.unpack_from('<%dI'%n1,h,0x14);o1=[x&~2047 for x in off[:3]];t=h[0xa800:o1[1]]
L=[];pre={0:''};dirp=''
E=[t[i:i+32] for i in range(0,len(t)-31,32)]
par='';starts={};cur=0
for i,e in enumerate(E):
    if i in starts:par=starts[i]
    date,ix,fl=struct.unpack_from('<IHB',e);nm=e[7:].split(b'\0')[0].decode('latin1')
    if fl&1 and nm!='..':starts[ix]=par+nm+'/'
    elif nm!='..':L.append((par+nm,ix))
def ext(ix):
    p=off[ix]&~2047;sz=(off[ix+1]&~2047)-p-(off[ix]&2047);return p,sz
if __name__=='__main__':
    if len(sys.argv)<2:
        with open('analysis/vol.txt','w',encoding='utf8') as o:
            for n,ix in L:
                try:p,s=ext(ix)
                except IndexError:p=s=-1
                o.write('%-40s %4d %9x %d\n'%(n,ix,p,s))
        print(n1,len(E),len(L))
    else:
        ix=dict(L)[sys.argv[1]];p,s=ext(ix);d=sec(473+p//2048,(s+2047)//2048)[:s]
        if d[:2]==b'\x1f\x8b':d=zlib.decompressobj(31).decompress(d)
        open(sys.argv[2],'wb').write(d);print(len(d))
