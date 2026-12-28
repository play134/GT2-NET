"""bot.py [-i A] : keep one instance waiting on 2 PLAYER BATTLE and play as the opponent of a remote player.
Unlinked: goes (back) to the 2 PLAYER BATTLE screen and waits there. Linked: takes a car of its own garage
(another one each race) and drives without knowing the track. It never presses anything in the pause and
after-race menus: those are the other player's. As host it also picks road race and the course."""
import importlib.util as u,struct,sys,time,os,random,re
H=os.path.dirname(os.path.abspath(__file__));I=sys.argv[sys.argv.index('-i')+1] if '-i' in sys.argv else 'A'
s=u.spec_from_file_location('emu',H+'/emu.py');e=u.module_from_spec(s);s.loader.exec_module(e);e.INST=I
ST=int(re.search(r'([0-9A-Fa-f]{8})\s+th_stats\s',open(H+'/../patch/gt2.map',encoding='latin-1').read()).group(1),16)
NAMES="irq ok badcrc sent retx lineerr drops sess stalls checks desync end endtick resets msgs role linked tick loads".split()
IN=lambda:e.read(0x8007d21c,4)!=bytes.fromhex('250c020c')      # the driver leaves memory outside the menus and linked races: its counters are the game's data then
stat=lambda:dict(zip(NAMES+['x19','rx','maxirq','diffs','lastdiff'],struct.unpack('<24I',e.read(ST,96) if IN() else bytes(96))))
S0=int(re.search(r'([0-9A-Fa-f]{8})\s+__bss_org\s',open(H+'/../patch/gt2.map',encoding='latin-1').read()).group(1),16)      # the driver's state (static S in gt2_link.c, first in .bss): +172 installed, +184 own id, +185 peer id
W=lambda a:struct.unpack('<I',e.read(a,4))[0]
log=lambda *m:print(time.strftime('%H:%M:%S'),*m,flush=True)
def scr():
    if e.read(0x800141d4,4)!=bytes.fromhex('1c0242ae'):
        if e.read(0x80015b64,4)==bytes.fromhex('d0ffbd27'):return 'race' if W(0x801f0a40)==0x800a92c8 else 'after'
        return 'title' if W(0x80011f0c)==0x0c020e3e else 'movie'
    d=e.read(0x801ff9f0,560);n=d[528]
    if d[530]|d[531] or n>10:return 'moving'
    p=struct.unpack_from('<I',d,464+4*n)[0];return {0x8005229c:'main',0x80052344:'2p',0x8005253c:'cars',0x80054010:'link'}.get(p,'%08x'%p)
def tap(b,w=.5):e.tap('1',b,120);time.sleep(w)
held=set()
def hold(*b):
    for x in held-set(b):e.pad('1',x,0)
    for x in set(b)-held:e.pad('1',x,1)
    held.clear();held.update(b)
last=None;fails=0;picked=-1;sess=-1;n2p=None;t_cars=0;car=random.randrange(9);rnd=random.Random();idle=0
while True:
    try:
        c=scr();q=stat();fails=0
        now=(c if c!='moving' else (last or ('menu',))[0],q['role'],q['linked'],q['sess'],q['end'],q['desync'],q['diffs'])
        if now!=last:log('%s role=%d linked=%d sessions=%d last_end=%d desync=%d diffs=%d'%now,'lastdiff=%d checks=%d badcrc=%d resets=%d'%(q['lastdiff'],q['checks'],q['badcrc'],q['resets']));last=now
        if c!='race':hold()
        if not q['linked'] and c in('main','link','2p'):       # highest boot id = guest: the other player is P1 and chooses the course
            d=e.read(S0,188)
            if d[172]==1 and d[184] and d[185]==0 and d[184]!=255:e.cmd('wbytes %08x ff'%(S0+184));log('boot id',d[184],'-> 255')
        if q['linked']:
            n2p=None
            if c=='2p':
                picked=-1
                if q['role']==1:tap('CROSS',1)
            elif c=='cars':
                key=(q['sess'],'cars')
                if picked!=key:
                    time.sleep(1.5)
                    for _ in range(3 if q['role']==1 else 4):tap('DOWN',.6)
                    tap('CROSS',1.8);n=W(0x801cd324 if q['role']==1 else 0x801d134c);car=(car+1)%max(n,1)
                    for _ in range(car):tap('DOWN',.5)
                    log('car',car+1,'of',n)
                    for _ in range(3):
                        if scr()=='cars':tap('CROSS',2.5)
                    picked=key;t_cars=time.time()
                elif time.time()-t_cars>6:tap('CROSS',1);t_cars=time.time()
            elif c=='race':
                picked=-1;hold('CROSS',*rnd.choice(((),(),('LEFT',),('RIGHT',))));time.sleep(rnd.uniform(.15,.6))
                if rnd.random()<.04:hold('TRIANGLE',rnd.choice(('LEFT','RIGHT')));time.sleep(1.2)
                continue
            elif c not in('after','moving','movie','title') and q['role']==1:tap('CROSS',2)       # course
        elif c=='2p':
            mark=(q['sess'],q['end'],q['endtick'],q['resets'])
            if n2p is None:n2p=mark
            elif n2p!=mark:n2p=None;log('back to the menu');tap('TRIANGLE',2)    # a session that fell stays local here
        elif c=='link':             # "Link 2 Players" / "Local"
            n2p=None
            if e.read(W(0x8005400c)+20,1)[0]:tap('UP',.8)
            else:tap('CROSS',2)
        elif c=='main':
            n2p=None
            k=e.read(0x801ff860,1)[0]
            if k==1:tap('CROSS',2)
            else:tap('DOWN' if k<1 else 'UP',.7)
        elif c=='title':tap('CROSS',1.2)
        elif c=='movie':tap('START',1.2)
        elif c=='race':tap('START',1.2);tap('DOWN',.8);tap('CROSS',8)
        elif c=='after':
            for _ in range(3):tap('DOWN',.8)
            tap('CROSS',6)
        elif c!='moving':tap('TRIANGLE',2)
        time.sleep(1)
    except Exception as x:
        fails+=1
        if fails>=10:log('emulator not answering:',x);break
        time.sleep(2)
