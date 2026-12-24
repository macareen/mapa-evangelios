"""Write web/data.js. Usage: build_data.py RAW_DIR ANCIENT.jsonl"""
import sys,os,json,re,glob
sys.path.insert(0,os.path.dirname(__file__))
from geo import xy,W,H
from text import *
raw,anc=sys.argv[1:3]
VERSES={'Mt':[25,23,17,25,48,34,29,34,38,42,30,50,58,36,39,28,27,35,30,34,46,46,39,51,46,75,66,20],'Mc':[45,28,35,41,43,56,37,38,50,52,33,44,37,72,47,20],'Lc':[80,52,38,44,39,49,50,56,62,42,54,59,35,35,32,31,37,43,48,47,38,71,56,53],'Jn':[51,25,36,54,47,71,53,59,41,42,57,50,38,31,27,33,26,40,42,31,25]}
assert [sum(v) for v in VERSES.values()]==[1071,678,1151,879]
P=places(anc);ids={p['id'] for p in P}
for p in P: p['x'],p['y']=[round(c,1) for c in xy(p['ll'])]
A={r[0]:r[1:] for r in rows('sobre.txt')};assert set(A)==ids,set(A)^ids
for p in P: p['o'],p['txt']=[x for x in A[p['id']][0].split(';') if x],A[p['id']][1]
S=[]
for ref,l,c,t in rows('escenas.txt'):
    b,r=ref.split();ch,v=map(int,r.split(':'));assert (l in ids or l=='') and c in 'DITX' and v<=VERSES[b][ch-1],ref
    S.append([b,ch,v,l,c,t])
order=[(list(VERSES).index(s[0]),s[1],s[2]) for s in S];assert order==sorted(set(order)),[a for a,b in zip(order,sorted(set(order))) if a!=b][:3]
EN={'Matt':'Mt','Mark':'Mc','Luke':'Lc','John':'Jn'}
ob=openbible(anc);M={};known=dict(rows('menciones.txt'));skip=set()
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
R=json.load(open(raw+'/routes.json',encoding='utf-8'));sc={f'{s[0]} {s[1]}:{s[2]}' for s in S}
for t in R['viajes']: assert set(t['sc'])<=sc,t['id']
out=dict(w=W,h=H,versiculos=VERSES,lugares={p['id']:{k:p[k] for k in('n','t','s','hoy','nota','x','y','ll','o','txt')} for p in P},escenas=S,menciones=M,lecturas=G,propias=extra,**R)
f=os.path.join(D,'..','web','data.js');open(f,'w',encoding='utf-8',newline='\n').write('window.DATA='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print('scenes',len(S),{c:sum(s[4]==c for s in S) for c in 'DITX'},'data.js',os.path.getsize(f)//1024,'KB')
# Scenes whose own verses name a place we have: list where our place differs, for review.
idx={b:i for i,b in enumerate(VERSES)};pos=lambda b,c,v:(idx[b],c,v)
for i,s in enumerate(S):
    a=pos(*s[:3]);z=pos(*S[i+1][:3]) if i+1<len(S) else (9,)
    n={x for k,L in M.items() for x in L if a<=pos(k.split()[0],*map(int,k.split()[1].split(':')))<z}
    if s[4]=='D' and not n: print('  D without a named place:',*s[:3],s[3],s[5])
