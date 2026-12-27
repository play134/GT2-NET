"""procram.py PID OUT : PS1 RAM of a frozen PCSX-Redux of this project, read from its process (read only)"""
import ctypes as C,sys
from ctypes import wintypes as W
k=C.WinDLL('kernel32',use_last_error=True);k.OpenProcess.restype=W.HANDLE
class M(C.Structure):_fields_=[('b',C.c_ulonglong),('ab',C.c_ulonglong),('ap',W.DWORD),('p',W.DWORD),('s',C.c_ulonglong),('st',W.DWORD),('pr',W.DWORD),('t',W.DWORD),('p2',W.DWORD)]
h=W.HANDLE(k.OpenProcess(0x410,False,int(sys.argv[1])));assert h.value,C.get_last_error()
def rd(a,n):
    b=C.create_string_buffer(n);g=C.c_size_t();k.ReadProcessMemory(h,C.c_ulonglong(a),b,C.c_size_t(n),C.byref(g));return b.raw[:g.value]
sig=open('build/gt2_net.exe','rb').read()[0x800:]
import struct
e=open('build/gt2_net.exe','rb').read();ta=struct.unpack_from('<I',e,0x18)[0]&0x1fffff;probe=0x838f8
want=e[0x800+probe-ta:][:64]
a=0;m=M()
while k.VirtualQueryEx(h,C.c_ulonglong(a),C.byref(m),C.c_size_t(C.sizeof(m))):
    if m.st==0x1000 and m.s>=0x200000 and not m.pr&0x101:
        for o in range(0,min(m.s,0x4000000)-0x1fffff,0x1000):
            if rd(m.b+o+probe,64)==want:
                d=rd(m.b+o,0x200000);open(sys.argv[2],'wb').write(d);print('ram at',hex(m.b+o),len(d));sys.exit()
    a=m.b+m.s
print('not found')
