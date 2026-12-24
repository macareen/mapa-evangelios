"""The Gospel of each day, from the liturgical calendar of the Conferencia Episcopal Argentina.
usage: lecturas.py calendario-2026.txt calendario-2027.txt … > data/lecturas.txt
Each file is the text of the PDF for one year (pdftotext -layout). Only the references are written out.
When a memorial only suggests its own readings ("optativas"), the reading of the weekday goes first.
The other readings that can be chosen follow, each with a name. Short forms of the same passage are left out,
and so are the evening Masses that belong to the next day."""
import sys,re
MES='ENERO FEBRERO MARZO ABRIL MAYO JUNIO JULIO AGOSTO SEPTIEMBRE OCTUBRE NOVIEMBRE DICIEMBRE'.split()
LIB={'Mateo':'Mt','Marcos':'Mc','Lucas':'Lc','Juan':'Jn'}
EV=re.compile(r'(?<!\d )\b(Mateo|Marcos|Lucas|Juan) (\d+, ?\d.*)')
def dias(f):
    """Lines of each day: {'2027-01-06': [...]}"""
    t=open(f,encoding='utf-8').read().replace('\f','\n');y=re.search(r'AÑO LITÚRGICO (\d{4})|ENERO (\d{4})',t);y=int(y[1] or y[2]);o={};m=d=None
    for l in map(str.strip,t.splitlines()):
        if re.fullmatch(f"({'|'.join(MES)})( {y})?",l): m=MES.index(l.split()[0])+1;d=None
        elif m and (q:=re.match(r'(\d{1,2})o? +(LUNES|MARTES|MI[ÉE]RCOLES|JUEVES|VIERNES|S[ÁA]BADO|DOMINGO)\b',l)): d=f'{y}-{m:02}-{int(q[1]):02}';o.setdefault(d,[])
        elif d and l: o[d].append(l)
    return o
def cita(l):
    q=EV.search(l);r=re.sub(r' o (bien|de la feria)\b.*','',q[2]).strip(' .')
    r=re.sub(r'\s*[—–]\s*(?=\d+, ?\d)',' a ',r);return LIB[q[1]]+' '+re.sub(r', ',',',r).replace('; ',' y ')
def evangelios(L):
    # A canticle taken from Luke (C.R.) is the psalm, not the Gospel.
    o=[]
    for l in L:
        if re.match('Misa vespertina',l) and o: break
        if re.search('optativas',l): o.append('optativas')
        if 'o de la feria:' in l: o=[]
        if EV.search(l) and not re.match(r'[CS]\.R\.',l): o.append(cita(l))
    return [x for x in o if x!='optativas']
def nombre(L):
    """The memorial of the day, as printed above its Mass."""
    i=next(i for i,l in enumerate(L) if l.startswith('Misa'))
    n=[re.sub(r' *- *(Blanco|Rojo|Verde|Morado)$','',l) for l in L[1:i] if l[0]!='[' and not l.startswith('Por la')]
    return re.sub('^La ','',re.sub('^Bienaventurada Virgen María','Virgen',n[0])).split(',')[0]
def otras(L):
    """The other readings of the same Mass: [name, reference]"""
    o=[];memoria=False
    for l in L:
        if l.startswith('Misa vespertina') and o: break
        if 'optativas' in l: memoria=True
        if 'o de la feria:' in l: memoria=False
        if re.match(r'[CS]\.R\.',l) or not EV.search(l): continue
        if memoria: o.append((nombre(L),cita(l)))
        for q in re.finditer(r'(o bien|o de la feria|se puede leer) (?=(?:Mateo|Marcos|Lucas|Juan) )([^,]+, ?[\d.a-z-]*\d[a-z]?)',l):
            o.append((nombre(L) if memoria else {'o bien':'O también','o de la feria':'Lectura del día común'}.get(q[1],'Misa de la tarde'),cita(q[2])))
        # "Juan 20, 19-23 o bien 15, 26-27; 16, 12-15": another chapter of the same book.
        a=EV.search(l);q=re.search(r'o bien ((\d+), ?\d.*)',a[2])
        if q and q[2]!=a[2].split(',')[0]: o.append(('O también',cita(a[1]+' '+q[1])))
    return o
def lecturas(D):
    o={}
    for d,L in D.items():
        t=' '.join(L);g=evangelios(L)
        if 'SOLEMNE VIGILIA PASCUAL' in t: o[sabado]=[g[0],[]];g=g[1:]   # the Vigil is the Mass of Saturday
        elif 'DE RAMOS EN LA PASIÓN' in t: g=g[1:]                  # the first one is for the procession
        elif 'MISA CRISMAL' in t: g=g[1:]                           # the Lord's Supper
        elif 'NATIVIDAD DEL SEÑOR' in L: g=g[2:]                    # night, dawn and day: see lecturas-propias.json
        o[d]=[g[0],[] if 'DE RAMOS EN LA PASIÓN' in t else otras(L)] if g else None;sabado=d
    return o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    o={}
    for f in sys.argv[1:]: o|=lecturas(dias(f))
    assert all(o.values()),[d for d,r in o.items() if not r]
    print('# día | Evangelio | otras lecturas posibles (nombre=cita). Sale de tools/lecturas.py; no se edita a mano')
    for d in sorted(o): print('|'.join([d,o[d][0]]+[';'.join(map('='.join,o[d][1]))]*bool(o[d][1])))
