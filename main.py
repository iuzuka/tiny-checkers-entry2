import json,os,sys,urllib.request
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
T=6000000
W=30000
H=40000
Q=[]
for p in range(100):
 r,f=p//10-1,p%10-1
 Q.append(chr(97+f)+str(r+1) if 0<=r<8 and 0<=f<8 else None)
def P(o):
 w=o.split()
 s,t=w[0],w[1]
 b=[5]*100
 for i in range(32):
  r,f=i//4,(i%4)*2+(i//4)%2
  c=s[i]
  b[(r+1)*10+f+1]=0 if c=="." else"bwBW".index(c)+1
 return b,1 if t=="b" else 2
def J(b,s):
 o=[]
 md=(9,11) if s==1 else(-9,-11)
 for p in range(11,91):
  v=b[p]
  if not 0<v<5 or v%2!=s%2:continue
  k=v>2
  ds=(9,11,-9,-11) if k else md
  pa=[p];cp=[]
  def rec(q):
   cr=not k and(q//10==8 if s==1 else q//10==1)
   ex=False
   for d in ds:
    m=q+d
    if m < 0 or m > 99 or not 0<b[m]<5 or b[m]%2==s%2:continue
    t=q+2*d
    if t< 0 or t>99 or b[t]:continue
    pa.append(t);cp.append(m)
    vm,vq=b[m],b[q]
    b[q]=b[m]=0
    if not cr:rec(t)
    b[q]=vq;b[m]=vm
    pa.pop();cp.pop()
    ex=True
   if cp and not ex:o.append((pa[:],cp[:]))
  b[p]=0
  rec(p)
  b[p]=v
 return o
def S(b,s):
 o=[]
 md=(9,11) if s==1 else(-9,-11)
 for p in range(11,91):
  v=b[p]
  if not 0<v<5 or(v%2==0)!=(s==2):continue
  for d in((9,11,-9,-11) if v>2 else md):
   if 0<=p+d<=99 and b[p+d]==0:o.append(([p,p+d],[]))
 return o
def A(b,mv):
 pa,cp=mv
 v=b[pa[0]]
 b[pa[0]]=0
 for m in cp:b[m]=0
 t=pa[-1]
 if v==1 and t//10==8:v=3
 elif v==2 and t//10==1:v=4
 b[t]=v
def M(mv):return"".join(Q[p] for p in mv[0])
def V(b):
 mt=ad=pc=0
 for p in range(11,91):
  v=b[p]
  if not 0<v<5:continue
  pc+=1
  r=p//10-1
  c=3 if p%10 in(3,4) else(2 if p%10 in(2,5) else 1)
  if v==1:mt+=100;ad+=4*r+(6 if r==0 else 0)+c
  elif v==2:mt-=100;ad-=4*(7-r)+(6 if r==7 else 0)+c
  elif v==3:mt+=145;ad+=2*(2*c+(3 if r in(3,4) else 0))
  else:mt-=145;ad-=2*(2*c+(3 if r in(3,4) else 0))
 return mt+ad+(mt>>3)*(32-pc)
class X(Exception):pass
T1={}
def AB(b,s,dp,al,be,nd):
 if nd>H:raise X
 cs=J(b,s)
 if cs:mv,d=cs,dp
 else:
  if dp<=0:return(V(b) if s==1 else-V(b)),nd+1
  mv=S(b,s)
  if not mv:return-W,nd+1
  d=dp-1
 nd+=1
 k=(bytes(b),s)
 e=T1.get(k)
 if e is not None and e[0]>=dp:
  if e[2]==0 or(e[2]==1 and e[1]>=be)or(e[2]==2 and e[1]<=al):return e[1],nd
 a0=al
 bt=-W*2
 mv.sort(key=lambda m:(-len(m[1]),-((m[0][-1]//10==(8 if s==1 else 1))and 1 or 0)))
 for m in mv:
  b2=b[:]
  A(b2,m)
  sc,nd=AB(b2,3-s,d,-be,-al,nd)
  sc=-sc
  if sc>bt:bt=sc
  if bt>al:al=bt
  if al>=be:break
 T1[k]=(dp,bt,0 if a0<bt<be else(1 if bt>=be else 2))
 return bt,nd
def SR(b,s,bud):
 rt=J(b,s)or S(b,s)
 if len(rt)==1:return rt[0],1
 T1.clear()
 bst=None
 d=1
 us=0
 ca={}
 while d<=14:
  bv,nd,bm=-W*2,0,None
  rt.sort(key=lambda m:ca.get(M(m),0),reverse=True)
  try:
   for m in rt:
    b2=b[:]
    A(b2,m)
    sc,nd=AB(b2,3-s,d,-W*2,-bv,nd)
    sc=-sc
    ca[M(m)]=sc
    if sc>bv:bv,bm=sc,m
  except X:
   if bm is not None and d>1:bst=bm
   break
  us+=nd
  if nd>bud-us:
   if bm is not None and d>1:bst=bm
   break
  if bv>=W:
   bst=bm
   break
  bst=bm
  d+=1
 return bst or rt[0],us
def PO(pa,body):
 q=urllib.request.Request(E+pa,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 with urllib.request.urlopen(q) as r:return json.load(r)
u=g=0
while True:
 G=PO("/game",{})
 if G["status"]=="done":break
 while G["status"]=="your_move":
  b,s=P(G["position"])
  bud=max(1200,min(9000,(T-u)//((24-g)*55+20)))
  mv,n=SR(b,s,bud)
  t=M(mv)
  if t not in G["legal_moves"]:
   mv2=J(b,s)or S(b,s)
   lg=set(G["legal_moves"])
   ok=[m for m in mv2 if M(m) in lg]
   if not ok:sys.exit("move mismatch")
   t=M(ok[0])
   n=0
  u+=n
  G=PO("/move",{"game":G["game"],"move":t})
 g+=1
