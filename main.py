import json,os,sys,time,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
WIN=10**5
ND=0
TL=0.0
TT={}
DG=(9,11,-9,-11)
Q=[chr(96+p%10)+str(p//10) if 10<p<89 else "" for p in range(100)]
C=[max(0,14-abs(2*(p//10)-9)-abs(2*(p%10)-9)) for p in range(100)]
class Stop(Exception):pass

def P(d):
    w=(d.get("position") or d.get("fen") or "").split()
    if len(w)<2:
        s=next((v for v in d.values() if isinstance(v,str) and len(v)==32 and set(v)<=set("bwBW.")),"."*32)
        w=[s,str(d.get("turn") or d.get("side") or "b")]
    b=[5]*100
    for i,c in enumerate(w[0][:32]):
        b[i//4*10+(i%4)*2+(i//4)%2+11]=0 if c=="." else "bwBW".index(c)+1
    return b,1 if w[1][0]=="b" else 2

def caps(b,s):
    o=[]
    for p in range(11,89):
        v=b[p]
        if not 0<v<5 or v%2!=s%2:continue
        ds=DG if v>2 else ((9,11) if s==1 else (-9,-11))
        def go(q,pa,cp):
            e=v<3 and(q>87 if s==1 else q<19)
            mo=0
            for d in ds:
                m=q+d;t=q+2*d
                if not 0<b[m]<5 or b[m]%2==s%2 or b[t]:continue
                u=b[m];b[q]=b[m]=0;pa.append(t);cp.append(m);mo=1
                if not e:go(t,pa,cp)
                b[q]=0;b[m]=u;pa.pop();cp.pop()
            if cp and(e or not mo):o.append((pa[:],cp[:]))
        b[p]=0
        go(p,[p],[])
        b[p]=v
    return o

def moves(b,s):
    o=caps(b,s)
    if o:return o
    for p in range(11,89):
        v=b[p]
        if not 0<v<5 or v%2!=s%2:continue
        for d in(DG if v>2 else((9,11) if s==1 else(-9,-11))):
            if b[p+d]==0:o.append(([p,p+d],[]))
    return o

def app(b,m):
    pa,cp=m
    v=b[pa[0]]
    b[pa[0]]=0
    for c in cp:b[c]=0
    t=pa[-1]
    if v==1 and t>87:v=3
    elif v==2 and t<19:v=4
    b[t]=v

def EV(b):
    v=0
    for p in range(11,89):
        x=b[p]
        if x==1:v+=100+5*(8-p//10)+C[p]
        elif x==2:v-=100+5*(p//10-1)+C[p]
        elif x==3:v+=170+C[p]
        elif x==4:v-=170+C[p]
    return v

def AB(b,s,dp,al,be):
    global ND
    ND+=1
    if ND>6000000 or(not ND&1023 and time.time()>TL):raise Stop
    k=(bytes(b),s)
    e=TT.get(k)
    if e and e[0]>=dp:
        if e[2]==0 or(e[2]==1 and e[1]>=be)or(e[2]==2 and e[1]<=al):return e[1]
    cs=caps(b,s)
    if cs:mvs=cs;d=dp
    else:
        mvs=moves(b,s)
        if not mvs:return 1-WIN
        if dp<1:return EV(b) if s==1 else-EV(b)
        d=dp-1
    a0=al;bv=-2*WIN
    mvs.sort(key=lambda m:-len(m[1]))
    for m in mvs:
        b2=b[:]
        app(b2,m)
        v=-AB(b2,3-s,d,-be,-al)
        if v>bv:bv=v
        if bv>al:al=bv
        if al>=be:break
    TT[k]=(dp,bv,2 if bv<=a0 else(1 if bv>=be else 0))
    return bv

def SR(b,s):
    global ND,TL
    ND=0
    TL=time.time()+24
    mvs=moves(b,s)
    if len(mvs)<2:return mvs[0]
    TT.clear()
    od={}
    best=mvs[0]
    for dp in range(1,18):
        bv=-2*WIN
        bm=None
        mvs.sort(key=lambda m:-od.get(tuple(m[0]),0))
        try:
            for m in mvs:
                b2=b[:]
                app(b2,m)
                v=-AB(b2,3-s,dp-1,-2*WIN,-bv)
                od[tuple(m[0])]=v
                if v>bv:bv,bm=v,m
        except Stop:
            if bm and dp>2:best=bm
            break
        if bm:best=bm
        if bv>WIN-2 or time.time()>TL-1:break
    return best

def PO(p,d=None):
    r=urllib.request.Request(E+p,None if d is None else json.dumps(d).encode(),{"content-type":"application/json"})
    with urllib.request.urlopen(r,timeout=30) as f:return json.load(f)

def run():
    while True:
        try:d=PO("/position")
        except Exception:time.sleep(1);continue
        if str(d.get("status",""))in("done","over","finished"):time.sleep(1);continue
        b,s=P(d)
        m=SR(b,s)
        try:PO("/move",{"game":d.get("game",d.get("id")),"move":[Q[p] for p in m[0]]})
        except Exception:time.sleep(1)

if __name__=="__main__":run()
