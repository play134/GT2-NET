"""mkcard.py SAVE CARD : builds a fresh 128 KB raw memory card holding one raw save (header block 'SC')"""
import sys,os,struct
s=open(sys.argv[1],'rb').read();assert s[:2]==b'SC' and len(s)%8192==0;n=len(s)//8192;assert n==s[3]<=15
name=os.path.basename(sys.argv[1]).encode()
def fr(b):
    b=b.ljust(127,b'\0');x=0
    for c in b:x^=c
    return b+bytes([x])
c=fr(b'MC')
for i in range(15):
    if i<n:
        st=0x51 if i==0 else (0x53 if i==n-1 else 0x52)
        c+=fr(struct.pack('<IIH',st,len(s) if i==0 else 0,0xffff if i==n-1 else i+1)+(name if i==0 else b''))
    else:c+=fr(struct.pack('<IIH',0xa0,0,0xffff))
for i in range(20):c+=fr(b'\xff\xff\xff\xff\0\0\0\0\xff\xff')
c=c.ljust(8064,b'\0')+fr(b'MC');assert len(c)==8192
c+=s;open(sys.argv[2],'wb').write(c.ljust(131072,b'\0'));print(len(c),n,name)
