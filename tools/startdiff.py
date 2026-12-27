"""startdiff.py : both on the ARCADE MODE menu; pair and list what differs between the consoles at the first ticks (menu object, persistent data)"""
import sys,struct,os,time
H=os.path.dirname(os.path.abspath(__file__));sys.argv=['play'];exec(open(H+'/play.py').read().replace('__file__','H+"/play.py"'))
def back(i):
    for _ in range(12):
        if scr(i)=='main' and not stat(i)['linked']:return
        tap(i,'TRIANGLE',1.6)
both(back);T=ST+17*4;out={}
R=((0x801ff9f0,0x610),(0x8004fb00,0x2900),(0x800f3000,0x900))
for i in 'AB':E[i].cmd('reload')
from threading import Thread
# one breakpoint per run of the menu loop: whole RAM window 8004f800.. is too big per tick, so keep only 3 ticks
for i in 'AB':E[i].cmd('ticklog %08x %08x 80040000 %d 3'%(SY('tick'),T,0x1c0000-0)) if 0 else E[i].cmd('ticklog %08x %08x 80040000 1835008 2'%(TICK:=int(os.environ['TICK'],16),T))
step('pair');L={}
for i in 'AB':
    d=E[i].cmd('ticklog get',binary=True);E[i].cmd('ticklog off');n=1835008+4;L[i]=[(struct.unpack_from('<I',d,o)[0],d[o+4:o+n]) for o in range(0,len(d),n)]
print([(i,[t for t,_ in L[i]]) for i in L])
a,b=L['A'][0][1],L['B'][0][1]
for base,n in R:
    d=[o for o in range(base,base+n,4) if a[o-0x80040000:o-0x80040000+4]!=b[o-0x80040000:o-0x80040000+4]]
    print('%08x'%base,len(d),['%08x:%s/%s'%(o,a[o-0x80040000:o-0x80040000+4].hex(),b[o-0x80040000:o-0x80040000+4].hex()) for o in d[:60]])
