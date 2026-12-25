# paint_apose.py : colours the arms-out body from its front, side and back drawings
import numpy as np,trimesh; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import binary_erosion,map_coordinates,label
m=trimesh.load('wa-f.ply',process=False); p=np.asarray(m.vertices); n=np.asarray(m.vertex_normals); N=len(p); lo,hi=p.min(0),p.max(0); S=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
def view(f,h,dep,ax):
    # h: coordinate that runs left to right in the drawing, dep: towards the viewer, ax: normal towards the viewer
    I=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255; H,W=I.shape[:2]; l,_=label(I.min(2)>=.93); big=np.bincount(l.ravel())>25; fg=~(big[l]&(l>0)); ys,xs=np.where(fg); y0,y1=ys.min(),ys.max(); v=y1-(p[:,1]-lo[1])/(hi[1]-lo[1])*(y1-y0); k=(y1-y0)/(hi[1]-lo[1])
    # row by row: line the drawing's outline up with the model's outline
    u=xs.min()+(h-h.min())/(h.max()-h.min())*(xs.max()-xs.min())
    g=(np.clip(v/3,0,H//3).astype(int))*(W//3+1)+np.clip(u/3,0,W//3).astype(int); d=np.full(g.max()+1,-9.); np.maximum.at(d,g,dep)
    core=binary_erosion(fg,iterations=4)[np.clip(v.round().astype(int),0,H-1),np.clip(u.round().astype(int),0,W-1)]; C=np.stack([map_coordinates(I[...,c],[v,u],order=1,mode='nearest') for c in range(3)],1); return u/W,1-v/H,np.clip((ax-.30)/.30,0,1)*core*(dep>d[g]-.03),C
uf,vf,sf,Cf=view('wa-front.png',p[:,0],p[:,2],n[:,2]); ub,vb,sb,Cb=view('wa-back.png',-p[:,0],-p[:,2],-n[:,2])
a=np.where((sf>.8)|(sb>.8))[0]; src=np.where((sf[a]>.8)[:,None],Cf[a],Cb[a]); q=np.where((sf<1)&(sb<1))[0]; C=np.empty((N,3)); C[a]=src; F=np.c_[p[:,0],p[:,1]*2.2,p[:,2],n*.03]; d,j=cKDTree(F[a]).query(F[q],k=16,workers=4); w=1/(d+.003)**2; w/=w.sum(1,keepdims=True); C[q]=(src[j]*w[...,None]).sum(1)
np.savez('wa-c.npz',c=C,uf=uf,vf=vf,sf=sf,ub=ub,vb=vb,sb=sb); print('front',round((sf>.5).mean(),2),'back',round((sb>.5).mean(),2),'verts',N,'watertight',m.is_watertight)
h=trimesh.load('walt-head.ply',process=False); q=np.asarray(h.vertices)
for nm,P,y0 in(('body head',p,.70),('detail head',q,0)):
    t=P[P[:,1]>y0]; top=t[:,1].max(); ew=np.abs(t[:,0]).max(); ey=t[np.abs(t[:,0]).argmax(),1]; k=t[:,2].argmax(); print(nm,'top',top.round(3),'ear x',ew.round(3),'ear y',ey.round(3),'ear z',t[np.abs(t[:,0]).argmax(),2].round(3),'nose z',t[k,2].round(3),'nose y',t[k,1].round(3),'back z',t[:,2].min().round(3))
for y in(.5,.4,.3,.2,.1,0,-.05,-.1,-.15,-.2,-.24):
    s=p[(abs(p[:,1]-y)<.012)&(p[:,0]>(.16 if y>.3 else .23))]; print(y,'arm x',s[:,0].min().round(3),s[:,0].max().round(3),'z',s[:,2].min().round(3),s[:,2].max().round(3),'mid',s[:,2].mean().round(3))
for y in(-.2,-.5,-.8,-.86): s=p[(abs(p[:,1]-y)<.012)&(p[:,0]>0)&(p[:,0]<.3)]; print(y,'leg',s[:,0].mean().round(3),s[:,2].mean().round(3))
