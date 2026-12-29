import json,collections,statistics as st
G={r["lv"]:r for r in json.load(open("geo.json"))};R=[json.loads(l) for l in open("sim.jsonl")]
part=lambda n:0 if n<=8 else 1 if n<=17 else 2
def out(name,vals,f="{:.1f}"):
    s=name.ljust(34)
    for p in range(3):
        v=[x for l,x in vals if part(l)==p and x is not None]
        s+=" | "+((" / ".join(f.format(x) for x in(min(v),st.median(v),max(v)))+f" (n{len(v)})") if v else "-")
    print(s)
present={(l,d["tribe"]):d for l,r in G.items() for d in r["t"] if d["people"]+d["shaman"]}
enemy={k:d for k,d in present.items() if k[1] and not d["ally"]}
for k in ["land%","water%","shore%","islands","largest%","hmean","hmed","h90","hmax","walk%","gentle%","steep%","build%","roomy%","ragged","coast/cell","trees","trees/100","treecells%","wild","vaults","totems","enemies","dist","walk","pass","spells","bld"]: out(k,[(l,r.get(k)) for l,r in G.items()])
for k in ["people","brave","warrior","preacher","spy","firewarrior","huts","places","tower","training","buildings"]:
    out("player "+k,[(l,r["t"][0][k]) for l,r in G.items()]); out("enemy(each) "+k,[(l,d[k]) for (l,t),d in enemy.items()]); out("enemies(all) "+k,[(l,sum(d[k] for (a,t),d in enemy.items() if a==l)) for l in G])
out("land/1000 per enemy+player tribe",[(l,r["land%"]*163.84/(1+r["enemies"])) for l,r in G.items()],"{:.0f}")
out("people+wild /1000 land",[(l,1000*(r["wild"]+sum(d["people"]+d["shaman"] for d in r["t"]))/(r["land%"]*163.84)) for l,r in G.items()])
out("wild per tribe",[(l,r["wild"]/(1+r["enemies"])) for l,r in G.items()])
out("ratio strongest enemy/player(+sham)",[(l,max(d["people"]+1 for (a,t),d in enemy.items() if a==l)/(r["t"][0]["people"]+1)) for l,r in G.items()])
out("ratio all enemies/player",[(l,sum(d["people"]+1 for (a,t),d in enemy.items() if a==l)/(r["t"][0]["people"]+1)) for l,r in G.items()])
print("no walk:",[sum(1 for l,r in G.items() if part(l)==p and r.get("walkable_to")==0) for p in range(3)])
sims=[r for r in R if r["kind"]=="sim" and not r["ally"] and (r["lv"],r["tr"]) in enemy]
def agg(scen):
    first={};by=collections.defaultdict(list)
    for r in sims:
        if r["scen"]==scen: by[(r["lv"],r["tr"])].append(r)
    return by
for scen in("strong","weakplayer","events","frozen"):
    by=agg(scen);F=[];FL={};GP=[];N=[];none=collections.Counter()
    for (l,t),rs in by.items():
        ff=[];gg=[];
        for r in rs:
            a=[x for x in r["att"] if x[2]!=0]
            if a: ff.append(a[0][0])
            ts=sorted({x[0] for x in a});gg+=[y-x for x,y in zip(ts,ts[1:])]
        if ff: F.append((l,st.median(ff)/720));FL[l]=min(FL.get(l,1e9),st.median(ff)/720)
        else: none[part(l)]+=1
        if gg: GP.append((l,st.median(gg)/720))
    print("==",scen,"tribes without attack",dict(none));out(" first, min per tribe",F);out(" first per level",list(FL.items()));out(" gap min per tribe",GP)
for m in(5,10,20):
    V=[];
    for (l,t),rs in agg(f"late{m}").items():
        x=[y[0] for y in rs[0]["att"] if y[2] and y[0]>=m*720]
        z=[y[0] for y in rs[0]["att"] if y[2] and y[0]<m*720]
        if x and not z: V.append((l,x[0]/720-m))
    out(f"delay after strong at {m} min",V)
# shares of the kinds in a force
for i,k in enumerate(["brave","warrior","preacher","spy","firewarrior","shaman"]):
    v=[]
    for (l,t),rs in agg("strong").items():
        x=[a[8][i] for r in rs for a in r["att"] if a[2]]
        if x: v.append((l,st.median(x)))
    out("AWAY "+k,v,"{:.0f}")
pres_sc={(r["lv"],r["sc"]) for r in sims};site=[r for r in R if r["kind"]=="sites" and (r["lv"],r["sc"]) in pres_sc]
nums=[(r["lv"],c[0]) for r in site for c in r["calls"] if c[0]];out("num per ATTACK line",nums,"{:.0f}")
out("biggest num per level",[(l,max(n for a,n in nums if a==l)) for l in {a for a,_ in nums}],"{:.0f}")
out("median num per level",[(l,st.median(n for a,n in nums if a==l)) for l in {a for a,_ in nums}],"{:.0f}")
D=[(r["lv"],c[2]) for r in site for c in r["calls"] if c[2] is not None and c[0]]
out("damage <300",[(l,d) for l,d in D if d<300],"{:.0f}")
for p in range(3):
    c=[x for r in site if part(r["lv"])==p for x in r["calls"]];n=len(c);d=[x for l,x in D if part(l)==p]
    s=[x for r in site if part(r["lv"])==p for x in r["sites"]]
    print(p,"lines",n,"shaman alone",sum(x[0]==0 for x in c),"var num",sum(x[0] is None for x in c),"target",collections.Counter(x[1] for x in c),"veh",collections.Counter(x[4] for x in c),"nspells",collections.Counter(len(x[3]) for x in c),"death",sum(x>=300 for x in d),len(d))
    print("   spells",collections.Counter(s0 for x in c for s0 in x[3]).most_common(12));print("   model",collections.Counter(x[5] for x in c if x[1]=="Building").most_common(8))
    cat=lambda x:{("own people" if y=="own people" else "own mana" if y=="own mana" else "own vehicles" if y=="own vehicles" else "player strength" if y in("player people","player buildings") else "player near a place" if y=="near marker:Blue" else "clock" if y=="clock" else "random" if y=="random" else "head/pyramid" if y=="GET_HEAD_TRIGGER_COUNT" else "") for y in x}-{""}
    C=collections.Counter(k for x in s for k in cat(x));print("   waits % of lines",{k:round(100*v/len(s)) for k,v in C.most_common()},"nothing",sum(not cat(x) for x in s))
    lv=collections.defaultdict(set)
    for r in site:
        if part(r["lv"])==p:
            for x in r["sites"]: lv[r["lv"]]|=cat(x)
    print("   levels",len(lv),collections.Counter(k for x in lv.values() for k in x))
key=collections.defaultdict(list)
for r in site:
    for q in r["needs"]:
        d={}
        for k,v in q: d[k]=max(d.get(k,0),v)
        tr=sum(v for k,v in d.items() if k.startswith("INT_M_PERSON"))
        if tr: key["trained people asked"].append((r["lv"],tr))
        for k,v in d.items(): key[k].append((r["lv"],v))
for k,v in key.items(): out("need "+k.replace("INT_",""),v,"{:.0f}")
names="EXPANSION PREF_SPY_TRAINS PREF_RELIGIOUS_TRAINS PREF_WARRIOR_TRAINS PREF_FIREWARRIOR_TRAINS PREF_SPY_PEOPLE PREF_RELIGIOUS_PEOPLE PREF_WARRIOR_PEOPLE PREF_FIREWARRIOR_PEOPLE MAX_BUILDINGS_ON_GO HOUSE_PERCENTAGE AWAY_BRAVE AWAY_WARRIOR AWAY_RELIGIOUS DEFENSE_RAD_INCR MAX_DEFENSIVE_ACTIONS AWAY_SPY AWAY_FIREWARRIOR ATTACK_PERCENTAGE AWAY_SHAMAN PEOPLE_PER_BOAT PEOPLE_PER_BALLOON DONT_USE_BOATS MAX_SPY_ATTACKS ENEMY_SPY_MAX_STAND MAX_ATTACKS EMPTY_AT_WAYPOINT SPY_CHECK_FREQUENCY RETREAT_VALUE BASE_UNDER_ATTACK_RETREAT RANDOM_BUILD_SIDE USE_PREACHER_FOR_DEFENCE SHAMEN_BLAST MAX_TRAIN_AT_ONCE GROUP_OPTION PREF_BOAT_HUTS PREF_BALLOON_HUTS PREF_BOAT_DRIVERS PREF_BALLOON_DRIVERS FIGHT_STOP_DISTANCE SPY_DISCOVER_CHANCE COUNT_PREACH_DAMAGE DONT_GROUP_AT_DT".split()
seen={}
for r in sims:
    if r["scen"]=="strong" and r["seed"]==1: seen[(r["lv"],r["tr"])]=r
print("== attributes, start value | highest in the hour")
for i,n in enumerate(names):
    out(n,[(l,r["a0"][i]) for (l,t),r in seen.items()],"{:.0f}")
    if any(r["a0"][i]!=r["mx"][i] for r in seen.values()): out("   max",[(l,r["mx"][i]) for (l,t),r in seen.items()],"{:.0f}")
print("damage median per part, all capped");
for scen in("strong",):
    for p in range(3):
        a=[x for r in sims if r["scen"]==scen and part(r["lv"])==p for x in r["att"]]
        print(p,"at player",sum(x[1]==0 for x in a),"of",len(a))
new=[];
for l in range(2,26):
    new.append((l,G[l]["spells"]-G[l-1]["spells"]))
out("new spells",new)
