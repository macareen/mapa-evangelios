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
