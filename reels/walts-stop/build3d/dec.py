# dec.py latents.npz out.ply [depth] : coarse to fine surface extraction
import sys,time,torch,numpy as np; T=time.time(); sys.path.insert(0,'/home/user/vast-ai-research/triposg'); torch.set_num_threads(4)
import diffusers.models.normalization as _n; _n.LayerNorm=getattr(_n,'LayerNorm',torch.nn.LayerNorm)
from skimage import measure; import trimesh; from scipy.ndimage import binary_dilation,zoom
from triposg.models.autoencoders import TripoSGVAEModel
W='/tmp/claude-0/s/371896340450/scratchpad/tsg/w'; vae=TripoSGVAEModel.from_pretrained(W+'/vae',torch_dtype=torch.float32).eval(); x=torch.tensor(np.load(sys.argv[1])['x']); D=int(sys.argv[3]) if len(sys.argv)>3 else 9; B=1.005
kv=None; vb=TripoSGVAEModel.from_pretrained('/tmp/claude-0/s/371896340450/scratchpad/tsg/w/vae',torch_dtype=torch.bfloat16).eval(); BF=torch.bfloat16
@torch.inference_mode()
def q(P,fast=False):
    global kv
    out=[]
    for i in range(0,len(P),60000):
        pt=torch.tensor(P[i:i+60000],dtype=torch.float32)[None]
        if kv is None: h=vae.post_quant(x) if hasattr(vae,'post_quant') else x; _,kv=vae.decoder(h,vae.embedder(pt[:, :1]))
        e=vae.embedder(pt); l,_=vb.decoder(None,e.to(BF),kv.to(BF)) if fast else vae.decoder(None,e,kv); out.append(l[0,:,0].float().numpy())
    return np.concatenate(out)
def P(ix,n): return ix.astype(np.float32)/(n-1)*2*B-B
n=97; ix=np.stack(np.meshgrid(*[np.arange(n)]*3,indexing='ij'),-1).reshape(-1,3); g=q(P(ix,n),True).reshape(n,n,n); print('coarse',n,round(time.time()-T,1),flush=True)
while n<2**D:
    m=2*n-1; s=g>0; e=np.zeros_like(s)
    for a in range(3):
        d=np.diff(s,axis=a)!=0; sl=[slice(None)]*3; sl[a]=slice(0,-1); e[tuple(sl)]|=d; sl[a]=slice(1,None); e[tuple(sl)]|=d
    e=binary_dilation(e,iterations=1); h=np.zeros((m,m,m),np.float32); h[::2,::2,::2]=g
    h[1::2]=(h[:-1:2]+h[2::2])/2; h[:,1::2]=(h[:,:-1:2]+h[:,2::2])/2; h[:,:,1::2]=(h[:,:,:-1:2]+h[:,:,2::2])/2
    f=np.zeros((m,m,m),bool); f[::2,::2,::2]=e; f=binary_dilation(f,np.ones((3,3,3),bool)); f[::2,::2,::2]=False; ix=np.argwhere(f); h[f]=q(P(ix,m),m<2**D); g,n=h,m; print('fine',n,len(ix),round(time.time()-T,1),flush=True)
v,f,_,_=measure.marching_cubes(g,0); v=P(v,n); M=trimesh.Trimesh(v,f); c=max(M.split(only_watertight=False),key=lambda k:len(k.faces)); c.export(sys.argv[2]); print('mesh',len(c.vertices),len(c.faces),c.bounds.round(2).tolist(),round(time.time()-T,1))
