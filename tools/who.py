"""who.py ADDR : who reads and writes that word during a race (host console, 6 s each while driving)"""
import sys,os,time,threading
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1];sys.argv=['play'];exec(open(H+'/play.py').read().replace('__file__','H+"/play.py"'))
for k in('Read','Write'):
    print(k,E['A'].cmd('watch %s %s 4'%(k,A)));step('drive:6')
    import collections;[print(' ',n,l) for l,n in collections.Counter(x[:17] for x in E['A'].cmd('hits').split('\n')).most_common(12)]
print(E['A'].cmd('watch off'))
