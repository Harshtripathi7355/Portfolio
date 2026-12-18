# Builds the hero assets from Delhi Bus silver data: no vehicle ids leave this script.
import duckdb,sys,math,json,gzip,os
import numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf8')
out='Portfolio and Resume/data/'; os.makedirs(out,exist_ok=True)
c=duckdb.connect();c.execute("set memory_limit='3GB';set threads=3")
S="read_parquet('Delhi Bus Reliability/data/silver/**/*.parquet',hive_partitioning=true)"
LON0,LON1=76.83,77.45; H=0.5445; LATC=28.645; LAT0,LAT1=LATC-H/2,LATC+H/2  # square in km (cos 28.6)
W="ts_ist>='2026-12-14 15:08' and ts_ist<'2026-12-14 23:10' and reject_reason is null"
# road raster from every accepted fix
N=1100
r=c.execute(f"""select cast(floor((lon-{LON0})/{LON1-LON0}*{N}) as int) x,cast(floor(({LAT1}-lat)/{H}*{N}) as int) y,count(distinct vehicle_id) n
 from {S} where reject_reason is null and lon between {LON0} and {LON1-1e-6} and lat between {LAT0+1e-6} and {LAT1} group by 1,2""").fetchnumpy()
g=np.zeros((N,N)); g[r['y'].clip(0,N-1),r['x'].clip(0,N-1)]=r['n']
g[g<3]=0; v=np.log1p(g)/np.log1p(np.percentile(g[g>0],99)); v=(np.clip(v,0,1)*15).round()/15
a=(v*255).astype('uint8'); im=Image.new('LA',(N,N),0); im.putalpha(Image.fromarray(a)); im.save(out+'delhi.png',optimize=True)
# moving buses, one frame every 2 minutes
STEP=120
q=c.execute(f"""with f as (select vehicle_id v,cast(floor(epoch(ts_ist-timestamp '2026-12-14 15:10')/{STEP}+.5) as int) k,lon,lat,abs(epoch(ts_ist-timestamp '2026-12-14 15:10')/{STEP}-floor(epoch(ts_ist-timestamp '2026-12-14 15:10')/{STEP}+.5)) d from {S} where {W})
 select v,k,arg_min(lon,d) lon,arg_min(lat,d) lat from f where k between 0 and 230 group by 1,2""").fetchnumpy()
F=231; ids,ix=np.unique(q['v'].astype(str),return_inverse=True)
X=np.full((len(ids),F),np.nan);Y=X.copy(); X[ix,q['k']]=(q['lon']-LON0)/(LON1-LON0)*4095; Y[ix,q['k']]=(LAT1-q['lat'])/H*4095
bad=(X<0)|(X>4095)|(Y<0)|(Y>4095); X[bad]=np.nan;Y[bad]=np.nan
# bridge gaps of up to 4 frames (8 min) in the recording when the implied move is plausible
MAXG=5; VMAX=160  # grid units per 2 min, about 70 km/h
for i in range(len(ids)):
    k=np.where(~np.isnan(X[i]))[0]
    for a0,b0 in zip(k[:-1],k[1:]):
        g0=b0-a0
        if 1<g0<=MAXG and math.hypot(X[i,b0]-X[i,a0],Y[i,b0]-Y[i,a0])<=VMAX*g0:
            w=np.arange(1,g0)/g0
            X[i,a0+1:b0]=X[i,a0]+(X[i,b0]-X[i,a0])*w; Y[i,a0+1:b0]=Y[i,a0]+(Y[i,b0]-Y[i,a0])*w
F=226; X=X[:,:F]; Y=Y[:,:F]  # the last frames have nothing after them to bridge to
on=(~np.isnan(X)).sum(0)
def moved(i):
    p=~np.isnan(X[i]); return p.sum()>=60 and (np.nanmax(X[i])-np.nanmin(X[i])+np.nanmax(Y[i])-np.nanmin(Y[i]))>150
cand=[i for i in range(len(ids)) if moved(i)]
rng=np.random.default_rng(7); pick=np.sort(rng.choice(cand,min(1300,len(cand)),replace=False)); rng.shuffle(pick)
A=np.zeros((2,len(pick),F),'<u2')
for m,i in enumerate(pick):
    p=~np.isnan(X[i]); k=np.where(p)[0]
    for a_,s in ((0,X),(1,Y)):
        A[a_,m,k]=np.round(s[i,k]).astype('u2')+1     # 0 means not seen
# delta along time, zigzag-free int16 split into byte planes for gzip
d=np.diff(A.astype('<i4'),axis=2,prepend=0).astype('<i2').tobytes(); b=np.frombuffer(d,'u1').reshape(-1,2).T.tobytes()
open(out+'buses.bin','wb').write(gzip.compress(b,9))
json.dump({'n':len(pick),'frames':F,'start':'15:10','stepSec':STEP,'onRoad':on.tolist()},open(out+'buses.json','w'),separators=(',',':'))
print(on.tolist()[::10]);print('max jump frame to frame',np.abs(np.diff(on)).max());print('seen',len(ids),'cand',len(cand),'on',on.min(),on.max(),'coverage',(A[0]>0).mean())
for f in os.listdir(out): print(f,os.path.getsize(out+f))
