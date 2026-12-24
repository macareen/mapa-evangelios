"""Wide maps (then / now) that lie under the detailed ones. Usage: build_world.py RAW_DIR
RAW_DIR has mundo/X_Y.png (Terrarium zoom 6, x 30-41, y 22-30) and ne/*.json."""
import sys,os,json,math,glob
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw
from geo import MUNDO
raw=sys.argv[1];n=2**6;A0,A1,B0,B1=MUNDO;W=2600;H=round(W*(B1-B0)/(A1-A0)/.85)
f=[tuple(map(int,os.path.basename(p)[:-4].split('_'))) for p in glob.glob(raw+'/mundo/*.png')]
x0,y0=min(a for a,_ in f),min(b for _,b in f);x1,y1=max(a for a,_ in f),max(b for _,b in f)
M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x,y in f:
    t=np.asarray(Image.open(f'{raw}/mundo/{x}_{y}.png').convert('RGB')).astype(np.float32)
    M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=t[...,0]*256+t[...,1]+t[...,2]/256-32768
lon=A0+(np.arange(W)+.5)/W*(A1-A0);lat=B1-(np.arange(H)+.5)/H*(B1-B0)
px=((lon+180)/360*n-x0)*256-.5;py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-y0)*256-.5
assert px.min()>=0 and py.min()>=0 and px.max()<M.shape[1]-1 and py.max()<M.shape[0]-1
ix,iy=np.floor(px).astype(int),np.floor(py).astype(int);fx,fy=(px-ix)[None],(py-iy)[:,None]
g=lambda a,b:M[iy+a][:,ix+b]
E=(g(0,0)*(1-fx)+g(0,1)*fx)*(1-fy)+(g(1,0)*(1-fx)+g(1,1)*fx)*fy
gy,gx=np.gradient(np.maximum(E,-430),111200*(B1-B0)/H);z=14
nz=1/np.sqrt((gx*z)**2+(gy*z)**2+1);sh=np.clip((gx*z*.5+gy*z*.5+.707)*nz/.707,0.4,1.3)
S=2;xy=lambda p:((p[0]-A0)/(A1-A0)*W*S,(B1-p[1])/(B1-B0)*H*S)
def capa(name,poly):
    im=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(im)
    for ft in json.load(open(f'{raw}/ne/{name}.json',encoding='utf-8'))['features']:
        ge=ft['geometry']
        if not ge: continue
        c=ge['coordinates'];t=ge['type']
        if poly:
            for P in ([c] if t=='Polygon' else c):
                for i,r in enumerate(P):
                    if max(p[0] for p in r)<A0 or min(p[0] for p in r)>A1 or max(p[1] for p in r)<B0 or min(p[1] for p in r)>B1: continue
                    d.polygon(list(map(xy,r)),fill=0 if i else 255)
        else:
            nm=str(ft['properties'].get('name_en') or ft['properties'].get('name'))
            if not any(k in nm for k in('Nile','Tigris','Euphrates','Jordan','Shatt')): continue
            for r in ([c] if t=='LineString' else c): d.line(list(map(xy,r)),fill=255,width=4,joint='curve')
    return np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
water=np.maximum(np.maximum(1-capa('ne_10m_land',True),capa('ne_10m_lakes',True)),capa('ne_10m_rivers_lake_centerlines',False))[...,None]
stops=[-430,0,300,900,2000,2800]
rgb=lambda h:[int(h[i:i+2],16) for i in(1,3,5)]
for name,cols,sea in (('entonces',['#D9B873','#EBCF93','#E9CB8C','#DDB877','#CFA66A','#F4EBDD'],'#2F7F8C'),('hoy',['#E3EAE4','#F1F3F2','#EEF0EC','#E4E6E1','#D8DBD6','#FFFFFF'],'#A9D3DE')):
    land=np.stack([np.interp(E,stops,[rgb(c)[k] for c in cols]) for k in range(3)],-1)
    land=np.clip(land*(1+(sh[...,None]-1)*(.6 if name=='entonces' else .4)),0,255)
    out=land*(1-water)+np.array(rgb(sea))*water
    p=os.path.join(os.path.dirname(__file__),'..','web',f'mundo-{name}.webp')
    Image.fromarray(out.astype(np.uint8)).save(p,quality=55,method=5);print(name,W,H,os.path.getsize(p)//1024,'KB')
