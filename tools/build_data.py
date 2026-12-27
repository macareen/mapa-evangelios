"""Write web/data.js. Usage: build_data.py RAW_DIR ANCIENT.jsonl"""
import sys,os,json,re
sys.path.insert(0,os.path.dirname(__file__))
from geo import xy,W,H,MUNDO
from text import *
from nuevos import nuevos
raw,anc=sys.argv[1:3]
CAP=capitulos();VERSES={b:[c[2] if c else 0 for c in l] for b,l in CAP.items()}
assert list(VERSES)==list(ABR.values()),'faltan libros'
assert [sum(VERSES[b]) for b in('Mt','Mc','Lc','Jn')]==[1071,678,1151,879]
P=places(anc);ids={p['id'] for p in P}
for p in P: p['x'],p['y']=[round(c,1) for c in xy(p['ll'])]
A={r[0]:r[1:] for r in rows('sobre.txt')};assert set(A)=={p['id'] for p in P if 'at' not in p}
for p in P:
  if 'at' not in p: p['o'],p['txt']=[x for x in A[p['id']][0].split(';') if x],A[p['id']][1]
# Passages in the other books: a reference is checked against the verses OpenBible lists for the place.
# biblia.txt writes a few books with another code.
LIB={a:o for o,a in ABR.items()}|{'1Sam':'1Sam','2Sam':'2Sam','1Tes':'1Thess'}
PAS={}
for r in rows('biblia.txt'):
    i,pas=(r[0][1:],r[1]) if r[0][0]=='+' else (r[0],r[8]);assert i in ids and i not in PAS,i;PAS[i]=[]
    for q in pas.split(';'):
        ref,t=q.split('=');b,cv=ref.split();ch,v=map(int,cv.split(':'));o=LIB[b];PAS[i].append([ABR[o],ch,v,t,o])
        assert 0<v<=VERSES[ABR[o]][ch-1],(i,ref)
# The places that are only looked up.
P+=[q for q in nuevos(anc,raw+'/ne/paises.json')]
ids={p['id'] for p in P}
S=[]
for ref,l,c,t in (r for f in ESCENAS for r in rows(f)):
    b,r=ref.split();ch,v=map(int,r.split(':'));assert (l in ids or l=='') and c in 'DITX' and (c=='X')==(l=='') and CAP[b][ch-1][1]<=v<=VERSES[b][ch-1],ref
    S.append([b,ch,v,l,c,t])
order=[(list(VERSES).index(s[0]),s[1],s[2]) for s in S];assert {s[0] for s in S}==set(VERSES);assert order==sorted(set(order)),[a for a,b in zip(order,sorted(set(order))) if a!=b][:3]
EN={'Matt':'Mt','Mark':'Mc','Luke':'Lc','John':'Jn'}
ob=openbible(anc);M={};known=dict(rows('menciones.txt'))
VS={}
for k,j in ob.items():
    for x in j.get('verses',[]): VS.setdefault(tuple(x['osis'].split('.')[:2]),[]).append((k,int(x['osis'].split('.')[2])))
# Listed for review: no place within the verses around the reference lies near ours.
xyz={k:[float(c) for c in r['lonlat'].split(',')] for k,j in ob.items() for r in [j['identifications'][0].get('resolutions',[{}])[0]] if j.get('identifications') and 'lonlat' in r}
at={p['id']:p for p in P}
for i,L in PAS.items():
    for q in L:
        c=[k for k,v in VS.get((q[4],str(q[1])),[]) if -3<=v-q[2]<=14];ll=at[i]['ll']
        if at[i]['t']!='r' and not any(k in xyz and abs(xyz[k][0]-ll[0])+abs(xyz[k][1]-ll[1])<.12 for k in c): print('  revisar',i,q[:4],c[:6])
        del q[4:]
    at[i]['b']=L
PA=[];REF={f'{s[0]} {s[1]}:{s[2]}':n for n,s in enumerate(S)}
for r in rows('paralelos.txt'):
    r+=['']*(3-len(r));g=[REF[x] for x in r[0].split(';')];assert len({S[n][0] for n in g})>1,r;PA.append([g,r[1],r[2]])
known=known;skip=set()
for k,j in ob.items():
    for x in j.get('verses',[]):
        b,ch,v=(x['osis'].split('.')+['',''])[:3]
        if b in EN:
            if k not in known: skip.add(k);continue
            L=M.setdefault(f'{EN[b]} {ch}:{v}',[])
            if known[k] not in L: L.append(known[k])
print('places not shown as mentions:',sorted(skip))
# A scene marked D must name its place, a neighbour of it, or water, close by.
LEC=rows('lecturas.txt');G={r[0]:r[1] for r in LEC};OT={r[0]:[x.split('=') for x in r[2].split(';')] for r in LEC if len(r)>2}
print('readings',len(G),min(G),max(G))
extra=json.load(open(D+'/lecturas-propias.json',encoding='utf-8'))
# Where every place is named: [book, 'chapter, verse; …'].
CI=dict(rows('citas.txt'));assert set(CI)<={p['id'] for p in P},set(CI)-{p['id'] for p in P}
orden=[k for k,_ in LIBROS]
for p in P:
    if 'x' not in p and 'll' in p: p['x'],p['y']=[round(c,1) for c in xy(p['ll'])]
    if p['id']=='cam' or p['id'] not in CI: continue
    c={};cerca=False
    for r in CI[p['id']].split(';'):
        cerca=cerca or r.endswith('?');k,v=r.rstrip('?').split(' ');c.setdefault(orden.index(k),[]).append(v.replace(':',', '))
    p['c']=[[k,'; '.join(v)] for k,v in sorted(c.items())];p['q']=sum(map(len,c.values()))
    if cerca: p['cerca']=1
# The English names are search terms only: other Bibles and websites use spellings close to them.
PR,suyos=propios(ob)
for k,i in suyos.items():
    q=next((p for p in P if p['id']==i),None)
    if q: q['o']=[x for x in PR[i]['o'] if x!=q['n']]
    k=re.sub(r' \d+$','',k)
    if q and k not in [q['n'],*q['o'],*q.get('k',[])]: q.setdefault('k',[]).append(k)
print('places',len(P)-1,'without references',[p['n'] for p in P if 'c' not in p])
R=json.load(open(raw+'/routes.json',encoding='utf-8'));sc={f'{s[0]} {s[1]}:{s[2]}' for s in S}
for t in R['viajes']: assert set(t['sc'])<=sc,t['id']
out=dict(w=W,h=H,versiculos=VERSES,desde={f'{b} {n}':c[1] for b,l in CAP.items() for n,c in enumerate(l,1) if c and c[1]>1},libros=[n for _,n in LIBROS],lugares={p['id']:{k:p[k] for k in('n','t','s','hoy','nota','x','y','ll','o','txt','b','at','m','c','q','cerca','k') if k in p} for p in P},mundo=[*xy((MUNDO[0],MUNDO[3])),(MUNDO[1]-MUNDO[0])*340,(MUNDO[3]-MUNDO[2])*400],escenas=S,paralelos=PA,menciones=M,lecturas=G,otras=OT,propias=extra,paginas={b:' '.join(c[0] if c else '-' for c in l) for b,l in CAP.items()},anclas={f'{b} {n}':c[3] for b,l in CAP.items() for n,c in enumerate(l,1) if c},**R)
f=os.path.join(D,'..','web','data.js');open(f,'w',encoding='utf-8',newline='\n').write('window.DATA='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print('scenes',len(S),{c:sum(s[4]==c for s in S) for c in 'DITX'},'data.js',os.path.getsize(f)//1024,'KB')
# Scenes whose own verses name a place we have: list where our place differs, for review.
NOM={}
for k,L in M.items(): NOM[k]=set(L)
for i,l in CI.items():
    for r in l.split(';'):
        k,v=r.rstrip('?').split(' ')
        if k in ABR and ABR[k] not in EN.values(): NOM.setdefault(f'{ABR[k]} {v}',set()).add(i)
idx={b:i for i,b in enumerate(VERSES)};pos=lambda b,c,v:(idx[b],c,v)
for i,s in enumerate(S):
    a=pos(*s[:3]);z=pos(*S[i+1][:3]) if i+1<len(S) else (len(idx),)
    n={x for k,L in NOM.items() for x in L if a<=pos(k.split()[0],*(int(re.match(r'\d+',q)[0]) for q in k.split()[1].split(':')))<z}
    if s[4]=='D' and not n: print('  D without a named place:',*s[:3],s[3],s[5])
