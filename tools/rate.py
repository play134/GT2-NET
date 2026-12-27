"""rate.py : lockstep ticks per second and per 60 vblanks on both consoles, over 10 s"""
import sys,struct,time
sys.argv=['play'];import os;H=os.path.dirname(os.path.abspath(__file__));exec(open(H+'/play.py').read().replace('__file__','H+"/play.py"'))
r=lambda i:(struct.unpack('<I',E[i].read(0x801f0440,4))[0],stat(i),time.time())
a={i:r(i) for i in 'AB'};time.sleep(10);b={i:r(i) for i in 'AB'}
for i in 'AB':
    dt=b[i][2]-a[i][2];v=b[i][0]-a[i][0];t=b[i][1]['tick']-a[i][1]['tick'];print(i,'%.1f ticks/s, %.1f vblanks/s, %.2f vblanks por tick, esperas %d'%(t/dt,v/dt,v/t,b[i][1]['stalls']-a[i][1]['stalls']))
