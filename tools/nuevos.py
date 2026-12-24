"""The places of data/nombres.txt, ready for the map: text, where it is today, how sure we are.
usage: nuevos.py ANCIENT.jsonl COUNTRIES.json   (prints them for review)"""
import sys,os,re,json,math
sys.path.insert(0,os.path.dirname(__file__))
from text import *
from geo import km
JER=(35.234,31.777)
TIPOS=[('gate','Puerta de Jerusalén'),('campsite','Parada de Israel en el desierto'),('region','Región'),('river','Río o arroyo'),('body of water','Agua'),('spring','Fuente de agua'),('valley','Valle'),('mountain','Monte'),('hill','Colina'),('island','Isla'),('settlement','Pueblo')]
# What to say of a place that is only a name in a list: which list it is in. chapter, first verse, last verse, text
LISTAS=[l.split('|') for l in """Josh 15|1|12|Lugar en el límite del territorio de la tribu de Judá.
Josh 15|13|63|Pueblo de la tribu de Judá.
Josh 16|1|10|Lugar en el territorio de la tribu de Efraím.
Josh 17|1|18|Lugar en el territorio de la tribu de Manasés.
Josh 18|1|28|Lugar en el territorio de la tribu de Benjamín.
Josh 19|1|9|Pueblo de la tribu de Simeón.
Josh 19|10|16|Lugar en el territorio de la tribu de Zabulón.
Josh 19|17|23|Lugar en el territorio de la tribu de Isacar.
Josh 19|24|31|Lugar en el territorio de la tribu de Aser.
Josh 19|32|39|Lugar en el territorio de la tribu de Neftalí.
Josh 19|40|51|Lugar en el territorio de la tribu de Dan.
Josh 13|1|14|Lugar nombrado en el reparto de la tierra prometida.
Josh 13|15|23|Pueblo de la tribu de Rubén, al este del Jordán.
Josh 13|24|28|Pueblo de la tribu de Gad, al este del Jordán.
Josh 11|1|23|Lugar nombrado en las conquistas de Josué.
Josh 21|1|45|Ciudad que se les dio a los levitas.
1Chr 6|1|81|Ciudad que se les dio a los levitas.
Num 33|1|49|Parada de Israel en el desierto, camino a la tierra prometida.
Num 21|1|35|Lugar por donde pasó Israel camino a la tierra prometida.
Num 32|1|42|Pueblo al este del Jordán, donde se instalaron tribus de Israel.
1Kgs 4|1|34|Lugar de uno de los distritos del reino de Salomón.
Ezra 2|1|70|Lugar de donde volvieron israelitas después del destierro en Babilonia.
Neh 11|1|36|Pueblo donde vivieron israelitas al volver del destierro en Babilonia.
1Chr 2|1|55|Lugar nombrado en la lista de los descendientes de Judá.
1Chr 4|1|23|Lugar nombrado en la lista de los descendientes de Judá.
1Chr 4|24|43|Pueblo de la tribu de Simeón.
1Chr 5|1|26|Lugar donde vivieron tribus de Israel, al este del Jordán.
1Chr 7|1|40|Lugar en el territorio de la tribu de Efraím.
1Chr 8|1|40|Pueblo de la tribu de Benjamín.
1Sam 30|26|31|Pueblo al que David le mandó regalos.
2Sam 23|8|39|Pueblo de uno de los guerreros del rey David.
1Chr 11|10|47|Pueblo de uno de los guerreros del rey David.
1Chr 12|1|40|Pueblo de uno de los guerreros del rey David.
1Chr 27|1|34|Pueblo de uno de los hombres del rey David.
2Chr 28|18|18|Pueblo que los filisteos le quitaron al rey Ajaz.
Jer 48|1|47|Pueblo de Moab, nombrado en una profecía de Jeremías.
Isa 15|1|9|Pueblo de Moab, nombrado en una profecía de Isaías.
Judg 7|22|22|Lugar hasta donde huyeron los madianitas que venció Gedeón.
Judg 1|1|36|Pueblo donde siguieron viviendo los cananeos.""".split('\n')]
HOY=[(r'(.*) Rivers?$',r'Río \1'),(r'^Mount(?:ain)?s? (?:of )?(.*)',r'Monte \1'),(r'^Valley of (.*)',r'Valle de \1'),(r'(.*) Valley$',r'Valle \1'),(r'(.*) Island$',r'Isla \1'),(r'^Gulf of (.*)',r'Golfo de \1'),(r'^Tel el (.*)',r'Tell el \1')]
def traducir(n,T):
    n=n.strip()
    if n in T: return T[n]
    for a,b in HOY:
        if re.match(a,n): return re.sub(a,b,n)
    return n
def dentro(f,p):
    x,y=p;r=False
    for a,b in f:
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: r=not r
    return r
class Paises:
    def __init__(s,f):
        s.L=[]
        for q in json.load(open(f,encoding='utf-8'))['features']:
            g=q['geometry'];A=[r for p in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]) for r in p]
            X=[c[0] for r in A for c in r];Y=[c[1] for r in A for c in r]
            if min(X)<60 and max(X)>-12 and max(Y)>10: s.L.append((q['properties']['NAME_ES'],min(X),max(X),min(Y),max(Y),[e for r in A for e in zip(r,r[1:])]))
    def de(s,p):
        if km(p,JER)<2.5: return 'Jerusalén'
        # A harbour can fall just off the coast: look a few km around it.
        n=''
        for r in(0,.05,.12):
            for u,w in((r,0),(-r,0),(0,r),(0,-r)):
                q=(p[0]+u,p[1]+w);n=n or next((n for n,a,b,c,d,E in s.L if a<=q[0]<=b and c<=q[1]<=d and dentro(E,q)),'')
        if n in('Israel','Siria') and 35.64<p[0]<35.88 and 32.7<p[1]<33.32: return 'los Altos del Golán'
        if n=='Palestina': return 'la Franja de Gaza' if p[0]<34.7 else 'Cisjordania (Palestina)'
        return 'Chipre' if 'Chipre' in n else n
def rumbo(p):
    """Distance and direction from Jerusalén, the one place every reader can picture."""
    d=km(p,JER)
    if d>400 or d<2.5: return ''
    if d<4: return 'al lado de Jerusalén'
    a=math.degrees(math.atan2((p[0]-JER[0])*math.cos(math.radians(31.8)),p[1]-JER[1]))%360
    r=['norte','noreste','este','sudeste','sur','sudoeste','oeste','noroeste'][round(a/45)%8]
    return f"a unos {round(d) if d<20 else round(d/5)*5} km al {r} de Jerusalén"
def nuevos(anc,paises):
    ob=openbible(anc);P,suyos=propios(ob);Q=Paises(paises);T=dict(rows('hoy.txt'));o=[];orden=[k for k,_ in TIPOS]
    nombre=lambda k:P[suyos[k]]['n'] if k in suyos else None
    porid={j['id']:k for k,j in ob.items()}
    for i,p in P.items():
        if 'nuevo' not in p: continue
        j=ob[p['ob']];a=j['identifications'][0];z=(a.get('resolutions')or[{}])[0];d=a.get('description','');ty=j['types']
        sc=(a.get('score')or{}).get('time_total')or 0;ll=[round(float(c),4) for c in z['lonlat'].split(',')] if z.get('lonlat') and a.get('id_source')!='special' else None
        q=dict(id=i,n=p['n'],o=p['o'],m=1,t='r' if ty[0]=='region' and 'settlement' not in ty else 'a' if ty[0] in('river','body of water') else 'p')
        tx=p['txt']
        if not tx:
            v=j['verses'][0]['osis'].split('.');tx=next((t for c,x,y,t in LISTAS if c==f'{v[0]} {v[1]}' and int(x)<=int(v[2])<=int(y)),'')
            if not tx: print('  sin texto:',p['ob'],v,file=sys.stderr)
        q['txt']=tx
        tag=re.search(r'<(modern|ancient) id="([^"]+)">(.*?)</\1>',d);otro=tag and tag[1]=='ancient' and nombre(porid.get(tag[2]))
        resto=re.sub(r'<(modern|ancient) id="[^"]+">.*?</\1>','<>',d)
        nm=otro or (traducir(tag[3],T) if tag else '')
        if ll:
            pais=Q.de(ll);en=f'en {pais}' if pais else '';ru=rumbo(ll)
            m=re.match(r'(?:within|about) (\d+)',resto)
            if resto=='<>' and tag[1]=='modern': base=nm
            elif resto.startswith('another name for'): base=f'El mismo lugar que {nm}' if otro!=p['n'] else nm
            elif resto.startswith('along'): base=f'Zona de {nm}'
            elif resto.startswith('in ') and otro: base=f'En la zona de {nm}' if j['types'][0]!='gate' else ''
            elif m or resto.startswith('region') : base=f'Cerca de {nm}'
            elif resto=='<>': base=''
            else: base=''
            if pais=='Jerusalén' and (nm=='Jerusalén' or not base): base='';en='en Jerusalén'
            if any(re.search(rf'(\(|de |en |al sur de |del ){x}\b',base) for x in('Grecia','Turquía','Libia','Creta','Lesbos','Atenas','Mar Negro','Roma')) or base.endswith('norte de Grecia'): en=''
            L=[x for x in(base,en,ru) if x] or ['Lugar en el mar']
            s='s' if sc>=600 else 'd' if sc>=250 else 'm'
            hoy=', '.join(L);hoy=hoy[0].upper()+hoy[1:]
            if s=='m': hoy='No se sabe. Quizás '+(hoy if base and not re.match('El |En |Cerca|Zona',base) else hoy[0].lower()+hoy[1:])
            if q['t']=='r': s='r' if s!='m' else 'm'
            if '='+i in T: hoy=T['='+i]
            q.update(ll=ll,s=s,hoy=hoy)
        else:
            q.update(s='m',hoy='Nadie sabe dónde quedaba' if d=='unknown location' else 'No se sabe dónde quedaba, ni si era el nombre de un lugar')
        o.append(q)
    for i,n,otros,txt,w,s,ty,hoy in rows('otros.txt'):
        q=dict(id='o-'+i,n=n,o=[x for x in otros.split(';') if x],m=1,t=ty,txt=txt)
        if w: ll=[float(c) for c in w.split(',')];q.update(ll=ll,s='r' if ty=='r' else s,hoy=', '.join(x for x in(hoy,rumbo(ll)) if x))
        else: q.update(s='m',hoy=hoy)
        o.append(q)
    return o
if __name__=='__main__':
    import collections
    L=nuevos(*sys.argv[1:3]);print(len(L),collections.Counter(q['s'] for q in L),sum('ll' not in q for q in L))
    ing=re.compile(r'\b(the|of|between|and|Hill|Hills|Mount|River|Sea|Lake|Spring|near|Pass|Ridge|Plain|Bay|Desert|Island|region|City|Gate|Cape|Oasis|mountains?|west|east|north|south\w*|North\w*|South\w*|East\w*|West\w*)\b')
    for q in L:
        if ing.search(q['hoy']): print('ingles',q['id'],q['hoy'])
    for q in L[::23]: print(q['n'],'|',q['txt'],'|',q['hoy'],q['s'])
