"""Relief maps (then / now) and a height grid. Usage: build_map.py RAW_DIR
RAW_DIR has tiles/X_Y.png (Terrarium zoom 9) and ne/*.json (Natural Earth 10m)."""
import sys,os,json,math,glob
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from geo import *
raw=sys.argv[1];n=2**9
f=[tuple(map(int,os.path.basename(p)[:-4].split('_'))) for p in glob.glob(raw+'/tiles/*.png')]
x0,y0=min(a for a,_ in f),min(b for _,b in f);x1,y1=max(a for a,_ in f),max(b for _,b in f)
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x,y in f:
    t=np.asarray(Image.open(f'{raw}/tiles/{x}_{y}.png').convert('RGB')).astype(np.float32)
    M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
lon=LON0+(np.arange(W)+.5)/W*(LON1-LON0);lat=LAT1-(np.arange(H)+.5)/H*(LAT1-LAT0)
px=((lon+180)/360*n-x0)*256-.5;py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-y0)*256-.5
ix,iy=np.floor(px).astype(int),np.floor(py).astype(int);fx,fy=(px-ix)[None],(py-iy)[:,None]
g=lambda a,b:M[np.clip(iy+a,0,M.shape[0]-1)][:,np.clip(ix+b,0,M.shape[1]-1)]
E=(g(0,0)*(1-fx)+g(0,1)*fx)*(1-fy)+(g(1,0)*(1-fx)+g(1,1)*fx)*fy
np.save(raw+'/height.npy',E.astype(np.float32))
gy,gx=np.gradient(E,278);z=5
nz=1/np.sqrt((gx*z)**2+(gy*z)**2+1);sh=np.clip((gx*z*.5+gy*z*.5+.707)*nz/.707,0.35,1.35)
S=2
def rings(name,poly):
    im=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(im)
    for ft in json.load(open(f'{raw}/ne/{name}.json',encoding='utf-8'))['features']:
        ge=ft['geometry']
        if not ge: continue
        c=ge['coordinates'];t=ge['type']
        if poly:
            for P in ([c] if t=='Polygon' else c):
                for i,r in enumerate(P):
                    if max(p[0] for p in r)<LON0 or min(p[0] for p in r)>LON1 or max(p[1] for p in r)<LAT0 or min(p[1] for p in r)>LAT1: continue
                    d.polygon([(u*S,v*S) for u,v in map(xy,r)],fill=0 if i else 255)
        else:
            nm=str(ft['properties'].get('name_en') or ft['properties'].get('name'))
            if not any(k in nm for k in('Jordan','Nile','Rosetta','Damietta')): continue
            for r in ([c] if t=='LineString' else c): d.line([(u*S,v*S) for u,v in map(xy,r)],fill=255,width=5,joint='curve')
    return np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
water=np.maximum(np.maximum(1-rings('ne_10m_land',True),rings('ne_10m_lakes',True)),rings('ne_10m_rivers_lake_centerlines',False))[...,None]
stops=[-430,0,300,900,2000,2800]
for name,cols,sea in (('entonces',['#D9B873','#EBCF93','#E9CB8C','#DDB877','#CFA66A','#F4EBDD'],'#2F7F8C'),('hoy',['#E3EAE4','#F1F3F2','#EEF0EC','#E4E6E1','#D8DBD6','#FFFFFF'],'#A9D3DE')):
    rgb=lambda h:[int(h[i:i+2],16) for i in(1,3,5)]
    land=np.stack([np.interp(E,stops,[rgb(c)[k] for c in cols]) for k in range(3)],-1)
    land=np.clip(land*(1+(sh[...,None]-1)*(.75 if name=='entonces' else .5)),0,255)
    out=land*(1-water)+np.array(rgb(sea))*water
    p=os.path.join(os.path.dirname(__file__),'..','web',f'mapa-{name}.webp')
    Image.fromarray(out.astype(np.uint8)).save(p,quality=62,method=5);print(name,W,H,os.path.getsize(p)//1024,'KB')
