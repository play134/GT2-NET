"""dump.py EXE OUT : full annotated listing (lui pairs + gp) for grepping. gp read from crt0."""
import importlib.util,sys
s=importlib.util.spec_from_file_location("md",r"Z:\Claude\DUKE-NET\tools\mipsdis.py");md=importlib.util.module_from_spec(s);s.loader.exec_module(md)
e=md.Exe(sys.argv[1]);W=dict(e.words());pc=e.pc0
hi={};gp=0
for a in (range(pc,pc+0xc0,4) if pc in W else ()):
    w=W[a];o=w>>26;rs=w>>21&31;rt=w>>16&31;i=w&0xffff
    if o==15:hi[rt]=i<<16
    if o in(9,13) and rs in hi:
        hi[rt]=(hi[rs]+(md.s16(i) if o==9 else i))&0xffffffff
        if rt==28:gp=hi[rt]
print(sys.argv[1],"base %x end %x pc %x gp %x"%(e.base,e.end,pc,gp))
def cs(v):
    if e.base<=v<e.end:
        o=v-e.base;b=e.data[o:o+40].split(b"\0")[0]
        if len(b)>3 and all(32<=c<127 or c==10 for c in b):return repr(b.decode())
    return ""
R={}
with open(sys.argv[2],"w") as f:
    for a,w in W.items():
        o=w>>26;rs=w>>21&31;rt=w>>16&31;i=w&0xffff;n=""
        v=None
        if o==15:R[rt]=(i<<16,a)
        elif o in(9,13) or 0x20<=o<=0x2e or o in(0x32,0x3a):
            if rs==28 and gp:v=(gp+md.s16(i))&0xffffffff
            elif rs in R and a-R[rs][1]<80:v=(R[rs][0]+(i if o==13 else md.s16(i)))&0xffffffff
            if v is not None:n="[%08x] %s"%(v,cs(v) if o in(9,13) else "")
            if o<0x28 or o>0x2e:R.pop(rt,None)
            if o==9 and v is not None and rs!=28:pass
        elif o==0:R.pop(w>>11&31,None) if (w>>11&31) else None
        f.write("%08x %08x %-36s %s\n"%(a,w,md.dis(a,w),n))
        if w==0x03e00008:R.clear()
