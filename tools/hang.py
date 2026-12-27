"""hang.py : is each console still running? ticks, stalls, pc and the CD-reader sync, twice"""
import sys,time;sys.argv=['x'];exec(open('tools/play.py').read().replace("os.path.abspath(__file__)","os.path.abspath('tools/play.py')"))
for k in range(3):
    for i in 'AB':
        s=stat(i);print(i,scr(i),{x:s[x] for x in('linked','tick','stalls','desync','end','loads','msgs','sess')},'x19',struct.unpack('<I',E[i].read(ST[i]+76,4))[0],'ovl@15b64',E[i].read(0x80015b64,4).hex(),'47b7c',E[i].read(0x80047b7c,4).hex(),flush=True)
        try:print('  ',E[i].cmd('regs')[:200])
        except Exception as x:print('  regs?',x)
    time.sleep(1.5)
