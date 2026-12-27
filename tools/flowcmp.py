import pickle,struct,os;T=os.environ.get('TAG','')
(A,ra),(B,rb)=[pickle.load(open('analysis/det_flow%s.pkl'%(T+k),'rb')) for k in 'AB'];n=min(len(A),len(B));p=0
for nm,l in(('clock',4),('config',1420),('derived',896),('race',384),('car1',2880),('car2',2880)):
    f=next((i for i in range(n) if A[i][p:p+l]!=B[i][p:p+l]),None)
    d=sorted({k&~3 for i in range(n) if A[i][p:p+l]!=B[i][p:p+l] for k in range(l) if A[i][p+k]!=B[i][p+k]}) if f is not None else []
    print('%-8s first diff %s'%(nm,f),len(d),[hex(x) for x in d[:24]]);p+=l
c=A[0][4:];print('modo',c[10],'carros',c[90],[c[92+208*i+144:][:28].split(b'\0')[0].decode() for i in range(c[90])])
print('vblanks',[struct.unpack_from('<I',x[-1])[0]-struct.unpack_from('<I',x[0])[0] for x in(A,B)])
o=4+1420+896+384+388-388;s=lambda r,k:struct.unpack_from('<i',r,4+1420+896+384+k)[0]
print('car1 +4a0/+688',[(s(A[i],0x688),s(B[i],0x688)) for i in(0,200,400,n-1)])
if ra and rb:
    d=[a for a in range(0xa92a0,0xaf200,4) if ra[a:a+4]!=rb[a:a+4]];print('RAM corrida/6 carros: %d palavras'%len(d),[hex(x) for x in d[:40]])
