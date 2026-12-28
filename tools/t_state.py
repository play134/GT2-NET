"""t_state.py ROUNDS [voice] : in a race, both pads press everything but START; every 25 s compares both cars tick by tick and lists the words that differ, those the checksum skips apart. voice: B's next SPU voice (801efc20) keeps moving, as on a console with other sound timing"""
import sys,struct,time,os,threading,random,collections
H=os.path.dirname(os.path.abspath(__file__));R=int(sys.argv[1]);VOICE='voice' in sys.argv;sys.argv=['x'];sys.path.insert(0,H)
import play as P
N=0xb40*2;SKIP=lambda q:q<4 or 0x804<=q<0x818 or 0xaa4<=q<0xb3c
def drive(i,secs,seed):
    r=random.Random(seed+i);e=P.E[i];t=time.time();h=set()
    try:
        while time.time()-t<secs and P.scr(i)=='race':
            w=set()
            if r.random()<.85:w.add('CROSS')
            elif r.random()<.5:w.add('SQUARE')
            else:w.add('TRIANGLE')
            w|=set(r.choice(((),('LEFT',),('RIGHT',),('LEFT',),('RIGHT',))))
            if r.random()<.25:w.add(r.choice(('L1','R1','L2','R2','SELECT','CIRCLE','UP','DOWN')))
            for b in h-w:e.pad('1',b,0)
            for b in w-h:e.pad('1',b,1)
            if VOICE and i=='B':e.cmd('wbytes 801efc20 %02x'%r.randrange(24))
            h=w;time.sleep(r.uniform(.1,.6))
    finally:
        for b in h:e.pad('1',b,0)
q=lambda i:struct.unpack('<2I',P.E[i].read(P.ST[i]+88,8))
for k in range(R):
    if {P.scr(i) for i in 'AB'}!={'race'}:raise SystemExit('not in a race: %r'%{i:P.scr(i) for i in 'AB'})
    for i in 'AB':
        if k==0:assert P.E[i].cmd('reload')=='reloaded'
        P.E[i].cmd('ticklog %08x %08x 800a9428 %d 800'%(P.SY('g2_pad1',i),P.ST[i]+68,N))
    P.both(lambda i:drive(i,25,'%d'%k));L={}
    for i in 'AB':
        d=P.E[i].cmd('ticklog get',binary=True);P.E[i].cmd('ticklog off');L[i]={struct.unpack_from('<I',d,o)[0]:d[o+4:o+4+N] for o in range(0,len(d),N+4)}
    com=sorted(set(L['A'])&set(L['B']));D=collections.defaultdict(list)
    for t in com:
        a,b=L['A'][t],L['B'][t]
        if a!=b:
            for o in range(0,N,4):
                if a[o:o+4]!=b[o:o+4]:D[o//0xb40,o%0xb40].append((t,a[o:o+4].hex(),b[o:o+4].hex()))
    print('round',k,'ticks',len(com),com[:1],com[-1:],'diffs/last',{i:q(i) for i in 'AB'},{i:P.scr(i) for i in 'AB'},flush=True)
    for i in 'AB':print('   voices',i,{'car%d +%x'%(c,o):dict(collections.Counter(struct.unpack_from('b',L[i][t],c*0xb40+o)[0] for t in com).most_common(4)) for c in(0,1) for o in(0xb1c,0xb24,0xb2c,0xb34)},flush=True)
    for (c,o),v in sorted(D.items()):
        if not SKIP(o):print('   CAR%d +%x %d ticks'%(c,o,len(v)),v[:3],v[-1],flush=True)
    print('   skipped ones that differ:',sorted({'%x'%o for c,o in D if SKIP(o)}),flush=True)
