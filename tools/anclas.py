"""Where each verse starts in the text published at vatican.va, so that a link opens on it.
usage: anclas.py folder_with_the_text > data/anclas.txt
The folder has the pages of the four Gospels, _PUB.HTM (Mateo 1) to _PWR.HTM (Juan 21). Only the names of the marks
are written out, one per verse; "-" is a verse without a mark (the link then opens on the one before)."""
import sys,os,re,json
D=os.path.join(os.path.dirname(__file__),'..');T=sys.argv[1]
V=json.loads(open(D+'/web/data.js',encoding='utf-8').read()[len('window.DATA='):-2])['versiculos']
def b36(n):
    s=''
    while n: n,r=divmod(n,36);s='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'[r]+s
    return s
n=int('PUB',36);falta=[]
print('# capítulo | marca de cada versículo. Sale de tools/anclas.py; no se edita a mano')
for b,l in V.items():
    for c,k in enumerate(l,1):
        t=open(os.path.join(T,f'_{b36(n)}.HTM'),encoding='latin1').read();n+=1;o={};v=0
        for m in re.finditer(r'<p class=MsoNormal[^>]*>(?:\s|<(?!a\b)[^>]*>)*<a name=(\w+)[^>]*>\s*(\d+)\s*</a>',t,re.I):
            if v<int(m[2])<=k: v=int(m[2]);o[v]=m[1]
        falta+=[f'{b} {c}:{i}' for i in range(1,k+1) if i not in o]
        print(f'{b} {c}|'+' '.join(o.get(i,'-') for i in range(1,k+1)))
print('sin marca',len(falta),falta[:40],file=sys.stderr)
