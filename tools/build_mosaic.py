"""Mosaic map: soft land pictures, outlines and the tile texture. Usage: python build_mosaic.py RAW_DIR
RAW_DIR has tiles/X_Y.png (Terrarium zoom 9), ne/*.json (Natural Earth 10m) and mundo-entonces.webp (build_world.py)."""
import sys,json,glob,os,math
import numpy as np
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
from geo import *
raw=sys.argv[1];web=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','web')+os.sep
n=512
f=[tuple(map(int,os.path.basename(p)[:-4].split('_'))) for p in glob.glob(raw+'/tiles/*.png')]
x0,y0=min(a for a,_ in f),min(b for _,b in f);x1,y1=max(a for a,_ in f),max(b for _,b in f)
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x,y in f:
    t=np.asarray(Image.open(f'{raw}/tiles/{x}_{y}.png').convert('RGB')).astype(np.float32)
    M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
# Land near the Gospels, one picture per look
W,HH=2210,1840;w,h=1105,920
X=(np.arange(w)+.5)*W/w;Y=(np.arange(h)+.5)*HH/h;lon=LON0+X/(SQ*K);lat=LAT1-Y/K
px=((lon+180)/360*n-x0)*256-.5;py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-y0)*256-.5
E=N.map_coordinates(M,np.meshgrid(py,px,indexing='ij'),order=1,mode='nearest');G=N.gaussian_filter(E,2.2)
gy,gx=np.gradient(G);sh=np.clip(1-(gx*.7+gy*.7)*.0032,.86,1.08)
PAL={'':['#DCCFA0','#EADDB6','#F0E3C4','#EACDA0','#DDB488'],'-hoy':['#D3DCCB','#E6EADF','#EEEFE8','#E2E2D8','#D3D2C8']}
for suf,p in PAL.items():
    cs=np.array([[int(c[i:i+2],16) for i in(1,3,5)] for c in p],float)
    col=np.stack([np.interp(G,[-430,0,350,700,1100],cs[:,k]) for k in range(3)],2)*sh[...,None]
    Image.fromarray(col.clip(0,255).astype('uint8')).save(web+f'tierra{suf}.webp',quality=72,method=6)
a0,a1,b0,b1=MUNDO;D=[*xy((a0,b1)),(a1-a0)*SQ*K,(b1-b0)*K];im=Image.open(raw+'/mundo-entonces.webp').convert('RGB');im.thumbnail((900,900))
g=np.asarray(im).astype(float);sat=g[...,2]-g[...,0];land=(sat<0).astype(float);lum=g.mean(2);ds=N.gaussian_filter(lum*land,3)/np.maximum(N.gaussian_filter(land,3),.02)
t=np.clip((ds-ds[land>0].mean())/60,-1,1)
for suf,q in(('',((240,236,221),(228,218,184),(196,176,140))),('-hoy',((240,241,236),(228,231,221),(200,202,192)))):
    c=np.stack([np.interp(-t,[-1,0,1],k) for k in zip(*q)],2);Image.fromarray(c.clip(0,255).astype('uint8')).save(web+f'tierra-mundo{suf}.webp',quality=70,method=6)
def simp(P,e):
    P=np.asarray(P);keep=np.zeros(len(P),bool);keep[[0,-1]]=1;st=[(0,len(P)-1)]
    while st:
        i,j=st.pop()
        if j<=i+1: continue
        a,b=P[i],P[j];q=P[i+1:j]-a;v=b-a;L=np.hypot(*v);d=abs(q[:,0]*v[1]-q[:,1]*v[0])/L if L>1e-9 else np.hypot(q[:,0],q[:,1])
        m=d.argmax()
        if d[m]>e: m+=i+1;keep[m]=1;st+=[(i,m),(m,j)]
    return P[keep]
def rings(name,poly,box,e,mn,sel=lambda p:True):
    out=''
    for ft in json.load(open(f'{raw}/ne/{name}.json',encoding='utf-8'))['features']:
        g=ft['geometry']
        if not g or not sel(ft['properties']): continue
        c=g['coordinates'];rs=([r for pl in([c] if g['type']=='Polygon' else c) for r in pl] if poly else ([c] if g['type']=='LineString' else c))
        for r in rs:
            P=np.array([xy(a) for a in r])
            if P[:,0].max()<box[0] or P[:,0].min()>box[2] or P[:,1].max()<box[1] or P[:,1].min()>box[3]: continue
            if poly: P=np.c_[P[:,0].clip(box[0]-500,box[2]+500),P[:,1].clip(box[1]-500,box[3]+500)]
            P=simp(P,e)
            if len(P)<(4 if poly else 2) or np.ptp(P,0).max()<mn: continue
            out+='M'+'L'.join(f'{a:.1f} {b:.1f}' if e<2 else f'{a:.0f} {b:.0f}' for a,b in P)+('Z' if poly else '')
    return out
jor=lambda p:'Jordan' in str(p.get('name_en') or p.get('name'));big=lambda p:any(k in str(p.get('name_en') or p.get('name')) for k in('Jordan','Nile','Euphrates','Tigris'))
X_,Y_,A,B=D;near=(0,0,W,HH);wd=(X_,Y_,X_+A,Y_+B);fr=lambda b:f'M{b[0]-900:.0f} {b[1]-900:.0f}H{b[2]+900:.0f}V{b[3]+900:.0f}H{b[0]-900:.0f}Z'
V={'near':{'sea':fr(near)+rings('ne_10m_land',1,near,.35,6),'lak':rings('ne_10m_lakes',1,near,.35,6),'rio':rings('ne_10m_rivers_lake_centerlines',0,near,.35,2,jor)},
'far':{'sea':fr(wd)+rings('ne_10m_land',1,wd,8,90),'lak':rings('ne_10m_lakes',1,wd,8,120),'rio':rings('ne_10m_rivers_lake_centerlines',0,wd,8,50,big)}}
with open(web+'lineas.js','w',encoding='utf-8',newline='\n') as o:
    o.write('// Coast, lakes and rivers as outlines (Natural Earth, public domain), drawn as rows of tiles by mosaico.js.\nconst LINEAS = '+json.dumps(V)+';\n')
# Seamless tile texture: transparent, grout plus a tint per tile
S=768;n=60;p=S/n;rg=np.random.default_rng(5)
f=lambda:N.gaussian_filter(rg.normal(size=(S,S)),95,mode='wrap')
a,b=f(),f();th=np.arctan2(a/a.std(),b/b.std())/2*.9
g=(np.arange(n)+.5)*p;P=np.stack(np.meshgrid(g,g,indexing='ij'),-1).reshape(-1,2)+rg.uniform(-3,3,(n*n,2))
yy,xx=np.mgrid[:S,:S];pix=np.c_[yy.ravel(),xx.ravel()].astype(float)
wr=lambda d:(d+S/2)%S-S/2
def assign(P):
    _,ix=cKDTree(P%S,boxsize=S).query(pix,k=7);q=(P%S).astype(int)%S;t=th[q[:,0],q[:,1]][ix]
    dy=wr(pix[:,0,None]-P[ix,0]);dx=wr(pix[:,1,None]-P[ix,1]);c,s=np.cos(t),np.sin(t)
    m=np.maximum(abs(dx*c+dy*s),abs(-dx*s+dy*c));o=np.argsort(m,1);r=np.arange(len(ix))
    return ix[r,o[:,0]],m[r,o[:,0]],m[r,o[:,1]],dy[r,o[:,0]],dx[r,o[:,0]]
for _ in range(16):
    l,_,_,dy,dx=assign(P);c=np.maximum(np.bincount(l,minlength=len(P)),1)
    P[:,0]+=np.bincount(l,dy,len(P))/c;P[:,1]+=np.bincount(l,dx,len(P))/c
l,a,b,_,_=assign(P);gr=1-np.clip((b-a-.7)/1.4,0,1).reshape(S,S)
j=rg.normal(0,1,len(P))[l].reshape(S,S).clip(-2,2)
A=np.abs(j)*.05;col=np.where(j[...,None]>0,np.array([255,250,235.]),np.array([70,50,25.]))
gA=gr*.62;aa=gA+A*(1-gA);C=(np.array([214,200,168.])*gA[...,None]+col*(A*(1-gA))[...,None])/np.maximum(aa,1e-3)[...,None]
Image.fromarray(np.dstack([C,aa*255]).clip(0,255).astype('uint8'),'RGBA').save(web+'teselas.webp',quality=60,alpha_quality=70,method=6)
