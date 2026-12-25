# patch.py OLDDIR PATCHDIR OUTDIR N : lays the re-rendered area around Walt over the finished frames with a soft edge. prints how far the two differ along the border
import sys,os,numpy as np,cv2
old,new,out,n=sys.argv[1:4]+[int(sys.argv[4])]; os.makedirs(out,exist_ok=True); worst=0
for f in range(n):
    a=cv2.imread(f'{old}/f{f:04d}.png').astype('f'); b=cv2.imread(f'{new}/f{f:04d}.png',cv2.IMREAD_UNCHANGED)[...,:3].astype('f'); h,w=a.shape[:2]
    x0,x1,y0,y1=map(float,open(f'{new}/f{f:04d}.box').read().split()); X0,X1=round(x0*w)+2 if x0>0 else -99,round(x1*w)-2 if x1<1 else w+99; Y0,Y1=round((1-y1)*h)+2 if y1<1 else -99,round((1-y0)*h)-2 if y0>0 else h+99
    X,Y=np.arange(w),np.arange(h); fx=np.clip(np.minimum(X-X0,X1-X)/16,0,1); fy=np.clip(np.minimum(Y-Y0,Y1-Y)/16,0,1); m=(fx[None]*fy[:,None])[...,None]; m=m*m*(3-2*m)
    e=(m[...,0]>0)&(m[...,0]<.9); d=np.abs(a-b)[e].mean() if e.any() else 0; worst=max(worst,d); cv2.imwrite(f'{out}/f{f:04d}.png',(a*(1-m)+b*m).round().clip(0,255).astype('uint8'))
print(old,n,'border difference, worst frame, of 255:',round(float(worst),2))
