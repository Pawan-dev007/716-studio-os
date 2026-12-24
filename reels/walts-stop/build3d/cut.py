# cut Walt/Nina views out of the approved sheets onto white, square, 10% padding
import cv2,numpy as np
D='/home/user/716-studio-os/reels/walts-stop/design/'
def cut(sheet,box,out,rect):
    im=cv2.imread(D+sheet)[box[1]:box[3],box[0]:box[2]]; h,w=im.shape[:2]
    m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); bg=im[:, :6].reshape(-1,3).mean(0); d=np.linalg.norm(im.astype(float)-bg,axis=2); sat=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,1]
    m[(d>45)|(sat>60)]=cv2.GC_PR_FGD; m[(d>90)]=cv2.GC_FGD; m[(d<14)&(sat<25)]=cv2.GC_BGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(a); k=1+np.argmax(s[1:,4]); a=(l==k).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(1-a,connectivity=4)
    for i in range(1,n):
        if s[i,4]<150: a[l==i]=1
    a=cv2.GaussianBlur(a.astype(np.float32),(3,3),0)[...,None]; rgb=im*a+255*(1-a)
    ys,xs=np.where(a[...,0]>.5); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; c=rgb[y0:y1,x0:x1]; H,W=c.shape[:2]; q=int(max(H,W)*1.2)
    o=np.full((q,q,3),255,np.float32); oy,ox=(q-H)//2,(q-W)//2; o[oy:oy+H,ox:ox+W]=c; cv2.imwrite(out,cv2.resize(o,(1024,1024),interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8)); print(out,W,H)
cut('walt-sheet.png',(20,5,620,541),'walt-head.png',0); cut('walt-sheet.png',(120,548,480,1460),'walt-body.png',0)
cut('nina-sheet.png',(20,5,620,602),'nina-head.png',0); cut('nina-sheet.png',(110,612,480,1465),'nina-body.png',0)
