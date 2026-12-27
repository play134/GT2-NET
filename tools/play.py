"""play.py STEP... : drive both linked consoles in one process, checking the screen before each step
  main           back to / wait for the ARCADE MODE menu        pair          both enter 2 PLAYER BATTLE, wait for the link
  cars:R,Q       the host takes row R of Home, the guest row Q       course[:N]    pick the course (N times RIGHT) and wait for the race
  drive:SECS     both hold accelerate (steering now and then)   tap:I,BTN[,S] one button
  leave[:I]      I (default host) leaves the race or replay to the ARCADE MODE menu      wait:S
  enter:I        only I enters 2 PLAYER BATTLE and waits   quick:N[,S] on the course screen: N times RIGHT, CROSS, S seconds apart, then compare the course
  shot:NAME      analysis/NAME.png, side by side                stat          link counters"""
import importlib.util as u,struct,sys,time,os,threading,random,re
H=os.path.dirname(os.path.abspath(__file__))
def mod(n):
    s=u.spec_from_file_location(n,H+'/emu.py');m=u.module_from_spec(s);s.loader.exec_module(m);m.INST=n;return m
E={i:mod(i) for i in 'AB'}
SY=lambda n,i:int(re.search(r'([0-9A-Fa-f]{8})\s+'+n+r'\s',open(os.environ.get('MAP'+i,H+'/../patch/gt2.map'),encoding='latin-1').read()).group(1),16)   # MAPA / MAPB: map of a test build
ST={i:SY('th_stats',i) for i in 'AB'};NAMES="irq ok badcrc sent retx lineerr drops sess stalls checks desync end endtick resets msgs role linked tick loads".split()
def stat(i):return dict(zip(NAMES,struct.unpack('<19I',E[i].read(ST[i],76))))
def scr(i):
    if E[i].read(0x800141d4,4)!=bytes.fromhex('1c0242ae'):return 'race' if E[i].read(0x80015b64,4)==bytes.fromhex('d0ffbd27') else '?'
    d=E[i].read(0x801ff9f0,560);n=d[528]
    if d[530]|d[531] or n>10:return 'moving'
    return {0x8005229c:'main',0x80052344:'2p',0x8005253c:'cars',0x80054010:'link'}.get(struct.unpack_from('<I',d,464+4*n)[0],'%08x'%struct.unpack_from('<I',d,464+4*n)[0])
def both(f):
    er=[]
    def g(i):
        try:f(i)
        except Exception as x:er.append((i,x))
    t=[threading.Thread(target=g,args=(i,)) for i in 'AB'];[x.start() for x in t];[x.join() for x in t]
    if er:raise SystemExit('erro: %r'%er)
def tap(i,b,w=.5):E[i].tap('1',b,90);time.sleep(w)
def until(i,s,to=25):
    t=time.time()
    while time.time()-t<to:
        if scr(i) in s:return
        time.sleep(.2)
    raise RuntimeError('%s: esperava %s, esta em %s %r'%(i,s,scr(i),stat(i)))
def cursor(i):return E[i].read(0x801ff860,1)[0]
def choose(i,k):       # Link 2 Players (0) / Local (1): the screen opens on the last choice
    if E[i].read(struct.unpack('<I',E[i].read(0x8005400c,4))[0]+20,1)[0]!=k:tap(i,'DOWN',.8)
def host():return 'A' if stat('A')['role']==1 else 'B'
def step(a):
    c,_,v=a.partition(':');v=v.split(',') if v else []
    if c=='main':both(lambda i:until(i,('main',)))
    elif c=='pair':
        def f(i):
            until(i,('main',))
            for _ in range(8):
                if cursor(i)==1:break
                tap(i,'DOWN')
            else:raise RuntimeError('cursor %d'%cursor(i))
            tap(i,'CROSS',.3);until(i,('link',));time.sleep(1.2);choose(i,0);tap(i,'CROSS',.3);t=time.time()      # Link 2 Players
            while not stat(i)['linked'] and time.time()-t<20:time.sleep(.3)
            if not stat(i)['linked']:raise RuntimeError('sem link %r'%stat(i))
        both(f)
    elif c=='cars':
        h=host();time.sleep(.5);tap(h,'CROSS',.5);both(lambda i:until(i,('cars',)));time.sleep(1.5)
        def f(i):
            for _ in range(3 if i==h else 4):tap(i,'DOWN')
            tap(i,'CROSS',1.5)
            for _ in range(int(v[0 if i==h else 1])):tap(i,'DOWN')
        both(f)
    elif c=='enter':
        until(v[0],('main',))
        while cursor(v[0])!=1:tap(v[0],'DOWN')
        tap(v[0],'CROSS',.3);until(v[0],('link',));time.sleep(1.2);choose(v[0],0);tap(v[0],'CROSS',.3)
    elif c=='local':        # both: 2 Player Battle -> Local -> road race
        def f(i):
            until(i,('main',))
            while cursor(i)!=1:tap(i,'DOWN')
            tap(i,'CROSS',.3);until(i,('link',));time.sleep(1.2);choose(i,1);tap(i,'CROSS',.3);until(i,('2p',));time.sleep(1.2)
        both(f)
    elif c=='until':both(lambda i:until(i,(v[0],),float(v[1]) if len(v)>1 else 25))
    elif c=='drop':         # drop:I  I leaves the session at once (its quitrx, +251 in S); the other one stops hearing its ticks. Both must reach the menu by themselves
        S0=SY('__bss_org',v[0]);print('  drop in',{i:scr(i) for i in 'AB'},flush=True);E[v[0]].cmd('wbytes %08x 01'%(S0+251));t=time.time();got={}
        while time.time()-t<50 and len(got)<2:
            for i in 'AB':
                if i not in got and scr(i)in('main','link') and not stat(i)['linked']:got[i]=round(time.time()-t,1)
            time.sleep(.2)
        time.sleep(1.5);print('DROP seconds to the menu',got,'garages back',{i:struct.unpack('<2I',E[i].read(SY('__bss_org',i)+240,8)) for i in 'AB'},'OK' if len(got)==2 else 'FAILED',flush=True)
        for i in 'AB':
            if scr(i)=='link':tap(i,'TRIANGLE',2)
    elif c=='moving':       # moving:TEXT  do both cars' states change (race running) or not (paused)?
        f=lambda:{i:E[i].read(0x800a9428,0x1680) for i in 'AB'}
        x=f();time.sleep(.6);y=f();print('  %-22s'%(v[0] if v else ''),{i:'running' if x[i]!=y[i] else 'STOPPED' for i in 'AB'},flush=True);return
    elif c=='port2':        # every button of port 2, on both consoles, linked
        def f(i):
            for b in('START','CROSS','TRIANGLE','CIRCLE','SQUARE','UP','DOWN','LEFT','RIGHT','SELECT'):E[i].tap('2',b,80);time.sleep(.12)
        both(f)
    elif c=='kill':         # stop instance I (as switching the console off) and time the other one's way back to the menu
        import subprocess
        o='B' if v[0]=='A' else 'A';subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',H+'/stop_emulator.ps1',v[0]],stdout=subprocess.DEVNULL)
        t=time.time();l=''
        while time.time()-t<60:
            n=scr(o)
            if n!=l:print('  %5.1f s %s'%(time.time()-t,n),flush=True);l=n
            if n=='main':break
            time.sleep(.15)
        time.sleep(1);q=stat(o);print('KILL',v[0],'->',o,scr(o),'linked',q['linked'],'end',q['end'],'menu answers',(lambda a:(tap(o,'DOWN',.8),cursor(o)!=a)[1])(cursor(o)),flush=True);sys.exit()
    elif c=='quick':
        for _ in range(8):
            if scr('A')=='80052590':break
            both(lambda i:tap(i,'CROSS',2.2))
        both(lambda i:until(i,('80052590',)));h=host();bad=0
        cur=lambda i:struct.unpack('<2h',E[i].read(0x800f3688,4))
        w=float(v[1]) if len(v)>1 else .3
        for k in range(int(v[0])):tap(h,'RIGHT',w);tap(h,'CROSS',w)
        time.sleep(1.5)
        print('course cursor',{i:(cur(i),scr(i)) for i in 'AB'},{i:stat(i)['desync'] for i in 'AB'},flush=True)
        t=time.time()
        while scr('A')!='race' and time.time()-t<60:tap(h,'CROSS',1.5)
        both(lambda i:until(i,('race',),40));time.sleep(3)
        n={i:E[i].read(0x801d564c,16).split(b'\0')[0].decode('latin-1') for i in 'AB'};print('COURSE',n,'EQUAL' if n['A']==n['B'] else 'DIFFERENT',flush=True)
    elif c=='course':
        for _ in range(3):both(lambda i:tap(i,'CROSS',2.2))
        for _ in range(int(v[0]) if v else 0):tap(host(),'RIGHT',1.5)
        t=time.time()
        while scr('A')!='race' and time.time()-t<40:
            tap(host(),'CROSS',1.5)
        both(lambda i:until(i,('race',),30))
    elif c=='drive':
        def f(i):
            r=random.Random(i);e=E[i];t=time.time()
            try:
                while time.time()-t<float(v[0]):
                    e.pad('1','CROSS',1);b=r.choice(('LEFT','RIGHT','SQUARE','R1'));e.pad('1',b,1);time.sleep(r.uniform(.05,.4));e.pad('1',b,0);time.sleep(r.uniform(.1,.8))
            finally:e.pad('1','CROSS',0)
        both(f)
    elif c=='tap':tap(v[0],v[1],float(v[2]) if len(v)>2 else .5)
    elif c=='leave':        # race or replay -> after-race menu (352 pixels wide) -> Exit -> ARCADE MODE menu
        h=v[0] if v else host();w=lambda:int(E[h].cmd('shot',binary=True).split(b' ',1)[0])
        if w()!=352:
            tap(h,'START',1.2);tap(h,'DOWN',.8);tap(h,'CROSS',1);t=time.time()
            while w()!=352 and time.time()-t<15:time.sleep(.4)
            time.sleep(7)
        for _ in range(3):tap(h,'DOWN',.8)
        tap(h,'CROSS',1);until(h,('main',),20)
    elif c=='wait':time.sleep(float(v[0]))
    elif c=='shot':
        both(lambda i:E[i].shot(H+'/../analysis/st_%s.png'%i));sys.argv=['',H+'/../analysis/%s.png'%v[0],H+'/../analysis/st_A.png',H+'/../analysis/st_B.png']
        exec(open(H+'/sheet.py').read(),{});return
    s={i:stat(i) for i in 'AB'}
    print('%-10s'%a,' | '.join('%s %s '%(i,scr(i))+' '.join('%s=%d'%(k,s[i][k]) for k in('linked','tick','checks','desync','end','badcrc','retx','stalls','loads')) for i in 'AB'),flush=True)
for a in sys.argv[1:]:step(a)
