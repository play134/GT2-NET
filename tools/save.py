import sys,struct
d=open(sys.argv[1],'rb').read()
# procura regioes nao triviais e a lista de carros (164 bytes)
def runs():
    s=None
    for i in range(0,len(d),32):
        nz=any(b not in(0,255) for b in d[i:i+32])
        if nz and s is None:s=i
        if not nz and s is not None: print(f'{s:05x}-{i:05x}');s=None
    if s is not None: print(f'{s:05x}-end')
runs()
