import json,heapq,math
from collections import deque
from level_files import load
N=128
def ix(x,z): return (z%N)*N+(x%N)
NB4=((1,0),(-1,0),(0,1),(0,-1));NB8=NB4+((1,1),(1,-1),(-1,1),(-1,-1))
def quarters(A,B,C,D,limit):
    """How many of a cell's 4 quarters have a spread within limit (rev/people.md "Walkable slope")."""
    c=(A,B,C,D);av=sum(c)>>2;m=max(abs(v-av) for v in c)
    tri=((A,B,C),(B,C,D)) if abs(A-av)==m or abs(D-av)==m else ((A,B,D),(A,C,D))
    return sum(max(t)-min(t)<=limit for t in tri)+2*(max(c)-min(c)<=limit)
def geo(n):
    H,na,T,h,nt=load(n); r={"lv":n,"tribes":nt}
    land=[0]*(N*N);wet=[0]*(N*N);sp=[0]*(N*N);wq=[0]*(N*N);gq=[0]*(N*N)
    for z in range(N):
        for x in range(N):
            A,B,C,D=H[ix(x,z)],H[ix(x+1,z)],H[ix(x,z+1)],H[ix(x+1,z+1)];i=ix(x,z);c=(A,B,C,D)
            land[i]=all(c);wet[i]=not any(c);sp[i]=max(c)-min(c)
            wq[i]=0 if na[i] else quarters(*c,384);gq[i]=0 if na[i] else quarters(*c,210)
    L=[i for i in range(N*N) if land[i]];nl=len(L);r["land%"]=100*nl/N**2;r["water%"]=100*sum(wet)/N**2;r["shore%"]=100-r["land%"]-r["water%"]
    r["walk%"]=100*sum(wq[i] for i in L)/4/nl;r["gentle%"]=100*sum(gq[i] for i in L)/4/nl;r["steep%"]=100-r["walk%"]
    r["build%"]=100*sum(sp[i]<=160 and not na[i] and all(land[ix(i%N+a,i//N+b)] for a in(-1,0,1) for b in(-1,0,1)) for i in L)/nl
    r["roomy%"]=100*sum(all(land[j] and sp[j]<=160 for j in(ix(i%N+a,i//N+b) for a in(-1,0,1) for b in(-1,0,1))) for i in L)/nl
    hv=sorted(v for v in H if v);r["hmean"]=sum(hv)/len(hv);r["hmed"]=hv[len(hv)//2];r["h90"]=hv[int(len(hv)*.9)];r["hmax"]=hv[-1]
    comp=[-1]*(N*N);areas=[]
    for s in L:
        if comp[s]>=0: continue
        q=[s];comp[s]=len(areas);k=0
        while q:
            i=q.pop();k+=1
            for a,b in NB4:
                j=ix(i%N+a,i//N+b)
                if land[j] and comp[j]<0: comp[j]=len(areas);q.append(j)
        areas.append(k)
    per=[0]*len(areas)
    for i in L:
        for a,b in NB4:
            if not land[ix(i%N+a,i//N+b)]: per[comp[i]]+=1
    big=[k for k,a in enumerate(areas) if a>=50];r["islands"]=len(big)
    r["largest%"]=100*max(areas)/nl
    r["coast/cell"]=sum(per)/nl; k=max(range(len(areas)),key=lambda k:areas[k]);r["ragged"]=per[k]/(4*math.sqrt(areas[k]))
    P=[t for t in T if t[0]==1];B=[t for t in T if t[0]==2]
    trees=[t for t in T if t[0]==5 and 1<=t[1]<=6];r["trees"]=len(trees);r["trees/100"]=100*len(trees)/nl
    tc={ix(t[3]>>9,t[4]>>9) for t in trees};r["treecells%"]=100*sum(land[c] for c in tc)/nl
    r["wild"]=sum(t[1]==1 for t in P)
    ally=h[92]|1;tribe=[]
    names={2:"brave",3:"warrior",4:"preacher",5:"spy",6:"firewarrior",7:"shaman"}
    bn={1:"hut1",2:"hut2",3:"hut3",4:"tower",5:"temple",6:"spyhut",7:"warriorhut",8:"fwhut",13:"boathut",15:"airhut"}
    for t in range(nt):
        d={"tribe":t,"ally":ally>>t&1}
        for k,v in names.items(): d[v]=sum(p[1]==k and p[2]==t for p in P)
        d["people"]=sum(d[v] for k,v in names.items() if k!=7)
        for k,v in bn.items(): d[v]=sum(p[1]==k and p[2]==t for p in B)
        d["huts"]=d["hut1"]+d["hut2"]+d["hut3"];d["places"]=3*d["hut1"]+4*d["hut2"]+5*d["hut3"]
        d["training"]=d["temple"]+d["spyhut"]+d["warriorhut"]+d["fwhut"];d["buildings"]=sum(d[v] for v in bn.values())
        own=[p for p in P if p[2]==t];sh=[p for p in own if p[1]==7];a=(sh or own or [None])[0]
        d["pos"]=(a[3]>>9,a[4]>>9) if a else None;tribe.append(d)
    r["t"]=tribe;bl=tribe[0]["pos"];en=[d for d in tribe if not d["ally"] and d["pos"] and (d["people"]+d["shaman"])]
    r["enemies"]=len(en)
    if bl and en:
        def wd(a,b):
            dx=abs(a[0]-b[0]);dz=abs(a[1]-b[1]);return math.hypot(min(dx,N-dx),min(dz,N-dz))
        r["dist"]=min(wd(bl,d["pos"]) for d in en)
        # shore cells count as ground here: people walk there; the open sea does not
        ok=[not wet[i] and wq[i]>=2 for i in range(N*N)]
        cl=[0]*(N*N);q=deque()
        cl=[99]*(N*N)
        for i in range(N*N):
            if not ok[i]: cl[i]=0;q.append(i)
        while q:
            i=q.popleft()
            for a,b in NB8:
                j=ix(i%N+a,i//N+b)
                if cl[j]>cl[i]+1: cl[j]=cl[i]+1;q.append(j)
        s=ix(*bl);D={s:0};pq=[(0,s)]
        while pq:
            d,i=heapq.heappop(pq)
            if d>D[i]: continue
            for a,b in NB8:
                j=ix(i%N+a,i//N+b);w=d+(1.414 if a and b else 1)
                if ok[j] and w<D.get(j,1e9): D[j]=w;heapq.heappush(pq,(w,j))
        W={s:99};pq=[(-99,s)]
        while pq:
            w,i=heapq.heappop(pq)
            if -w<W[i]: continue
            for a,b in NB8:
                j=ix(i%N+a,i//N+b);near=min(wd((j%N,j//N),bl),*(wd((j%N,j//N),e["pos"]) for e in en))<5
                v=min(-w,99 if near and cl[j] else cl[j])
                if v>W.get(j,0): W[j]=v;heapq.heappush(pq,(-v,j))
        wa=[(D[ix(*e["pos"])],2*W[ix(*e["pos"])]-1) for e in en if ix(*e["pos"]) in D]
        r["walkable_to"]=len(wa);r["walk"],r["pass"]=min(wa) if wa else (None,None)
    m=lambda o:int.from_bytes(h[o:o+4],"little")
    r["spells"]=sum(m(0)>>k&1 for k in range(2,21))
    r["bld"]=sum(m(4)>>k&1 for k in(1,4,5,6,7,8,13,15))
    lib=[t for t in T if t[0]==2 and t[1]==18];r["vaults"]=len(lib);r["totems"]=sum(t[0]==5 and t[1]==9 for t in T)
    r["fog"]=h[98]&1
    return r
if __name__=="__main__":
    R=[geo(n) for n in range(1,26)];json.dump(R,open("geo.json","w"))
    ks=["land%","water%","shore%","walk%","gentle%","build%","roomy%","hmean","hmed","h90","hmax","islands","largest%","coast/cell","ragged","trees","trees/100","treecells%","wild","enemies","dist","walkable_to","walk","pass","spells","bld","vaults","totems"]
    print("lv "+" ".join(k[:7].rjust(7) for k in ks))
    for r in R: print(f'{r["lv"]:2} '+" ".join(("-" if r.get(k) is None else f"{r[k]:.1f}").rjust(7) for k in ks))
    for r in R:
        for d in r["t"]: print(r["lv"],d["tribe"],d["ally"],*[f"{k}={d[k]}" for k in ("people","brave","warrior","preacher","spy","firewarrior","shaman","huts","places","tower","training","boathut","airhut")])
