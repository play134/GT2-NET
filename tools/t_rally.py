"""t_rally.py : link, Rally; P1 the Rally Car, P2 the Escudo of the Home garage (the only car of the test save that rally takes), up to the race"""
import sys,time,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.argv=['x']
import play as P
if not P.stat('A')['linked']:P.step('main');P.step('pair')
time.sleep(2);h=P.host();g='B' if h=='A' else 'A';P.tap(h,'DOWN',1);P.tap(h,'CROSS',.5)
P.both(lambda i:P.until(i,('cars',)));time.sleep(1.5)
P.tap(h,'CROSS',3);P.tap(g,'DOWN',1);P.tap(g,'CROSS',2.5);P.tap(g,'DOWN',1);P.tap(g,'CROSS',2.5)
P.step('course');time.sleep(4);P.step('shot:rr0')
for i in 'AB':
    d=P.E[i].read(0x801d562c,0x200);print(i,'mode',d[10],'cars',[d[0x5c+208*k:0x5c+208*k+4].hex() for k in(0,1)])
