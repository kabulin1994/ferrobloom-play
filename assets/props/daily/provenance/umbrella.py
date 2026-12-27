"""FERROBLOOM original eight-rib commuter umbrella. Construction in millimetres."""
from math import pi,sin,cos
import numpy as np,json
from pathlib import Path
out=Path(__file__).resolve().parent
surfaces=['enamel_coldSteel','folded_fabric','rolled_hem','rubber_handle','old_red_strap','pin']
points=[]
faces=[]
mats=[]
normals=[]
X=np.array([1.,0.,0.])
Y=np.array([0.,1.,0.])
Z=np.array([0.,0.,1.])
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-14)
def sweep(rows,mat,cap=True):
    rows=np.asarray(rows)
    r,c=rows.shape[:2]
    dt=np.roll(rows,-1,axis=1)-np.roll(rows,1,axis=1)
    normal=unit(np.cross(dt,np.gradient(rows,axis=0)))
    begin=len(points)
    points.extend(rows.reshape(-1,3))
    for i in range(r-1):
        for j in range(c):
            J=(j+1)%c
            q=[(i,j),(i,J),(i+1,J),(i+1,j)]
            faces.append([begin+a*c+b for a,b in q])
            normals.extend(normal[a,b] for a,b in q)
            mats.append(mat(i,j) if callable(mat) else mat)
    if cap:
        for a,step in [(0,-1),(r-1,1)]:
            n=unit((rows[a].mean(axis=0)-rows[a-step].mean(axis=0)))
            mid=len(points)
            points.append(rows[a].mean(axis=0))
            for j in range(c):
                faces.append([mid,begin+a*c+j,begin+a*c+(j+step)%c])
                normals.extend([n]*3)
                mats.append(mat(0,j) if callable(mat) else mat)
def ring(z,r,n=20,center=0*Z,U=X,V=Y):
    return [center+z*Z+r*(cos(a*2*pi/n)*U+sin(a*2*pi/n)*V) for a in range(n)]
def lathe(values,mat,n=20,center=0*Z,U=X,V=Y):
    sweep([ring(z,r,n,center,U,V) for z,r in values],mat)
# Ferrule and central shaft.
lathe([(0,2.5),(.6,3.4),(15,3.4),(17,4),(50,4.5),(58,6.5),(64,6.5),(65,6)],0)
lathe([(48,4.7),(50,5.2),(52,5.2),(53,5)],5)
lathe([(60,4.6),(725,4.6),(738,6),(755,6)],0)
# Helical wrapped fabric. The fold crests flatten under the strap.
def cloth(z,t,extra=0):
    xp=[61,78,125,264,404,470,504,548,610,680,712]
    base=np.interp(z,xp,[6.0,11,14.5,20,25,24,24,29,33,35,35.2])
    wide=np.interp(z,xp,[0,1,2,3.4,5.4,1.3,1.3,6.6,8.2,9.0,8.5])
    a=t+1.68*(1-z/710)+.11*sin(5*z/710)
    phase=8*t
    radius=base+extra+wide*(.74*cos(phase)+.23*sin(2*phase)+.07*sin(phase*3))
    theta=a+.031*wide/8*sin(phase+.45)
    return (radius*cos(theta),radius*sin(theta),z+max(0,(z-545)/167)*3.5*sin(phase-.6))
def row(z,d=0):return [cloth(z,2*pi*j/96,d) for j in range(96)]
stations=[61,65,69,78,95,125,160,205,264,302,354,404,426,444,460,470,486,504,516,532,548,579,610,650,680,701,708,712]
sweep([row(z) for z in stations],lambda i,j:2 if i>=25 or j%12==7 else 1,False)
sweep([row(697,-1.3),row(709,-1.3),row(712,-1.3),row(712,0)],2,False)
# Eight bowed ribs run just inside the fabric. Metal tips protrude beyond the hem.
for k in range(8):
    t=2*pi*k/8
    rr=[]
    for z in [63,136,246,360,467,533,601,686,712,721]:
        c=np.array(cloth(z,t,-2.1))
        rr.append(ring(0,1.,8,c))
    sweep(rr,0)
    lathe([(0,1.4),(1,1.9),(13,1.9),(14,1.5)],5,10,np.array(cloth(708,t,-2.1)))
# Fastening strap with a snap.
lathe([(472,25.5),(473,26.3),(475,26.5),(501,26.5),(503,26.3),(504,25.5)],4,40)
lathe([(475,26.4),(475.4,26.8),(477,26.8),(477.4,26.4)],2,40)
lathe([(0,4.3),(1,4.8),(2,4.8),(2.6,3.5)],5,16,Y*26+Z*489,X,-Z)
# Handle barrel, snap collar and curved hook.
lathe([(732,6),(733,9),(739,10),(741,10),(742,9.5)],0)
lathe([(741,10),(741.6,10.6),(745,10.6),(746,9.8)],4)
hook=[ring(z,r,20) for z,r in [(745,9.5),(746,10.3),(748,10.6),(766,10.8),(787,10.6),(815,10.3)]]
for a in np.linspace(0,pi,37)[1:]:
    hook.append(ring(0,10.3,20,(-42+42*cos(a))*X+(815+42*sin(a))*Z,X*cos(a)+Z*sin(a),Y))
for z,r in [(803,10.4),(792,10.7),(789,10.4),(787,9),(786,6)]:
    hook.append(ring(0,r,20,-84*X+z*Z,-X,Y))
sweep(hook,3)
lathe([(785,5.7),(785.8,6.8),(787,6.8)],5,16,-84*X)
p=np.array(points,dtype=np.float64)/1000
n=np.array(normals,dtype=np.float64)
num=np.array([len(f) for f in faces],dtype=np.int32)
ids=np.array([v for f in faces for v in f],dtype=np.int32)
m=np.array(mats,dtype=np.int32)
uv=np.zeros((len(ids),2),dtype=np.float32)
assert len(n)==len(ids) and np.min(np.linalg.norm(n,axis=1))>.99999
np.savez(out/'0.npz',p=p,n=n,ids=ids,num=num,m=m,uv=uv)
(out/'channels.json').write_text(json.dumps([dict(key='commuter_umbrella_closed',name=surfaces,points=len(points))],indent=2))
print('Dimensions',1000*p.min(0),1000*p.max(0),'points',len(p),'tris',(num-2).sum())
