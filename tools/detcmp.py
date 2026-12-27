import pickle,sys,struct
o=[pickle.load(open('analysis/det_%s.pkl'%k,'rb')) for k in sys.argv[1:3]]
A,B=o[0][0],o[1][0];n=min(len(A),len(B));p=0
for nm,l in(('clock',4),('race',384),('car1',2880),('car2',2880)):
    f=next((i for i in range(n) if A[i][p:p+l]!=B[i][p:p+l]),None)
    d=sorted({k&~3 for i in range(n) for k in range(l) if A[i][p+k]!=B[i][p+k]}) if f is not None else []
    print(nm,'first diff',f,len(d),[hex(x) for x in d[:30]]);p+=l
print('last clock',[struct.unpack_from('<I',x[-1])[0]-struct.unpack_from('<I',x[0])[0] for x in(A,B)])
print('car1 changed bytes first->last frame',sum(a!=b for a,b in zip(A[0][388:3268],A[-1][388:3268])))
x,y=o[0][1],o[1][1];R=[]
for a in range(0,len(x),4):
    if x[a:a+4]!=y[a:a+4]:
        if R and a-R[-1][1]<64:R[-1][1]=a;R[-1][2]+=1
        else:R.append([a,a,1])
print('final RAM: %d words differ'%sum(r[2] for r in R),['%06x-%06x:%d'%tuple(r) for r in R][:60])
