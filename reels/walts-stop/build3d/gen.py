# gen.py image out.npz [steps] : TripoSG shape latents on CPU, saves after sampling so decoding can be redone
import sys,time,torch,numpy as np; T=time.time(); sys.path.insert(0,'/home/user/vast-ai-research/triposg'); torch.set_num_threads(4)
import diffusers.models.normalization as _n; _n.LayerNorm=getattr(_n,'LayerNorm',torch.nn.LayerNorm)
from PIL import Image
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
W='/tmp/claude-0/s/371896340450/scratchpad/tsg/w'; dt=torch.bfloat16
import triposg.schedulers.scheduling_rectified_flow, triposg.models.transformers.triposg_transformer, triposg.models.autoencoders.autoencoder_kl_triposg
p=TripoSGPipeline.from_pretrained(W,torch_dtype=dt); print('load',round(time.time()-T,1),flush=True)
n=int(sys.argv[3]) if len(sys.argv)>3 else 30; g=7.0
im=Image.open(sys.argv[1]).convert('RGB'); c,u=p.encode_image(im,'cpu',1); e=torch.cat([u,c]).to(dt); print('encode',round(time.time()-T,1),flush=True)
p.scheduler.set_timesteps(n); x=torch.randn((1,2048,p.transformer.config.in_channels),generator=torch.Generator().manual_seed(42))
with torch.inference_mode():
    for i,t in enumerate(p.scheduler.timesteps):
        v=p.transformer(torch.cat([x,x]).to(dt),t.expand(2),encoder_hidden_states=e,return_dict=False)[0].float(); a,b=v.chunk(2); x=p.scheduler.step(a+g*(b-a),t,x,return_dict=False)[0]
        print('step',i+1,n,round(time.time()-T,1),flush=True)
np.savez(sys.argv[2],x=x.numpy())
