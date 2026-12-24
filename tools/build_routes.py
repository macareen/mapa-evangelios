"""Trace the trips on Itiner-e Roman roads. Usage: build_routes.py RAW_DIR ROADS.gpkg ANCIENT.jsonl"""
import sys,os,json,math,sqlite3,struct,heapq,collections
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from geo import *
from text import places
raw,gpkg,anc=sys.argv[1:4];root=os.path.join(os.path.dirname(__file__),'..')
a=6378137.0;e=0.0818191908426
def ll(x,y):
    t=math.exp(-y/a);p=math.pi/2-2*math.atan(t)
    for _ in range(6): p=math.pi/2-2*math.atan(t*((1-e*math.sin(p))/(1+e*math.sin(p)))**(e/2))
    return math.degrees(x/a),math.degrees(p)
def wkb(b,o=0):
    en='<' if b[o] else '>';t=struct.unpack_from(en+'I',b,o+1)[0];o+=5
    z=(t//1000)%10;dim=4 if z==3 else 3 if z or t&0x80000000 else 2
    n=struct.unpack_from(en+'I',b,o)[0];o+=4
    if (t&0xffff)%1000==2: return [[struct.unpack_from(en+'%dd'%dim,b,o+i*8*dim)[:2] for i in range(n)]],o+n*8*dim
    r=[]
    for _ in range(n): q,o=wkb(b,o);r+=q
    return r,o
c=sqlite3.connect(gpkg);t=c.execute('select table_name from gpkg_contents').fetchone()[0];lines=[]
for g,s in c.execute(f'select geom,Segment_s from "{t}"'):
    if not g: continue
    for L in wkb(g,8+[0,32,48,48,64][(g[3]>>1)&7])[0]:
        x,y=L[0]
        if not(29.5<math.degrees(x/a)<38 and 3.2e6<y<4.2e6): continue
        P=[ll(*p) for p in L]
        if any(LON0<p[0]<LON1 and LAT0<p[1]<LAT1 for p in P): lines.append((P,s))
G=collections.defaultdict(list);key=lambda p:(round(p[0],3),round(p[1],3))
def edge(p,q,d,s): G[p].append((q,d,s));G[q].append((p,d,s))
for P,s in lines:
    for p,q in zip(P,P[1:]): edge(key(p),key(q),km(p,q),s)
# Neighbouring road ends often miss each other by a few hundred metres: bridge them.
B=collections.defaultdict(list)
for k in list(G): B[int(k[0]/.004),int(k[1]/.004)].append(k)
for k in list(G):
    i,j=int(k[0]/.004),int(k[1]/.004)
    for m in [m for u in(-1,0,1) for v in(-1,0,1) for m in B.get((i+u,j+v),[]) if m>k]:
        if abs(k[0]-m[0])<.004 and abs(k[1]-m[1])<.004: edge(k,m,km(k,m),'gap')
def path(A,Z):
    s=min(G,key=lambda k:km(k,A));z=min(G,key=lambda k:km(k,Z));D={s:0};pr={};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if u==z: break
        if d>D[u]: continue
        for v,w,q in G[u]:
            if d+w<D.get(v,1e9): D[v]=d+w;pr[v]=(u,q,w);heapq.heappush(h,(d+w,v))
    assert z in D,'no road'
    r=[z];cert=collections.Counter()
    while r[-1]!=s: u,q,w=pr[r[-1]];cert[q]+=w;r.append(u)
    cert['link']+=km(A,s)+km(Z,z)
    return [tuple(A)]+r[::-1]+[tuple(Z)],cert
E=np.load(raw+'/height.npy')
def h(p):
    x,y=xy(p);x,y=int(x),int(y);return float(E[min(max(y,0),H-1),min(max(x,0),W-1)])
PL={p['id']:p['ll'] for p in places(anc)}
T={'Escitópolis':(35.503,32.50),'Ginea':(35.30,32.46),'Siquem':(35.285,32.213),'Betel':(35.22,31.93),'Gaza':(34.462,31.504),'Pelusio':(32.545,31.042),'Heliópolis':(31.307,30.129),'Rafia':(34.24,31.29),'Rinocolura':(33.80,31.13),'El Qubeiba':(35.137,31.84),'Nicópolis':(34.989,31.839),'Séforis':(35.279,32.752)}
trips=json.load(open(root+'/data/viajes.json',encoding='utf-8'))
for t in trips:
    for v in t['v']:
        pts=[PL.get(k) or T[k] for k in v['p']];full=[];cert=collections.Counter()
        for A,Z in zip(pts,pts[1:]):
            r,q=path(A,Z);full+=r[1:] if full else r;cert+=q
        cum=[0]
        for p,q in zip(full,full[1:]): cum.append(cum[-1]+km(p,q))
        n=max(24,min(110,int(cum[-1]/1.5)));o=[];j=0
        for i in range(n):
            d=cum[-1]*i/(n-1)
            while j<len(cum)-2 and cum[j+1]<d: j+=1
            f=(d-cum[j])/((cum[j+1]-cum[j]) or 1);o.append([full[j][k]+f*(full[j+1][k]-full[j][k]) for k in(0,1)])
        direct=sum(km(p,q) for p,q in zip(pts,pts[1:]))
        v['km']=round(cum[-1]);v['pts']=[[round(c,1) for c in xy(p)] for p in o];v['h']=[round(h(p)) for p in o]
        print(f"{t['id']:12}{v['n']:18}{v['km']:4} km, recta {direct:4.0f}, alturas {v['h'][0]}..{v['h'][-1]}",{k:round(x) for k,x in cert.items()})
# Road distance between every pair of places on the map, for the distance screen. A pair is left out when the
# straight line says it all (under 3 km) or when the network has no sensible way (long gaps or a huge detour).
# Lengths are measured between the joined points, as in the trips, so a road is never shorter than the straight line.
N={u:[(v,km(u,v)) for v in {x[0] for x in L}] for u,L in G.items()}
def todos(s):
    D={s:0};h=[(0,s)]
    while h:
        d,u=heapq.heappop(h)
        if d>D[u]: continue
        for v,w in N[u]:
            if d+w<D.get(v,1e9): D[v]=d+w;heapq.heappush(h,(d+w,v))
    return D
Q=[p for p in places(anc) if p['t']!='r' and p['id'] not in('lago','mmuerto','hermon') and LON0<p['ll'][0]<LON1 and LAT0<p['ll'][1]<LAT1]
cerca={p['id']:min(G,key=lambda k:km(k,p['ll'])) for p in Q};dist={};sin=[]
for i,p in enumerate(Q):
    D=todos(cerca[p['id']]);fa=km(p['ll'],cerca[p['id']])
    for q in Q[i+1:]:
        r=km(p['ll'],q['ll']);fb=km(q['ll'],cerca[q['id']])
        if r<3: continue
        d=D.get(cerca[q['id']],1e9)+fa+fb
        if d>1.8*r+4 or fa+fb>.3*d: sin.append(p['id']+'-'+q['id']);continue
        dist[p['id']+'-'+q['id']]=round(d)
# The same two places must give the same figure here and in the trips.
for t in trips:
    v=t['v'][0];a,b=v['p'][0],v['p'][-1]
    for k in(a+'-'+b,b+'-'+a):
        if len(v['p'])==2 and k in dist: print('  viaje',k,dist[k],'->',v['km']);dist[k]=v['km']
print('distancias',len(dist),'sin camino',len(sin),collections.Counter(x for s in sin for x in s.split('-')).most_common(6))
def simp(P):
    o=[]
    for q in map(xy,P):
        if not o or math.hypot(q[0]-o[-1][0],q[1]-o[-1][1])>1.2: o.append(q)
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in o) if len(o)>1 else ''
json.dump({'viajes':trips,'pueblos':[[k,*[round(c,1) for c in xy(p)]] for k,p in T.items()],'km':dist,'caminos':''.join(simp(P) for P,_ in lines)},open(raw+'/routes.json','w',encoding='utf-8'),ensure_ascii=False)
