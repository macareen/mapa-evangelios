"""The Gospel of each day, from the liturgical calendar of the Conferencia Episcopal Argentina.
usage: lecturas.py calendario-2026.txt calendario-2027.txt … > data/lecturas.txt
Each file is the text of the PDF for one year (pdftotext -layout). Only the references are written out.
When a memorial only suggests its own readings ("optativas"), the reading of the weekday is used."""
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
    r=re.sub(r'\s*[—–]\s*(?=\d+, ?\d)',' a ',r);return LIB[q[1]]+' '+re.sub(r', ',',',r)
def evangelios(L):
    # A canticle taken from Luke (C.R.) is the psalm, not the Gospel.
    o=[]
    for l in L:
        if re.match('Misa vespertina',l) and o: break
        if re.search('optativas',l): o.append('optativas')
        if 'o de la feria:' in l: o=[]
        if EV.search(l) and not re.match(r'[CS]\.R\.',l): o.append(cita(l))
    return [x for x in o if x!='optativas']
def lecturas(D):
    o={}
    for d,L in D.items():
        t=' '.join(L);g=evangelios(L)
        if 'SOLEMNE VIGILIA PASCUAL' in t: o[sabado]=g[0];g=g[1:]   # the Vigil is the Mass of Saturday
        elif 'DE RAMOS EN LA PASIÓN' in t: g=g[1:]                  # the first one is for the procession
        elif 'MISA CRISMAL' in t: g=g[1:]                           # the Lord's Supper
        elif 'NATIVIDAD DEL SEÑOR' in L: g=g[2:]                    # night, dawn and day: see lecturas-propias.json
        o[d]=g[0] if g else None;sabado=d
    return o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    o={}
    for f in sys.argv[1:]: o|=lecturas(dias(f))
    assert all(o.values()),[d for d,r in o.items() if not r]
    print('# día | Evangelio. Sale de tools/lecturas.py; no se edita a mano')
    for d in sorted(o): print(d+'|'+o[d])
