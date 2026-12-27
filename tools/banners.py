"""banners.py : build/banners.bin (gt2_menu.c: 64 x 171 VRAM words) and build/banners.png, from the photos of the game's own
Road Race and Rally banners (analysis/vram_main.bin, tools/vram.py) and the texts of text.ps1"""
import os,struct,subprocess,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import png
R=lambda *p:os.path.join(H,'..',*p)
v=struct.unpack('<524288H',open(R('analysis','vram_main.bin'),'rb').read());d=open(R('analysis','extracted','ovl2.bin'),'rb').read()
def banner(n):                       # luminance 0..1
    t=d[0x3f774+12*n:][:12];vv,cl,pg=t[1],*struct.unpack('<HxxxxH',t[2:10]);P=v[(cl>>6)*1024+(cl&63)*16:][:16];px,py=(pg&15)*64,(pg>>4&1)*256
    L=lambda c:((c&31)*.3+(c>>5&31)*.59+(c>>10&31)*.11)/31
    return [[L(P[v[(py+vv+y)*1024+px+(x>>2)]>>((x&3)*4)&15]) for x in range(256)] for y in range(85)]
road,rally=banner(3),banner(4)
def lerp(r,x):i=min(int(x),254);f=x-i;return r[i]*(1-f)+r[i+1]*f
# the texts are on the left: that part is the mirror image of the right one
A=[[lerp(r,138+(x-128)*117/127) if x>127 else lerp(r,138+(127-x)*117/127) for x in range(256)] for r in road]
B=[[r[x] if x>=68 else lerp(r,68+(67-x)) for x in range(256)] for r in rally]
tmp=R('build','text.bin');subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',os.path.join(H,'text.ps1'),'-Out',os.path.abspath(tmp)],check=True)
m=open(tmp,'rb').read();os.remove(tmp)
def make(bg,mask,tint):
    mx=max(max(r) for r in bg);N=11;P=[]
    for k in range(N):
        l=k/(N-1);P.append(tuple(min(1,l*(1.0 if l<.5 else 1)*t+max(0,l-.7)*1.2) for t in tint))
    P+=[(.93*g,)*3 for g in(.35,.55,.75,.9,1)]
    c=lambda x,y:mask[y*256+x]/255 if 0<=x<256 and 0<=y<85 else 0
    px=[]
    for y in range(85):
        r=[]
        for x in range(256):
            a=c(x,y);sh=max(c(x-2,y-2),c(x-1,y-1));l=bg[y][x]/mx*(1-sh)
            if a>.25:r.append(11+min(4,int(a*5)))
            else:r.append(min(N-1,int(l*(N-1)+.5)))
        px.append(r)
    w=[0x8000|int(b*31)<<10|int(g*31)<<5|int(r*31) for r,g,b in P];return px,w,P
X=[make(A,m[:21760],(.10,.85,.60)),make(B,m[21760:],(.80,.40,.95))]
o=b''.join(struct.pack('<64H',*[r[i]|r[i+1]<<4|r[i+2]<<8|r[i+3]<<12 for i in range(0,256,4)]) for px,_,_ in X for r in px)
o+=struct.pack('<32H',*X[0][1],*X[1][1])+bytes(64);assert len(o)==128*171;open(R('build','banners.bin'),'wb').write(o)
png.write(R('build','banners.png'),[[tuple(int(q*255) for q in P[i]) for i in r] for px,_,P in X for r in px])
