import numpy as np,sys,subprocess,os,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf,grey_dilation,zoom
W,H,HH,FPS=1080,1920,960,30
LINE1,LINE2='SAME CITY. SAME SNOW.','HAPPY 2027, BUFFALO.'
BRAND,CARD,PHONE,SITE='716 LAWN CARE','Happy New Year, Buffalo','716-466-9969','716lawncare.com'
def ff():
    p=shutil.which('ffmpeg')
    if p:return p
    import imageio_ffmpeg;return imageio_ffmpeg.get_ffmpeg_exe()
HIT,END,DUR=7.96,15.0,19.0
src=np.asarray(Image.open('city.png').convert('RGB'),np.float32)/255
SH,SW=src.shape[:2]
dep=np.asarray(Image.open('depth.png').convert('L').resize((SW,SH),Image.BICUBIC),np.float32)/255
dep=grey_dilation(dep,size=(5,5));dep=gf(dep,1.2);lo,hi=np.percentile(dep,1),np.percentile(dep,99.5);dep=np.clip((dep-lo)/(hi-lo),0,1)
base=float(np.median(dep[872:892,985:1070]));o=dep[655:880,985:1070];dep[655:880,985:1070]=np.where(o>base*.8,base,o)
sm=gf(np.minimum(dep,1),28)
m=np.zeros_like(dep);m[900:,470:1290]=1;m[1000:1130,1290:1950]=1;m[1130:,1730:]=1;m[1130:,0:470]=1;m[740:930,1200:1420]=1;m[740:900,690:985]=1
m[1090:,1030:1730]=0;m=gf(m,9);dep=dep*(1-m)+sm*m
L=src.mean(2,keepdims=True)
day=np.clip((src-.5)*1.08+.5,0,1)*np.array([.97,1.0,1.03],np.float32)
warm=np.clip((src[...,:1]-src[...,2:]-.10)*3.2,0,1)*np.clip(L*1.6,0,1)
night=src**1.25*np.array([.20,.29,.50],np.float32)
glow=warm*src*np.array([1.25,.95,.6],np.float32)
bl=np.stack([gf(glow[...,i],14) for i in range(3)],-1)
night=np.clip(night*(1-warm)+glow+bl*.9,0,1).astype(np.float32);day=day.astype(np.float32)
F=(1120.,125.)
u,v=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(HH,dtype=np.float32))
S=1.39
PX=1075+(u-W/2)*S-F[0];PY=v*S-F[1]+2
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
def half(t,mix):
    p=t/END;p=p*.85+.15*p*p
    g=.17*p;k=.27*p
    found=np.zeros((HH,W),bool);D=np.zeros((HH,W),np.float32);prevD=1.;N=16
    pd=None
    for i in range(N+1):
        d=1-i/N;q=1-g-k*d
        s=mc(dep,[PY*q+F[1],PX*q+F[0]],order=1,mode='nearest',prefilter=False)
        diff=s-d;hit=(diff>=0)&~found
        if i==0: D[hit]=1
        else:
            a=diff[hit];b=-pd[hit];D[hit]=d+(1/N)*np.clip(a/(a+b+1e-6),0,1)
        found|=hit;pd=diff
        if found.all():break
    q=1-g-k*D;c=[PY*q+F[1],PX*q+F[0]]
    im=0
    for tex,w in((day,1-mix),(night,mix)):
        if w>0: im=im+w*np.stack([mc(tex[...,j],c,order=1,mode='nearest',prefilter=False) for j in range(3)],-1)
    return im,D
rng=np.random.default_rng(7)
layers=[]
for n,sz,vy,vx,al in((420,.9,95,14,.55),(170,1.7,170,30,.6),(45,3.4,300,60,.45)):
    a=np.zeros((HH,W),np.float32);a[rng.integers(0,HH,n),rng.integers(0,W,n)]=rng.uniform(.5,1,n)
    a=gf(a,sz,mode='wrap');layers.append((a/a.max()*al,vy,vx))
nz=sum(gf(rng.normal(size=(480,1080)),(s*.6,s*1.6),mode='wrap')*s*w for s,w in((22,1),(50,1.3)))
nz=((nz-nz.min())/(nz.max()-nz.min())).astype(np.float32)
# bursts: time,x,y,radius,colour
G=(1,.72,.32);C=(1,.9,.7);R=(1,.42,.25);B=(.55,.75,1)
B0=[(HIT,215,1085,190,G),(HIT+.12,900,1130,170,C),(9.85,130,1200,150,B),(10.31,860,1060,200,G),(10.77,300,1040,150,R),(11.24,960,1190,160,C),(12.2,190,1120,200,G),(12.65,850,1100,170,B),(13.12,330,1180,130,C),(13.58,930,1050,190,G),(14.0,140,1060,170,R)]
def fire(t):
    buf=np.zeros((H,W,3),np.float32);fl=0
    for bi,(t0,x,y,rad,col) in enumerate(B0):
        a=t-t0
        if a<0 or a>2.1:continue
        r=np.random.default_rng(bi);n=130;th=r.uniform(0,6.283,n);ph=np.arccos(r.uniform(-1,1,n));sp=r.uniform(.85,1.05,n)
        dx=np.cos(th)*np.sin(ph)*sp;dy=np.sin(th)*np.sin(ph)*sp;fl+=np.exp(-a*3.5)
        for j in range(26):
            b=a-j*.014
            if b<0:break
            e=rad*(1-np.exp(-2.6*b));fade=max(0,1-b/2.1)**1.6*(1-j/26)**1.5
            tw=.6+.4*np.sin(t*40+np.arange(n)*2.3) if a>1 else 1
            X=x+dx*e;Y=y+dy*e+38*b*b
            for XX,YY in((X,Y),(W-X,H-Y)):
                xi=XX.astype(int);yi=YY.astype(int);ok=(xi>=0)&(xi<W)&(yi>=0)&(yi<H)
                w=(fade*tw*np.ones(n))[ok][:,None]*np.array(col)
                np.add.at(buf,(yi[ok],xi[ok]),w.astype(np.float32))
    if buf.max()==0:return buf,0
    sharp=np.stack([gf(buf[...,i],1.1) for i in range(3)],-1)*5
    sm=buf.reshape(H//4,4,W//4,4,3).mean((1,3))
    bloom=np.stack([zoom(gf(sm[...,i],7),4,order=1) for i in range(3)],-1)*16
    return sharp+bloom,min(1.2,fl)
def font_file(names):
    for d in ('C:/Windows/Fonts','/System/Library/Fonts/Supplemental','/Library/Fonts','/usr/share/fonts/truetype/liberation'):
        for n in names:
            if (Path(d)/n).exists():return str(Path(d)/n)
    raise SystemExit('No Arial or Liberation Sans font found')
REG=font_file(['arial.ttf','Arial.ttf','LiberationSans-Regular.ttf']);BOLD=font_file(['arialbd.ttf','Arial Bold.ttf','LiberationSans-Bold.ttf'])
fnt=lambda n,z:ImageFont.truetype(BOLD if n=='b' else REG,z)
def load_logo(bw,bh):
    if not Path('logo.png').exists():return None
    i=Image.open('logo.png').convert('RGBA');bb=i.getchannel('A').getbbox();i=i.crop(bb) if bb else i
    k=min(bw/i.width,bh/i.height);i=i.resize((max(1,round(i.width*k)),max(1,round(i.height*k))),Image.LANCZOS)
    return np.asarray(i,np.float32)/255
LOGO=load_logo(720,430);CORNER=load_logo(260,120)
if CORNER is not None and CORNER[...,3].min()>.5:CORNER=None  # no transparency: keep text in the corner
def paste(im,g,cx,cy,a,left=False):
    h,w=g.shape[:2];x=int(cx if left else cx-w/2);y=int(cy-h/2);al=g[...,3:]*a
    im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-al)+g[...,:3]*al
def txt(s,font,tr=0,pad=20):
    w=sum(font.getlength(c)+tr for c in s)-tr;im=Image.new('L',(int(w)+pad*2,int(font.size*1.5)+pad*2));d=ImageDraw.Draw(im);x=pad
    for c in s:d.text((x,pad),c,font=font,fill=255);x+=font.getlength(c)+tr
    return np.asarray(im,np.float32)/255
def put(im,m,cx,cy,col,a,left=False):
    h,w=m.shape;x=int(cx if left else cx-w/2);y=int(cy-h/2);al=(m*a)[...,None]
    im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-al)+np.array(col,np.float32)*al
T1=txt(LINE1,fnt('r',56),4)
T2=txt(LINE2,fnt('r',62),4)
T2s=np.clip(gf(T2,8)*1.4,0,1)
M1=txt(BRAND,fnt('b',34),2)
M1s=np.clip(gf(M1,6)*1.6,0,1)
E1=txt(BRAND,fnt('b',104),2)
E2=txt(CARD,fnt('r',58),0)
E3=txt(PHONE,fnt('b',56),1)
E4=txt(SITE,fnt('r',46),0)
yy=np.abs(np.arange(H)-H/2)[:,None]
band=np.exp(-(yy/88.)**2.6).astype(np.float32)
soft=np.exp(-(yy/210.)**2).astype(np.float32)
def frame(t):
    if t>=END:
        a=t-END;im=np.full((H,W,3),.992,np.float32);gr=(.10,.36,.16);k=lambda d:ss(d,d+.5,a)
        if LOGO is None:put(im,E1,W/2,840,gr,k(-.25))
        else:paste(im,LOGO,W/2,670,k(-.25))
        w=int(420*k(.15))
        im[925:931,W//2-w:W//2+w]=gr
        put(im,E2,W/2,1000,(.12,.12,.12),k(.35));put(im,E3,W/2,1130,gr,k(.7));put(im,E4,W/2,1205,(.25,.25,.25),k(.85))
        return im
    mix=ss(4.8,HIT-.1,t);h,D=half(t,mix)
    for a,vy,vx in layers:
        z=np.roll(a,(int(vy*t)%HH,int((vx*t+12*np.sin(t*.8)))%W),(0,1))[...,None];h=h+z*(.95-.35*mix)*(1-.3*h)
    im=np.concatenate([h[::-1,::-1],h],0)
    if t>=HIT-.01:
        fb,fl=fire(t);dm=np.clip((.20-D)/.05,0,1);occ=np.concatenate([dm[::-1,::-1],dm],0)[...,None]
        im=im*(1+.45*fl*np.array([1.1,.95,.75],np.float32))+fb*(.06+.94*occ)
    n=np.roll(nz,int(t*26),1);n=np.repeat(np.repeat(n,2,0),1,1);n=np.concatenate([n[::-1,::-1],n],0)[:H]
    al=np.clip(band*.97+soft*(.25+.75*n),0,1)[...,None]
    fogc=np.array([.95,.965,.975],np.float32)*(1-mix)+np.array([.085,.125,.215],np.float32)*mix
    if t>=HIT-.01:fogc=fogc+fl*np.array([.16,.10,.045],np.float32);al=al*.86
    im=im*(1-al)+fogc*al
    if t>=HIT-.01: im+=fb*.35*band[...,None]
    im=im+.55*max(0,1-abs(t-HIT)/.16)*np.array([1,.93,.8],np.float32)*(t>=HIT-.04)
    a=ss(.5,1.4,t)*(1-ss(6.0,6.8,t))
    if a>0:put(im,T1,W/2,H/2,(.09,.13,.17),a)
    a=ss(HIT+.15,HIT+.7,t)
    if a>0:put(im,T2s,W/2,H/2,(.03,.05,.10),a*.75);put(im,T2,W/2,H/2,(1,1,1),a)
    if CORNER is None:put(im,M1s,56,170,(0,.03,.03),.6,True);put(im,M1,56,170,(1,1,1),.95,True)
    else:paste(im,CORNER,56,180,.97,True)
    return im
def out(im):return (np.clip(im,0,1)*255+.5).astype(np.uint8)
def seg(f,a,b):
    cmd=[ff(),'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','fast','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','chunks/tmp_'+f]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(out(frame(i/FPS)).tobytes())
    p.stdin.close();assert p.wait()==0;os.replace('chunks/tmp_'+f,'chunks/'+f)
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else ''
    if m=='stills':
        ims=[Image.fromarray(out(frame(x))).resize((540,960)) for x in (2,6.9,8.5,11,14.8,17.5)]
        sh=Image.new('RGB',(540*6,960));[sh.paste(i,(540*k,0)) for k,i in enumerate(ims)];sh.save('stills.jpg',quality=90);print('stills.jpg')
    elif m=='seg':seg(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    elif m=='all':
        Path('chunks').mkdir(exist_ok=True);n=int(DUR*FPS);js=[(f'c{i//30:02d}.mp4',i,min(n,i+30)) for i in range(0,n,30)]
        env={**os.environ,'OMP_NUM_THREADS':'1'}
        def go(j):
            if not Path('chunks',j[0]).exists():subprocess.run([sys.executable,__file__,'seg',j[0],str(j[1]),str(j[2])],check=True,env=env)
            print('done',j[0],flush=True)
        with ThreadPoolExecutor(max(1,min(6,(os.cpu_count() or 2)-1))) as ex:list(ex.map(go,js))
        Path('chunks/list.txt').write_text(''.join(f"file '{j[0]}'\n" for j in js))
        af="volume='if(lt(t,7.7),4.2,1.1)':eval=frame,alimiter=limit=0.8:level=false,afade=t=out:st=18:d=1"
        subprocess.run([ff(),'-y','-v','error','-f','concat','-safe','0','-i','chunks/list.txt','-i','music.mp3','-map','0:v','-map','1:a','-c:v','copy','-af',af,'-t',str(DUR),'-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','716_new_year_reel.mp4'],check=True)
        print('716_new_year_reel.mp4')
    else:raise SystemExit('Use: python render.py stills | all')
