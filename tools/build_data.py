"""Write web/data.js. Usage: build_data.py RAW_DIR ANCIENT.jsonl"""
import sys,os,json,re,glob
sys.path.insert(0,os.path.dirname(__file__))
from geo import xy,W,H,MUNDO
from text import *
from nuevos import nuevos
raw,anc=sys.argv[1:3]
VERSES={'Mt':[25,23,17,25,48,34,29,34,38,42,30,50,58,36,39,28,27,35,30,34,46,46,39,51,46,75,66,20],'Mc':[45,28,35,41,43,56,37,38,50,52,33,44,37,72,47,20],'Lc':[80,52,38,44,39,49,50,56,62,42,54,59,35,35,32,31,37,43,48,47,38,71,56,53],'Jn':[51,25,36,54,47,71,53,59,41,42,57,50,38,31,27,33,26,40,42,31,25]}
assert [sum(v) for v in VERSES.values()]==[1071,678,1151,879]
P=places(anc);ids={p['id'] for p in P}
for p in P: p['x'],p['y']=[round(c,1) for c in xy(p['ll'])]
A={r[0]:r[1:] for r in rows('sobre.txt')};assert set(A)=={p['id'] for p in P if 'at' not in p}
for p in P:
  if 'at' not in p: p['o'],p['txt']=[x for x in A[p['id']][0].split(';') if x],A[p['id']][1]
# Passages in the other books: a reference is checked against the verses OpenBible lists for the place.
LIB=dict(l.split('=') for l in """Gn=Génesis Gen;Ex=Éxodo Exod;Nm=Números Num;Dt=Deuteronomio Deut;Jos=Josué Josh;Jue=Jueces Judg;Rut=Rut Ruth;1Sam=1 Samuel 1Sam;2Sam=2 Samuel 2Sam;1Re=1 Reyes 1Kgs;2Re=2 Reyes 2Kgs;2Cr=2 Crónicas 2Chr;Esd=Esdras Ezra;Neh=Nehemías Neh;Est=Ester Esth;Cant=Cantar de los Cantares Song;Is=Isaías Isa;Jr=Jeremías Jer;Dn=Daniel Dan;Am=Amós Amos;Jon=Jonás Jonah;Miq=Miqueas Mic;Hch=Hechos Acts;Rom=Romanos Rom;1Cor=1 Corintios 1Cor;2Cor=2 Corintios 2Cor;Gal=Gálatas Gal;Flp=Filipenses Phil;Col=Colosenses Col;1Tes=1 Tesalonicenses 1Thess;Tit=Tito Titus;Ap=Apocalipsis Rev""".split(';'))
PAS={}
for r in rows('biblia.txt'):
    i,pas=(r[0][1:],r[1]) if r[0][0]=='+' else (r[0],r[8]);assert i in ids and i not in PAS,i;PAS[i]=[]
    for q in pas.split(';'):
        ref,t=q.split('=');b,cv=ref.split();ch,v=map(int,cv.split(':'));n,o=LIB[b].rsplit(' ',1);PAS[i].append([f'{n} {ch}, {v}',t,o,ch,v])
S=[]
for ref,l,c,t in rows('escenas.txt'):
    b,r=ref.split();ch,v=map(int,r.split(':'));assert (l in ids or l=='') and c in 'DITX' and v<=VERSES[b][ch-1],ref
    S.append([b,ch,v,l,c,t])
order=[(list(VERSES).index(s[0]),s[1],s[2]) for s in S];assert order==sorted(set(order)),[a for a,b in zip(order,sorted(set(order))) if a!=b][:3]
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
        c=[k for k,v in VS.get((q[2],str(q[3])),[]) if -3<=v-q[4]<=14];ll=at[i]['ll']
        if at[i]['t']!='r' and not any(k in xyz and abs(xyz[k][0]-ll[0])+abs(xyz[k][1]-ll[1])<.12 for k in c): print('  revisar',i,q[0],q[1],c[:6])
        del q[2:]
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
FULL={'Matthew':'Mt','Mark':'Mc','Luke':'Lc','John':'Jn'};G={};bad=[]
for f in sorted(glob.glob(raw+'/lect/*.json')):
    d=os.path.basename(f)[:-5];g=json.load(open(f,encoding='utf-8'))['readings']['gospel']
    m=re.match(r'(Matthew|Mark|Luke|John) (\d+):\s*(\d+)([ab]?)(.*)$',g)
    if not m: bad.append((d,g));continue
    rest=re.sub(r'\s+or\s+.*','',m[5]).replace(':',',').replace(' and ','.').replace(', ','.')
    rest=re.sub(r'[–—](?=\d+,)',' a ',rest);rest=re.sub(r'-(?=\d+,\d)',' a ',rest);G[d]=f"{FULL[m[1]]} {m[2]},{m[3]}{m[4]}{rest}"
print('readings',len(G),min(G),max(G),'unparsed',bad)
extra=json.load(open(D+'/lecturas-propias.json',encoding='utf-8'))
# The places that are only looked up, and where every place is named: [book, 'chapter, verse; …'].
P+=[q for q in nuevos(anc,raw+'/ne/paises.json')]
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
out=dict(w=W,h=H,versiculos=VERSES,libros=[n for _,n in LIBROS],lugares={p['id']:{k:p[k] for k in('n','t','s','hoy','nota','x','y','ll','o','txt','b','at','m','c','q','cerca','k') if k in p} for p in P},mundo=[*xy((MUNDO[0],MUNDO[3])),(MUNDO[1]-MUNDO[0])*340,(MUNDO[3]-MUNDO[2])*400],escenas=S,paralelos=PA,menciones=M,lecturas=G,propias=extra,**R)
f=os.path.join(D,'..','web','data.js');open(f,'w',encoding='utf-8',newline='\n').write('window.DATA='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print('scenes',len(S),{c:sum(s[4]==c for s in S) for c in 'DITX'},'data.js',os.path.getsize(f)//1024,'KB')
# Scenes whose own verses name a place we have: list where our place differs, for review.
idx={b:i for i,b in enumerate(VERSES)};pos=lambda b,c,v:(idx[b],c,v)
for i,s in enumerate(S):
    a=pos(*s[:3]);z=pos(*S[i+1][:3]) if i+1<len(S) else (9,)
    n={x for k,L in M.items() for x in L if a<=pos(k.split()[0],*map(int,k.split()[1].split(':')))<z}
    if s[4]=='D' and not n: print('  D without a named place:',*s[:3],s[3],s[5])
