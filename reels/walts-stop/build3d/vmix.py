import sys,re,numpy as np; src=open(sys.argv[1]).read(); src=src.replace("m.add(x,at,1);","VOX.append((at,x)); m.add(x,at,VG);").replace("[:q,None]*1.0","[:q,None]*VG*1.0"); out={}
for vg in(0,1):
    A=globals().get("A") or sys.argv[2:]; sys.argv=["x"]+A; ns=dict(VOX=[],VG=vg,__name__="m"); sv={}
    g={**ns,'SV':lambda m,*a:sv.update(b=m.b.copy())}; exec(src.replace("m.save(","SV(m,"),g); out[vg]=(sv['b'],g['VOX'])
from foley import filt,SR
b0,_=out[0]; 
for at,x in out[1][1]:
    i=int(at*SR); bed=b0[i:i+len(x)].mean(1); r=lambda q:np.sqrt((q**2).mean()); f=lambda q:filt(np.pad(q,2000),1000,4000,3); print('line at %.2f  voice over bed %.1f dB, in the speech band %.1f dB'%(at,20*np.log10(r(x)/r(bed)),20*np.log10(r(f(x))/r(f(bed)))))
