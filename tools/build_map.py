"""Height grid for the routes. Usage: build_map.py RAW_DIR
RAW_DIR has tiles/X_Y.png (Terrarium zoom 9)."""
import sys,os,json,math,glob
sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image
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
