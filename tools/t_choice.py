"""t_choice.py : one console in Link, the other in Local (no pairing); X does nothing while waiting, TRIANGLE leaves; then the one in Local comes to Link and they pair"""
import sys,time,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.argv=['x']
import play as P
S=lambda i:(P.scr(i),P.stat(i)['linked'])
def go(i,k):
    P.until(i,('main','link'))
    if P.scr(i)=='main':
        while P.cursor(i)!=1:P.tap(i,'DOWN')
        P.tap(i,'CROSS',.3);P.until(i,('link',));time.sleep(1.2)
    P.choose(i,k);P.tap(i,'CROSS',3)
go('A',0);go('B',1);print('A Link / B Local     ',S('A'),S('B'),flush=True)
for b in('CROSS','START','DOWN','CIRCLE'):P.tap('A',b,.7)
print('A after X etc.       ',S('A'),flush=True)
P.tap('A','TRIANGLE',3);print('A after TRIANGLE     ',S('A'),flush=True)
go('A',0);P.tap('B','TRIANGLE',3);print('B back               ',S('B'),flush=True)
go('B',0);time.sleep(2);print('both Link            ',S('A'),S('B'),flush=True)
