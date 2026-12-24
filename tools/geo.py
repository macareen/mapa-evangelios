"""Shared map frame: flat lon/lat, longitude squeezed for latitude 31.8."""
import math
LON0,LON1,LAT0,LAT1,K,SQ=30.5,37.0,29.5,34.1,400,.85
W,H=round((LON1-LON0)*SQ*K),round((LAT1-LAT0)*K)
def xy(p): return ((p[0]-LON0)*SQ*K,(LAT1-p[1])*K)
def km(p,q):
    la=math.radians((p[1]+q[1])/2);return 111.2*math.hypot((p[0]-q[0])*math.cos(la),p[1]-q[1])
MUNDO=(-10,54,12,48) # wide map: lon, lon, lat, lat; same scale and origin as the detailed one
