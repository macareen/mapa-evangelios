"""The chapters of the text published at vatican.va: page, number of verses, and where each verse starts, so that a
link opens on it.
usage: anclas.py folder_with_the_text > data/anclas.txt
The folder has books.json ([[book, [[chapter, page], …]], …], in the order of that site) and the pages. The text is
copyrighted: only the names of the marks are written out, one per verse. "-" is a verse without a mark (the link then
opens on the one before); "." is a number the chapter does not have, as in the Greek parts of Daniel."""
import sys,os,re,json,html
from text import ABR,LIBROS
T=sys.argv[1]
COMB={'Obad+Jonah':('Obad','Jonah'),'Jude+Rev':('Jude','Rev')}
# The last verses of these chapters are printed there without their number.
FIN={'Ex 16':36,'Nm 22':41,'1Sm 4':22,'Is 19':25,'Jr 22':30,'Job 24':25,'Esd 1':11}
C={}
for k,g in json.load(open(os.path.join(T,'books.json'))):
    n=last=0
    for c,f in g:
        f=f.replace('__','_')
        if k in COMB:
            # Abdías and Judas have one unnumbered chapter (0); otherwise the first book ends where the numbers restart.
            if last and c<=last or c and g[0][0]==0: n=1
            C[COMB[k][n],c or 1]=f;last=c
        elif k=='EpJ': C['DanG' if c else k,c or 1]=f
        elif k=='Titus+Phlm': C['Titus',c]=f
        elif k=='Heb' and not c: C['Phlm',1]=f # Filemón is listed there as the start of Hebreos
        elif c or len(g)==1: C[k,c or 1]=f
print('# capítulo | página | marca de cada versículo. Sale de tools/anclas.py; no se edita a mano')
sin=[]
for b,_ in LIBROS:
    for c in sorted(c for k,c in C if k==b):
        f=C[b,c];t=open(os.path.join(T,f),encoding='latin1').read();t=t[max(t.find('class=Capitulo'),0):];o={};v=0
        for m in re.finditer(r'<p class=MsoNormal[^>]*>(?:\s|<(?!a\b)[^>]*>)*(?:<a name=(\w+)[^>]*>\s*)?(\d+)\b',t,re.I):
            # A line such as "2 Cro 3.1-9" points to a parallel passage; its number is not a verse.
            if re.match(r'\d+ [A-Z]\w+\.? \d+\.\d',' '.join(re.sub('<[^>]+>','',html.unescape(t[m.start():t.find('</p>',m.start())])).split())): continue
            i=int(m[2])
            # This Bible prints a few verses out of order (Job 24 and 26), so a number not seen yet may come late.
            if i<=v+12 and i not in o or not v: v=max(v,i);o[i]=m[1] or '-'
        ini=min(o);l=['.' if i<ini else o.get(i,'-') for i in range(1,max(v,FIN.get(f'{ABR[b]} {c}',0))+1)]
        sin+=[f'{ABR[b]} {c}:{i}' for i,x in enumerate(l,1) if x=='-'] if o else []
        print(f'{ABR[b]} {c}|{f[1:-4]}|'+' '.join(l))
print('sin marca',len(sin),sin,file=sys.stderr)
