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
# OSIS code of every book in El Libro del Pueblo de Dios, with its name there.
LIBROS=[l.split('=') for l in """Gen=Génesis;Exod=Éxodo;Lev=Levítico;Num=Números;Deut=Deuteronomio;Josh=Josué;Judg=Jueces;1Sam=1 Samuel;2Sam=2 Samuel;1Kgs=1 Reyes;2Kgs=2 Reyes;Isa=Isaías;Jer=Jeremías;Ezek=Ezequiel;Hos=Oseas;Joel=Joel;Amos=Amós;Obad=Abdías;Jonah=Jonás;Mic=Miqueas;Nah=Nahúm;Hab=Habacuc;Zeph=Sofonías;Hag=Ageo;Zech=Zacarías;Mal=Malaquías;Ps=Salmos;Job=Job;Prov=Proverbios;Ruth=Rut;Song=Cantar de los Cantares;Eccl=Eclesiastés;Lam=Lamentaciones;Esth=Ester;Dan=Daniel;Ezra=Esdras;Neh=Nehemías;1Chr=1 Crónicas;2Chr=2 Crónicas;EsG=Ester (suplementos griegos);DanG=Daniel (suplementos griegos);Jdt=Judit;Tob=Tobías;1Macc=1 Macabeos;2Macc=2 Macabeos;Wis=Sabiduría;Sir=Eclesiástico;Bar=Baruc;EpJ=Carta de Jeremías;Matt=Mateo;Mark=Marcos;Luke=Lucas;John=Juan;Acts=Hechos;Rom=Romanos;1Cor=1 Corintios;2Cor=2 Corintios;Gal=Gálatas;Eph=Efesios;Phil=Filipenses;Col=Colosenses;1Thess=1 Tesalonicenses;2Thess=2 Tesalonicenses;1Tim=1 Timoteo;2Tim=2 Timoteo;Titus=Tito;Phlm=Filemón;Heb=Hebreos;Jas=Santiago;1Pet=1 Pedro;2Pet=2 Pedro;1John=1 Juan;2John=2 Juan;3John=3 Juan;Jude=Judas;Rev=Apocalipsis""".split(';')]
# Short code of each book in the passage files and in the app's links. The links people saved depend on it.
ABR=dict(zip([k for k,_ in LIBROS],"""Gn Ex Lv Nm Dt Jos Jue 1Sm 2Sm 1Re 2Re Is Jr Ez Os Jl Am Abd Jon Miq Nah Hab Sof Ag Zac Mal Sal Job Prov Rut Cant Ecl Lam Est Dn Esd Neh 1Cr 2Cr EstG DnG Jdt Tob 1Mac 2Mac Sab Eclo Bar CJr Mt Mc Lc Jn Hch Rom 1Cor 2Cor Gal Ef Flp Col 1Tes 2Tes 1Tim 2Tim Tit Flm Heb Sant 1Pe 2Pe 1Jn 2Jn 3Jn Jds Ap""".split()));assert len(ABR)==len(LIBROS)==len(set(ABR.values()))
ESCENAS=['escenas-at1.txt','escenas-at2.txt','escenas-at3.txt','escenas-sal.txt','escenas-at4.txt','escenas.txt','escenas-nt.txt']
def capitulos():
    """{book: [[page at vatican.va, first verse, last verse, marks] or None]}, from anclas.txt."""
    o={}
    for r,pag,m in rows('anclas.txt'):
        b,c=r.split();l=o.setdefault(b,[]);m=m.split();n=next(i for i,x in enumerate(m) if x!='.')
        l+=[None]*(int(c)-1-len(l));l.append([pag,n+1,len(m),' '.join(m[n:])])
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
    for i,n,o,txt,*_ in rows('otros.txt'): P['o-'+i]=dict(n=n,o=[x for x in o.split(';') if x],txt=txt,otro=1)
    return P,suyos
