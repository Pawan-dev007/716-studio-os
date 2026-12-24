# paint_nina.py : Nina's head. approved art on the front, hair, skin and jacket painted on the sides and back
import numpy as np,trimesh; from PIL import Image; from scipy.ndimage import binary_erosion,map_coordinates,label; from scipy.spatial import cKDTree
m=trimesh.load('nina-head.ply',process=False); p=np.asarray(m.vertices); n=np.asarray(m.vertex_normals); I=np.asarray(Image.open('nina-head.png').convert('RGB')).astype(np.float32)/255; H,W=I.shape[:2]
l,_=label(I.min(2)>=.93); big=np.bincount(l.ravel())>25; fg=~(big[l]&(l>0)); ys,xs=np.where(fg); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); lo,hi=p.min(0),p.max(0)
u=x0+(p[:,0]-lo[0])/(hi[0]-lo[0])*(x1-x0); v=y1-(p[:,1]-lo[1])/(hi[1]-lo[1])*(y1-y0); core=binary_erosion(fg,iterations=6); X,Y,Z=np.abs(p[:,0]),p[:,1],p[:,2]; f=n[:,2]
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); rng=np.random.default_rng(1); G=rng.random((40,40,40)).astype('f'); nz=.5*map_coordinates(G,[(p[:,i]*17)%39 for i in range(3)],order=1)+.5*map_coordinates(G,[(p[:,i]*(60 if i!=1 else 9))%39 for i in range(3)],order=1)
g=(np.clip(v/3,0,H//3).astype(int))*(W//3+1)+np.clip(u/3,0,W//3).astype(int); z=np.full(g.max()+1,-9.); np.maximum.at(z,g,Z); vis=Z>z[g]-.04
A=np.stack([map_coordinates(I[...,c],[v,u],order=1,mode='nearest') for c in range(3)],1); s=S(.22,.50,f)*core[np.clip(v.round().astype(int),0,H-1),np.clip(u.round().astype(int),0,W-1)]*vis
s=s*~((Y>-.10)&(A.min(1)>.38)&(X>.36)); a=np.where(s>.9)[0]; q=np.where(s<1)[0]; F=np.c_[p,n*.08]; d,j=cKDTree(F[a]).query(F[q],k=12,workers=4); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); C=np.empty_like(A); C[a]=A[a]; C[q]=(A[a][j]*w[...,None]).sum(1)
mixc=lambda C,c,w:C*(1-w[:,None])+c*w[:,None]; hair=np.array([.17,.125,.10])*(.55+.9*nz[:,None]); skin=np.array([.63,.40,.27])*(.93+.14*nz[:,None]); green=np.array([.13,.31,.21])*(.88+.24*nz[:,None])
R=np.hypot(p[:,0],Z+.1); head=(Y>-.105); face=(X<.325)&(Z>-.06)&(Y<.42)&head; isskin=(C[:,0]-C[:,2]>.20)&(C[:,0]>.42)
C=mixc(C,hair,(head&~((Z>.14)&isskin)&~face).astype(float)*(1-s)); C=mixc(C,skin,(face&(Z<.30)&(Y<.38)&(X>.15)).astype(float)*(1-s)); C=mixc(C,skin,((Y<=-.105)&(Y>-.42)&(R<.235)&(Z>-.16)).astype(float)*(1-s)); C=mixc(C,green,((Y<=-.105)&((R>=.235)|(Z<=-.16))&(Z<.12)&((n*np.c_[p[:,0],0*Y,Z+.1]).sum(1)>0)).astype(float)*(1-s))
np.savez('nina-head-c.npz',c=np.clip(C,0,1),ok=s,u=u/W,v=1-v/H,hair=np.zeros(len(p)),beard=np.zeros(len(p)),cloth=((Y<-.12)&(R>.25)).astype('f'))
