"""Readers for the hand-written tables in data/."""
import json,os
D=os.path.join(os.path.dirname(__file__),'..','data')
def rows(f): return [[c.strip() for c in l.rstrip('\n').split('|')] for l in open(os.path.join(D,f),encoding='utf-8') if l.strip() and l[0]!='#']
def openbible(p): return {j['friendly_id']:j for j in map(json.loads,open(p,encoding='utf-8'))}
def places(anc):
    ob=openbible(anc);o=[]
    for i,n,t,w,s,hoy,nota in rows('lugares.txt'):
        try: ll=[float(c) for c in w.split(',')]
        except ValueError: ll=[float(c) for c in ob[w]['identifications'][0]['resolutions'][0]['lonlat'].split(',')]
        o.append(dict(id=i,n=n,t=t,ll=ll,s=s,hoy=hoy,nota=nota))
    for i,n,t,w,s,hoy,otros,txt,pas in (r for r in rows('biblia.txt') if len(r)==9):
        try: ll=[float(c) for c in w.split(',')]
        except ValueError: ll=[float(c) for c in ob[w]['identifications'][0]['resolutions'][0]['lonlat'].split(',')]
        o.append(dict(id=i,n=n,t=t,ll=ll,s=s,hoy=hoy,nota='',o=[x for x in otros.split(';') if x],txt=txt,at=1))
    assert len({p['id'] for p in o})==len(o)
    return o
def clave(k):
    """Stable id of a place that comes from nombres.txt: saved places on people's phones depend on it."""
    return 'b-'+''.join(c if c.isalnum() else '-' for c in k.lower().replace('’','')).strip('-')
def nombres():
    N={}
    for r in rows('nombres.txt'): N[r[0]]=r[1:]
    return N
def propios(ob):
    """Every place by id, main ones first, and the place each OpenBible id belongs to."""
    P={};suyos={}
    s={r[0]:[x for x in r[1].split(';') if x] for r in rows('sobre.txt')}
    for i,n,t,w,*_ in rows('lugares.txt'):
        P[i]=dict(n=n,o=s.get(i,[]))
        if w in ob: suyos[w]=i
    for r in rows('biblia.txt'):
        if len(r)!=9: continue
        P[r[0]]=dict(n=r[1],o=[x for x in r[6].split(';') if x])
        if r[3] in ob: suyos[r[3]]=r[0]
    por={p['n']:i for i,p in reversed(P.items())}
    for r in rows('menciones.txt'):
        if r[0] in ob and r[1] in por: suyos.setdefault(r[0],por[r[1]])
    N=nombres()
    for k,(n,o,txt) in N.items():
        if n[0] not in '=>': P[clave(k)]=dict(n=n,o=[x for x in o.split(';') if x and x!=n],txt=txt,ob=k,nuevo=1);suyos[k]=clave(k)
    for k,(n,o,txt) in N.items():
        if n[0] in '=>':
            i=n[1:] if n[0]=='=' else suyos[n[1:]]
            suyos[k]=i;P[i]['o']+=[x for x in o.split(';') if x and x not in P[i]['o'] and x!=P[i]['n']]
    return P,suyos
