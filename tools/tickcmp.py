"""tickcmp.py SECS : in a race, log both cars on every tick on both consoles while driving, and list the words that differ at the same tick"""
import sys,struct,time,os,threading
H=os.path.dirname(os.path.abspath(__file__));secs=sys.argv[1];sys.argv=['play'];exec(open(H+'/play.py').read().replace('__file__','H+"/play.py"'))
T=ST+17*4;N=0xb40*2
for i in 'AB':
    r=E[i].cmd('reload');assert r=='reloaded',r
    E[i].cmd('ticklog %08x %08x 800a9428 %d 800'%(SY('g2_pad1'),T,N))
tap('A','START',1) if 'paused' in os.environ.get('GT','') else None
if 'paused' in os.environ.get('GT',''):tap('A','CROSS',.5)
step('drive:'+secs);L={}
for i in 'AB':
    d=E[i].cmd('ticklog get',binary=True);E[i].cmd('ticklog off');L[i]={struct.unpack_from('<I',d,o)[0]:d[o+4:o+4+N] for o in range(0,len(d),N+4)}
com=sorted(set(L['A'])&set(L['B']));print('ticks comuns',len(com),com[0],com[-1]);D={}
for t in com:
    a,b=L['A'][t],L['B'][t]
    if a!=b:
        for o in range(0,N,4):
            q=o%0xb40
            if a[o:o+4]!=b[o:o+4] and not(q<4 or 0x804<=q<0x818 or 0xaa4<=q<0xb28):D.setdefault((o//0xb40,q),[]).append((t,)+struct.unpack('<ii',a[o:o+4]+b[o:o+4]))
for k,v in sorted(D.items()):print('carro%d +%x: %d ticks'%(k[0],k[1],len(v)),v[:4])
print('diferencas fora das excecoes:',len(D))
import pickle;pickle.dump(L,open(H+'/../analysis/tickcmp.pkl','wb'))
