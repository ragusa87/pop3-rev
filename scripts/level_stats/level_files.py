import os,struct
L=os.environ.get("LEVELS",os.path.expanduser("~/.wine/drive_c/GOG Games/Populous 3/levels"))+"/"
def load(n):
    d=open(f"{L}levl20{n:02}.dat","rb").read();h=open(f"{L}levl20{n:02}.hdr","rb").read()
    H=struct.unpack("<16384H",d[:32768]);na=d[65536:81920]
    T=[]
    for i in range(2000):
        t=d[81987+55*i:81987+55*i+55]
        if t[1]: T.append((t[1],t[0],struct.unpack("b",t[2:3])[0],*struct.unpack("<HH",t[3:7]),t))
    nt=h[88]
    T=[t for t in T if t[2]<nt]
    return H,na,T,h,nt
if __name__=="__main__":
    for n in range(1,26):
        H,na,T,h,nt=load(n)
        ally=h[92]|1
        for tr in range(1,nt):
            c=[sum(1 for t in T if t[0]==1 and t[1]==k and t[2]==tr) for k in (2,3,4,5,6,7)]
            b=[sum(1 for t in T if t[0]==1 and t[1]==k and t[2]==0) for k in (2,3,4,5,6,7)]
            print(n,tr,h[88+tr],ally>>tr&1,*c,*b)
