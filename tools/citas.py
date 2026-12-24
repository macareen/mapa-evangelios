"""Where each place is named, in the numbering of El Libro del Pueblo de Dios.
usage: citas.py ancient.jsonl folder_with_the_text > data/citas.txt   (misses go to stderr)
OpenBible follows the English numbering, so every reference is confirmed by finding the
Spanish name in the text, moving to a nearby verse when the numbering differs. The text itself
is copyrighted: only the references are written out."""
import sys,os,re,json,html,collections,unicodedata,difflib
from text import openbible,nombres,propios,rows
anc,T=sys.argv[1:3];ob=openbible(anc)
COMB={'Obad+Jonah':('Obad','Jonah'),'Titus+Phlm':('Titus','Phlm'),'Jude+Rev':('Jude','Rev')}
def leer(f):
    t=open(os.path.join(T,f),encoding='latin1').read();i=t.find('class=Capitulo');t=t[max(i,0):]
    o={};v=0
    for a,p in re.findall(r'<p class=(\w+)[^>]*>(.*?)</p>',t,re.S|re.I):
        if a.lower()!='msonormal': continue
        p=' '.join(html.unescape(re.sub('<[^>]+>','',p)).split());m=re.match(r'(\d+)\s*(.*)',p)
        if m and v<int(m[1])<=v+12: v=int(m[1]);p=m[2]
        if v: o[v]=(o.get(v,'')+' '+p).strip()
    return o
B={}
def poner(b,c,f):
    if os.path.exists(os.path.join(T,f)): B.setdefault(b,{})[c]=leer(f)
for k,g in json.load(open(os.path.join(T,'books.json'))):
    if k in COMB:
        # Abdías and Judas have one unnumbered chapter (0) and the next book starts at 1; elsewhere the
        # first book ends where the numbering restarts.
        n=0;last=0
        for c,f in g:
            if last and c<=last or c and g[0][0]==0: n=1
            poner(COMB[k][n],c or 1,f);last=c
    elif k=='EpJ':
        # The letter of Jeremías has one unnumbered chapter; the Greek parts of Daniel follow it.
        for c,f in g: poner('DanG' if c else k,c or 1,f)
    else:
        for c,f in g:
            if c: poner(k,c,f)
def llano(s): return ''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))
TIPO=r'^(Monte|Montes|Montaña de|Montañas de|Río|Desierto de|Desierto del|Valle de|Torrente de|Torrente|Región de|País de|Fuente de|Ciudad de|Pozo de|Llanura de|Colina de|Peñasco|Tierra de|Bosque de|Bosque del|Cabo|Mar|Cuesta de|Torre de|Campo de) '
def variantes(l):
    """The names as they can be printed: without the kind of place and without our own clarification."""
    o=[]
    for x in l:
        for y in(x,re.sub(r' \(.*\)|, .*','',x)):
            for z in(y,re.sub(TIPO,'',y)):
                if z and z not in o: o.append(z)
    return o
def patron(x):
    # Spaces, accents and capitals vary inside the same Bible (Ha Arabá, Haarabá); gentilics name the place too.
    s=[re.escape(c) for c in llano(x).lower().replace(' ','')]
    return re.compile(r'(?<!\w)'+r'\s?'.join(s)+r'(?:s|itas?|nitas?)?(?!\w)')
if __name__=='__main__':
    P,suyos=propios(ob)
    refs=collections.defaultdict(dict);miss=collections.defaultdict(list);como=collections.defaultdict(collections.Counter)
    PT={i:[(x,patron(x)) for x in variantes([p['n']]+p['o'])] for i,p in P.items()}
    L={(b,c,v):(t,llano(t)) for b,q in B.items() for c,w in q.items() for v,t in w.items()}
    L={k:(t,l) for k,(t,l) in L.items() if len(t)==len(l)}|{k:(l,l) for k,(t,l) in L.items() if len(t)!=len(l)}
    def halla(i,k):
        if k not in L: return
        t,l=L[k];low=l.lower()
        for x,p in PT[i]:
            for m in p.finditer(low):
                # "la puerta de Efraím": the kind of place may be printed in lower case.
                if l[m.start()].isupper() or ' ' in x and any(c.isupper() for c in l[m.start():m.end()]): return x,t[m.start():m.end()]
    # Common words and people that look like a place name.
    OTRAS={'Jesús','Gabriel','Visión','Señor','Sión','Asiria','Irías','Camón','Anaías','Simeón','Ará'}
    def parecido(i,k):
        if k not in L: return
        w=re.findall(r'\w+',L[k][0]);best=(0,'','')
        for n in(1,2,3):
            for a in range(len(w)-n+1):
                g=' '.join(w[a:a+n])
                if g in OTRAS or not g[0].isupper() or not w[a+n-1][0].isupper(): continue
                for x,_ in PT[i]:
                    s=difflib.SequenceMatcher(None,llano(x).lower().replace(' ',''),llano(g).lower().replace(' ','')).ratio()
                    if s>best[0]: best=(s,x,g)
        return best if best[0]>=.78 else None
    SALTA=('1Chr','Neh','Num','1Kgs','Job','Lev','Joel','Ezek')
    for k,r in ob.items():
        i=suyos.get(k)
        if not i: continue
        for x in r.get('verses',[]):
            b,c,v=x['osis'].split('.')[:3];c=int(c);v=int(re.match(r'\d+',v)[0])
            if not B.get(b,{}).get(c): continue
            K=[(b,c,v)]
            for d in range(1,36 if b in SALTA else 4): K+=[(b,c,v+d),(b,c,v-d)]
            for cc in(c+1,c-1):
                q=B[b].get(cc,{});K+=[(b,cc,y) for y in(sorted(q) if cc>c else sorted(q)[::-1])[:45 if b in SALTA else 6]]
            for q in K:
                h=halla(i,q)
                if h: refs[i][q]=1;como[i,h[0]][h[1]]+=1;break
            else:
                for q in K[:3]:
                    h=parecido(i,q)
                    if h: refs[i][q]=1;como[i,h[1]]['~'+h[2]]+=1;break
                else: miss[i].append((b,c,v))
    # OpenBible has no references for these books: look for every name in them. A name shared by
    # several places goes to the one that is known only from these books, then to the main one.
    SIN=('Jdt','Tob','1Macc','2Macc','EsG','DanG','Bar','EpJ','Sir','Wis')
    rango=lambda i:0 if 'otro' in P[i] else 1 if 'nuevo' not in P[i] else 2
    NO={(r[0],x) for r in rows('citas-no.txt') for x in r[1].split(';')};DE={r[0][1:]:r[1] for r in rows('citas-no.txt') if r[0][0]=='='};dueño={}
    for i,p in P.items():
        for x in variantes([p['n']]+p['o']): dueño.setdefault(llano(x).lower(),[]).append(i)
    # Longest names first, so that "Bet Jorón" is not also read as "Jorón".
    V=sorted(((x,re.compile(r'(?<!\w)'+re.escape(x)+r'(?!\w)')) for x in dueño),key=lambda t:-len(t[0]))
    dudas=collections.defaultdict(list)
    for k,(t,l) in L.items():
        if k[0] not in SIN: continue
        low=l.lower();usado=set()
        for x,p in V:
            if x not in low: continue
            for m in p.finditer(low):
                if not l[m.start()].isupper() or usado&set(range(*m.span())): continue
                usado|=set(range(*m.span()))
                D=[i for i in dueño[x] if not {(i,'*'),(i,k[0]),(i,'%s %d:%d'%k),(x,'*'),(x,k[0]),(x,'%s %d:%d'%k)}&NO]
                D=[DE[x]] if x in DE and D else sorted(dict.fromkeys(D),key=rango)
                if not D: continue
                if len(D)>1 and rango(D[0])==rango(D[1]): dudas[x].append(('%s %d:%d'%k,D));continue
                refs[D[0]][k]=1;como[D[0],x][t[m.start():m.end()]]+=1
    json.dump(dudas,open('citas_dudas.json','w',encoding='utf-8'),ensure_ascii=False)
    O=list(B)
    for i in P:
        l=[(k,'') for k in refs.get(i,())] or [(k,'?') for k in dict.fromkeys(miss.get(i,()))]
        if l: print(i+'|'+';'.join(f'{b} {c}:{v}{s}' for (b,c,v),s in sorted(l,key=lambda t:(O.index(t[0][0]),*t[0][1:]))))
    # For the editor: how the text spells each name, and the places it was not found for.
    json.dump(dict(como=[[i,x,c.most_common()] for (i,x),c in como.items()],falta={i:[len(refs.get(i,())),l] for i,l in miss.items()}),open('citas_revisar.json','w',encoding='utf-8'),ensure_ascii=False)
    for i,l in miss.items():
        if refs.get(i): continue
        w=collections.Counter(x for k in l if k in L for x in set(re.findall(r'[A-ZÁÉÍÓÚÑ]\w+(?: (?:de )?[A-ZÁÉÍÓÚÑ]\w+)*',L[k][0])))
        print(i[-16:],P[i]['n'],len(l),'%s %d:%d'%l[0],'·'.join(x for x,_ in w.most_common(8)),sep='|',file=sys.stderr)
