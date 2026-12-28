"""t_rumble.py [SECS] : both cars drive into things; the vibration written to pad 1 and 2 (+90 +92 +94) against each car's own (+1932 +1934 +1935). SCREEN 'local' with one console: python t_rumble.py SECS I"""
import sys,struct,time,os,threading,random;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);T=float(sys.argv[1]) if len(sys.argv)>1 else 20;I=sys.argv[2] if len(sys.argv)>2 else 'AB';sys.argv=['x']
import play as P
def f(i):
    e=P.E[i];n=[0,0];c=[0,0];ok=[0,0,0];t=time.time();r=random.Random(i);ports='12' if len(I)==1 else '1'
    for p in ports:e.pad(p,'CROSS',1)
    while time.time()-t<T:
        p=r.choice(ports);b=r.choice(('LEFT','RIGHT'));e.pad(p,b,1)
        for _ in range(6):
            d=e.read(0x800a92c8,0x160);k=e.read(0x800a9428,0x1680);pd=[struct.unpack_from('<3h',d,176*j+90) for j in(0,1)];cr=[struct.unpack_from('<h2B',k,0xb40*j+1932) for j in(0,1)];cr=[(x,y*16,z*16) for x,y,z in cr]
            for j in(0,1):n[j]+=any(pd[j]);c[j]+=any(cr[j])
            if cr[0]!=cr[1] and any(pd[0]):ok[0 if pd[0]==cr[0] else 1 if pd[0]==cr[1] else 2]+=1
        e.pad(p,b,0)
    for p in ports:e.pad(p,'CROSS',0)
    print(i,'role',P.stat(i)['role'],'samples with vibration: pad1',n[0],'pad2',n[1],'| cars',c,'| pad 1 equals car1/car2/other',ok,flush=True)
t=[threading.Thread(target=f,args=(i,)) for i in I];[x.start() for x in t];[x.join() for x in t]
