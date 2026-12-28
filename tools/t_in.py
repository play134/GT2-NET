"""t_in.py : is the driver in memory? (the hook at 8007d21c), per console"""
import sys,struct,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.argv=['x']
import play as P
for i in 'AB':
    w=struct.unpack('<I',P.E[i].read(0x8007d21c,4))[0];t=P.SY('g2_vsync',i);print(i,P.scr(i),'driver','IN' if w==0x0c000000|(t>>2&0x3ffffff) else 'out' if w==0x0c020c25 else hex(w),'I_MASK bit 8:',struct.unpack('<I',P.E[i].read(0x1f801074,4))[0]>>8&1)
