"""neg.py : flip one bit of a car on B only, in a race: the drivers must report a desync"""
import sys,struct,time,os
H=os.path.dirname(os.path.abspath(__file__));sys.argv=['play'];exec(open(H+'/play.py').read().replace('__file__','H+"/play.py"'))
print('antes',[(i,stat(i)['desync'],stat(i)['checks']) for i in 'AB'])
for o in (0x40,0x100,0x200,0x300):
    a=0x800a9428+o;w=struct.unpack('<I',E['B'].read(a,4))[0];E['B'].cmd('w32 %08x %08x'%(a,w^1));time.sleep(1.5)
    d=[stat(i)['desync'] for i in 'AB'];print('carro +%x bit 0 ->'%o,d,'tick',stat('B')['tick'])
    if all(d):break
