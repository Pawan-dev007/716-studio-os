# paint.py : Walt's head. approved art on the front, painted zones on the sides and back
import numpy as np,trimesh; from PIL import Image; from scipy.ndimage import binary_erosion,map_coordinates,label
m=trimesh.load('walt-head.ply',process=False); p=np.asarray(m.vertices); n=np.asarray(m.vertex_normals); I=np.asarray(Image.open('walt-head.png').convert('RGB')).astype(np.float32)/255; H,W=I.shape[:2]
l,_=label(I.min(2)>=.93); fg=l!=l[0,0]; ys,xs=np.where(fg); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max(); lo,hi=p.min(0),p.max(0)
u=x0+(p[:,0]-lo[0])/(hi[0]-lo[0])*(x1-x0); v=y1-(p[:,1]-lo[1])/(hi[1]-lo[1])*(y1-y0); core=binary_erosion(fg,iterations=12)
X,Y,Z=np.abs(p[:,0]),p[:,1],p[:,2]; f=n[:,2]; S=lambda a,b,t: (lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); R0=np.hypot(X,Z+.12)
rng=np.random.default_rng(1); G=rng.random((40,40,40)).astype('f'); no=lambda k:map_coordinates(G,[(p[:,i]*k)%39 for i in range(3)],order=1)
nz=.5*no(9)+.3*no(23)+.2*no(61)
med=lambda x0,x1,y0,y1: np.median(I[y0:y1,x0:x1].reshape(-1,3),0)
# sample colours straight from the art (pixels of the 1024 cutout)
skin=med(395,430,400,440); print('skin',skin.round(2)); hair=np.array([.40,.39,.38]); beard=np.array([.47,.45,.43]); coat=med(150,200,850,900); collar=med(270,320,760,800); print('coat',coat.round(2),'collar',collar.round(2))
skin=np.array([.70,.44,.31]); C=skin*(.90+.2*nz[:,None]); mix=lambda C,c,w:C*(1-w[:,None])+c*w[:,None]
ear=(X>.385+.5*np.clip(Y-.30,0,1)+.25*np.clip(-Z-.16,0,1))&(Y>-.05)&(Y<.43)&(Z>-.35)&(Z<.12); C=mix(C,np.array([.70,.36,.26])*(.9+.2*nz[:,None]),ear*.55)
# hair: above a line that runs temple -> front of ear -> behind ear -> nape
front=.20-.10*S(.75,.45,Y); line=np.where(Z>-.06,.30,np.where(Z>-.30,.42-.0*Z,.02)); hz=S(0,.03,Y-line+.03*(nz-.5))*S(0,.05,front-Z+.03*(nz-.5)); hz=np.maximum(hz,S(.74,.80,Y)*S(.42,.34,Z)); hz=hz*(~ear); C=mix(C,hair*(.62+.75*nz[:,None]),hz)
# beard: sideburn and jaw
jaw=-.42+.95*np.clip(.28-Z,0,1); bz=S(0,.05,.10+1.15*np.clip(.20-Z,-.3,.3)-Y-.0)*S(-.05,.02,Y-(-.33+.55*np.clip(.30-Z,0,.6)))*S(-.06,.0,Z)*(~ear)*(X>.18); bz=np.maximum(bz,S(-.05,-.01,Z)*S(.13,.09,Z)*S(.05,.09,Y)*S(.42,.36,Y)*(X>.30)*(~ear)); C=mix(C,beard*(.55+.6*nz[:,None]),bz*.6); under=S(-.16,-.34,Y)*S(.36,.26,R0); C=mix(C,np.array([.47,.28,.19])*(.9+.2*nz[:,None]),under)
# clothes at the back and sides
R=np.hypot(X/1.0,(Z+.12)); top=-.24-.10*S(-.25,.1,Z); cz=S(0,.012,top-Y)*np.maximum(S(.26,.30,R),S(-.36,-.40,Y)); cz=cz*(1-(Z>.05)*(Y>-.43)*(X<.30)); cz=cz*(1-(X<.21)*(Z>-.05)*(Z<.30)); C=mix(C,coat*(.86+.28*nz[:,None]),cz); lower=-.33-.42*np.clip(X-.12,0,1); kz=cz*S(0,.012,Y-lower)*(X<.62); C=mix(C,collar*(.8+.4*nz[:,None]),kz)
g=(np.clip(v/3,0,H//3).astype(int))*(W//3+1)+np.clip(u/3,0,W//3).astype(int); z=np.full(g.max()+1,-9.); np.maximum.at(z,g,Z)
ok=core[np.clip(v.round().astype(int),0,H-1),np.clip(u.round().astype(int),0,W-1)]&(Z>z[g]-.05); s=S(.42,.68,f)*ok; mid=S(.36,.26,X)*S(.42,.30,Y); s=np.maximum(s,mid*S(-.05,.15,f)*ok*(Z>.1)); nk=S(-.18,-.30,Y); s=np.maximum(s,nk*S(.30,.75,f)*ok); s=np.where(ear,S(.2,.5,f)*ok,s)
smp=np.stack([map_coordinates(I[...,k],[v,u],order=1) for k in range(3)],1); s=s*(1-S(.42,.55,smp.min(1))*(X>.19)*(Y>-.16)*(Y<.72)); s=s*(1-S(.30,.42,X)*(Y>.0)*(Y<.75)*(~ear)*0)
from scipy.spatial import cKDTree
face=(Z>.02)&(X<.42)&(Y>-.20)&(Y<.76)&(~ear); s=np.where(face,s*S(.30,.21,X-.05*S(.1,-.1,Y)),s); hard=S(.10,.42,f); s=np.where(face&(X<.2),s*hard,s)
good=np.where(face&(s>.85)&(smp.min(1)<.5)&((smp[:,0]-smp[:,2])>.12)&(smp[:,0]>.40))[0]; q=np.where(face)[0]; F=np.c_[p,n*.05]; dd,jj=cKDTree(F[good]).query(F[q],k=60,workers=4); wt=1/(dd+.012)**1.5; wt/=wt.sum(1,keepdims=True); near=(smp[good][jj]*wt[...,None]).sum(1)
keep=np.clip(hz[q]+bz[q],0,1)[:,None]; C[q]=C[q]*keep+(near*(.97+.06*nz[q,None]))*(1-keep)
np.savez('walt-head-c.npz',c=np.clip(C,0,1),ok=s,u=u/W,v=1-v/H,hair=hz*(1-s*0),beard=bz,cloth=cz)
