"""t_one.py I STEP... : one console alone. BTN[*N][,S] port 1, 2:BTN[*N][,S] port 2, @NAME picture analysis/NAME_I.png, hold:BTN,SECS, gas:SECS (both ports, steering), wait:S, local (menu -> 2P -> Local), exit (race, replay or after-race menu -> ARCADE MODE)"""
import sys,time,os,random;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);I=sys.argv[1];A=sys.argv[2:];sys.argv=['x']
import play as P
e=P.E[I]
for a in A:
    if a[0]=='@':e.shot(H+'/../analysis/%s_%s.png'%(a[1:],I));continue
    c,_,s=a.partition(',');s=float(s or .8)
    if a.startswith('wait:'):time.sleep(float(a[5:]))
    elif a.startswith('until:'):P.until(I,(a[6:],),60)
    elif a=='exit':
        t=time.time()
        while P.scr(I)=='race' and time.time()-t<120:
            if e.cmd('shot',binary=True)[:3]==b'352':P.tap(I,'UP',1.2);P.tap(I,'CROSS',4)
            else:P.tap(I,'START',1.5);P.tap(I,'DOWN',1);P.tap(I,'CROSS',7)
        P.until(I,('main',));time.sleep(1)
    elif a=='local':
        P.until(I,('main',))
        while P.cursor(I)!=1:P.tap(I,'DOWN')
        P.tap(I,'CROSS',.3);P.until(I,('link',));time.sleep(1.2);P.choose(I,1);P.tap(I,'CROSS',.3);P.until(I,('2p',));time.sleep(1.2)
    elif a.startswith('gas:'):
        r=random.Random(I);t=time.time()
        for p in '12':e.pad(p,'CROSS',1)
        while time.time()-t<float(a[4:]):
            p=r.choice('12');b=r.choice(('LEFT','RIGHT'));e.pad(p,b,1);time.sleep(r.uniform(.05,.3));e.pad(p,b,0);time.sleep(r.uniform(.05,.3))
        for p in '12':e.pad(p,'CROSS',0)
    else:
        p='1'
        if c[:2]=='2:':p,c=c.split(':')
        b,_,n=c.partition('*')
        for _ in range(int(n or 1)):e.tap(p,b,90);time.sleep(s)
q=P.stat(I);print(I,P.scr(I),'width',e.cmd('shot',binary=True).split(b'\n',1)[0].decode(),{k:q[k] for k in('linked','tick','end','loads')})
