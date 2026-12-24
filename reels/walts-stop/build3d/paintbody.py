# paintbody.py who : colour the body from the front and back art, nearest matching colour between them
import sys,numpy as np,trimesh; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import binary_dilation, binary_erosion,map_coordinates,label
w=sys.argv[1]; m=trimesh.load(w+'-body.ply',process=False); p=np.asarray(m.vertices); n=np.asarray(m.vertex_normals); lo,hi=p.min(0),p.max(0); N=len(p)
def view(f,flip):
    I=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255; H,W=I.shape[:2]; l,_=label(I.min(2)>=.93); big=np.bincount(l.ravel())>25; fg=~(big[l]&(l>0)); sat=I.max(2)-I.min(2); lt=(.62,.09) if w=='walt' else (.80,.05); fg&=~((I.min(2)>lt[0])&(sat<lt[1])); low=np.arange(H)[:,None]>H*.86; fg&=~(low&(I.min(2)>.40)&(sat<.10)); fg&=~(low&(sat<.07)&(I.min(2)>.22))&True if w=='walt' else True
    # match row by row, so small differences in width don't slide the art sideways
    ys,xs=np.where(fg); y0,y1=ys.min(),ys.max(); x=-p[:,0] if flip else p[:,0]; v=y1-(p[:,1]-lo[1])/(hi[1]-lo[1])*(y1-y0); cx=(xs.min()+xs.max())/2; k=(y1-y0)/(hi[1]-lo[1]); u=cx+(x-(lo[0]+hi[0])/2*(-1 if flip else 1))*(xs.max()-xs.min())/(hi[0]-lo[0])
    z=p[:,2]*(-1 if flip else 1); g=(np.clip(v/3,0,H//3).astype(int))*(W//3+1)+np.clip(u/3,0,W//3).astype(int); d=np.full(g.max()+1,-9.); np.maximum.at(d,g,z)
    core=binary_erosion(fg,iterations=5)[np.clip(v.round().astype(int),0,H-1),np.clip(u.round().astype(int),0,W-1)]; f=n[:,2]*(-1 if flip else 1)
    C=np.stack([map_coordinates(I[...,c],[v,u],order=1,mode='nearest') for c in range(3)],1); return u/W,1-v/H,np.clip((f-.30)/.30,0,1)*core*(z>d[g]-.03),C
uf,vf,sf,Cf=view(w+'-body.png',0); ub,vb,sb,Cb=view(w+'-back.png',1); a=np.where((sf>.8)|(sb>.8))[0]; src=np.where((sf[a]>.8)[:,None],Cf[a],Cb[a]); q=np.where((sf<1)&(sb<1))[0]
r=np.hypot(p[:,0],p[:,2]+.06); C=np.empty((N,3)); C[a]=src; F=np.c_[p[:,0],p[:,1]*2.2,p[:,2],n*.03]; d,j=cKDTree(F[a]).query(F[q],k=16,workers=2); wt=1/(d+.003)**2; wt/=wt.sum(1,keepdims=True); C[q]=(src[j]*wt[...,None]).sum(1)
nk=(r<.088)&(p[:,1]>.583)&(p[:,1]<.70) if w=='walt' else np.zeros(N,bool); C[nk]=(.50,.31,.22); sf=sf*~nk; sb=sb*~nk
np.savez(w+'-body-c.npz',c=C,uf=uf,vf=vf,sf=sf,ub=ub,vb=vb,sb=sb); print(w,'front',round((sf>.5).mean(),2),'back',round((sb>.5).mean(),2))
