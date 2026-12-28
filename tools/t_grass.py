"""t_grass.py : in a race, make the tyre sound routine of both consoles take tarmac for surface 1 (off the track), so car+b28 (its looping sound) plays; the physics never sees it. A reload of the race undoes it"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.argv=['x']
import play as P,struct
for i in 'AB':
    w=struct.unpack('<I',P.E[i].read(0x800149c4,4))[0];assert w&0xffff in(7,11) and w>>26==4,hex(w)
    print(i,hex(w),P.E[i].cmd('w32 800149c4 %08x'%(w&0xffff0000|11)))
