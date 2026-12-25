"""Episode 2 sound: voice, chopping, the 716 truck, wind, quiet piano. python ep2_sound.py e2a.mp3 e2b.mp3 out.wav"""
import sys; from foley import *
VA,VB=sys.argv[1:3]; F=[96,100,88,76,176,84,60]; S=np.cumsum([0]+F)/24; m=Mix(S[-1]); s1a,s1b,s2,s3a,s3b,s5,card,end=S; print('cuts',S.round(2))
def step(hard=1): n=int(.22*SR); t=np.arange(n)/SR; return norm(np.sin(2*np.pi*(74*t+1.4*(1-np.exp(-t*40))))*np.exp(-t*26)+.35*nz(n,300,2400)*np.exp(-t*70)*hard)

def chop(): n=int(.5*SR); t=np.arange(n)/SR; return norm(.9*np.sin(2*np.pi*(88*t+2*(1-np.exp(-t*50))))*np.exp(-t*24)+.75*nz(n,900,5200)*np.exp(-t*55)+.35*sum(np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,q in((640,38),(1130,46),(1890,60)))+.5*grains(.5,300,600,4200,lambda q:np.exp(-7*q)))
def engine(D,rpm,load,cab=False):   # a diesel pickup. rpm and load are functions of time
    n=int(D*SR); t=np.arange(n)/SR; f=rpm(t)/60; l=load(t); ph=2*np.pi*np.cumsum(f)/SR; x=sum(a*np.sin(k*ph+p) for k,a,p in((.5,.25,0),(1,.35,1),(2,.6,.3),(4,1,.7),(6,.35,2),(8,.45,1.2),(12,.18,.4))); x=np.tanh(x*(1.1+1.2*l))*(.75+.6*l); kn=(np.maximum(0,np.sin(4*ph))**14)*nz(n,900,3600)*(.5+.4*l); x=norm(filt(x,40,520 if not cab else 170))*.9+(0 if cab else .22)*norm(kn); return x*(.55+.45*l)
def blade(D,g):   # steel edge on pavement, with snow rolling
    n=int(D*SR); t=np.arange(n)/SR; ch=1+.5*np.sin(2*np.pi*21*t+2*np.sin(2*np.pi*4*t)); return norm(nz(n,600,3600)*ch+.4*norm(filt(rs.randn(n),1500,1950,4))*ch+1.1*nz(n,90,420))*g(t)
def oof(): return breath(.34)
# quiet felt piano
def key(mi,vel=1,d=4.5):
    n=int(d*SR); t=np.arange(n)/SR; f=440*2**((mi-69)/12); x=sum((1/k**1.55)*np.exp(-k*.18)*np.sin(2*np.pi*f*k*np.sqrt(1+.00035*k*k)*t+k)*(.7*np.exp(-t*(1.1+.35*k)*(f/220)**.4)+.3*np.exp(-t*.45*(f/220)**.4)) for k in range(1,11)); a=np.clip(t/.006,0,1); return (x*a+.05*filt(rs.randn(n),120,900)*np.exp(-t*55))*vel*np.clip((d-t)/.6,0,1)
rv=[filt(rs.randn(int(2.2*SR)),180,3600)*np.exp(-np.arange(int(2.2*SR))/SR*2.6) for _ in(0,1)]; pno=np.zeros((m.n+SR*3,2))
def note(at,mi,vel=1,pan=0): x=key(mi,vel); i=int(at*SR); e=min(len(x),len(pno)-i); a=(pan+1)*np.pi/4; pno[i:i+e,0]+=x[:e]*np.cos(a); pno[i:i+e,1]+=x[:e]*np.sin(a)
G=lambda at,ns,v=.8,gap=.42:[note(at+i*gap,q,v*(1 if i==0 else .72),(-.25,.0,.15,.3,.1)[i%5]) for i,q in enumerate(ns)]
G(.15,(40,59,64,67),.75); G(s1b+.1,(48,60,64,71),.7); G(s1b+2.6,(50,62,66,69),.6); G(s2+.15,(43,59,62,66),.8); G(s2+2.2,(48,64,71),.6,.4)
G(s3a+1.35,(45,60,64,67),.7); G(s3b+.45,(43,59,62,66),.8); G(s3b+2.05,(50,62,69),.6)
note(s3b+5.0,43,.42); note(s3b+5.0,49,.24,.2); note(s3b+6.9,59,.35,.2)   # the sour one, under "I was not good"
G(s5+.45,(48,64,67,71,76),.75,.36); G(s5+2.4,(50,66,69),.5,.36); [note(card+.05+i*.05,q,.62,(i-2)*.2) for i,q in enumerate((43,55,59,62,69))]; note(card+.95,74,.4,.3)
L=2**int(np.ceil(np.log2(len(pno)+3*SR))); wet=np.stack([np.fft.irfft(np.fft.rfft(pno[:,c],L)*np.fft.rfft(rv[c],L),L)[:len(pno)] for c in(0,1)],1); wet/=np.abs(wet).max(); dry=pno/np.abs(pno).max(); mus=(dry*.75+wet*.5)[:m.n]*.115
# 1 chopping at the ridge
m.wind(s1a,s1b,.085); m.wind(s1b,s2,.075)
for a,g,near in((.31,.17,0),(1.76,.19,0),(3.21,.18,0),(4.66,.34,1),(6.11,.36,1),(7.56,.34,1)):
    m.add(chop(),a,g,-.12,.3 if near else .5,None if near else 3200); m.add(crunch(.24),a+.05,g*.55,-.1,.2); m.add(scrape(.30),a+.30,g*.30,-.1,.25,None if near else 2500); m.add(breath(.30),a-.02,.05 if near else .02); m.add(breath(.55),a+.80,.030 if near else .012); m.add(patter(.5),a+.12,g*.22,-.2)
    m.add(cloth(.4),a-.42,.030 if near else .012)
# 2 across the street, one clean push
W=s3a-s2; m.wind(s2,s3a,.075); far=lambda t:np.interp(t,[0,.4,W],[1,1,.42]); m.add(engine(W,lambda t:1750+140*np.sin(t*2.1)-60*t,lambda t:.95-.05*t)*far(np.arange(int(W*SR))/SR),s2,.10,.15,.25,2600); m.add(blade(W,lambda t:far(t)*(.85+.15*np.sin(t*7))),s2,.115,.15,.3,3600); m.add(chop(),s2+.45,.20,-.4,.3); m.add(crunch(.2),s2+.5,.10,-.4); m.add(breath(.8),s2+1.5,.026,-.3)
# 3 it stops beside him
W=s3b-s3a; m.wind(s3a,s3b,.075); t=np.arange(int(W*SR))/SR; m.add(engine(W,lambda t:np.interp(t,[0,.9,1.55,1.8,W],[1350,1050,720,680,680]),lambda t:np.interp(t,[0,1.2,1.6,W],[.55,.25,.12,.12]))*np.interp(t,[0,1.1,W],[.7,1,1]),s3a,.15,0,.12); m.add(nz(len(t),300,2600)*np.interp(t,[0,.5,1.35,1.62,W],[.7,1,.35,0,0])*grains(W,260,200,2600).clip(-1,1)*2,s3a,.10)
b=int(.42*SR); u=np.arange(b)/b; m.add(norm(np.sin(2*np.pi*(1480*u*.42-60*u*u))+.4*np.sin(2*np.pi*2230*u*.42))*np.sin(np.pi*u)**1.2*(.7+.3*np.sin(2*np.pi*31*u*.42)),s3a+1.18,.012,0,.3); m.add(thud(.3),s3a+1.60,.10)
# 4 "I'm good"
W=s5-s3b; m.wind(s3b,s5,.08); TL=2.75; t=np.arange(int(W*SR))/SR; g=np.interp(t,[0,TL,TL+.7,TL+2.0,TL+3.4,W],[1,1,1.15,.42,.12,.05]); m.add(engine(W,lambda t:np.interp(t,[0,TL,TL+.5,TL+1.1,TL+1.3,TL+2.6,W],[680,680,1350,1900,1350,1800,1700]),lambda t:np.interp(t,[0,TL,TL+.4,TL+3,W],[.12,.12,.9,.7,.6]))*g,s3b,.135,-.25,.15); m.add(nz(len(t),250,2600)*np.interp(t,[0,TL,TL+.6,TL+1.6,TL+3,W],[0,0,1,.6,.1,0]),s3b,.055,-.4)
m.add(cloth(.45),s3b+.28,.055,.2); m.add(cloth(.5),s3b+2.6,.040,.2); m.add(cloth(.35),s3b+4.62,.075,.2); m.add(crunch(.16),s3b+4.70,.09); m.add(oof(),s3b+4.66,.085); m.add(breath(.9),s3b+5.02,.030); m.add(breath(.7),s3b+6.75,.022)
# 5 in the cab
W=card-s5; t=np.arange(int(W*SR))/SR; e=np.interp(t,[0,.06,W-.25,W],[0,1,1,.35]); m.add(engine(W,lambda t:1420+60*np.sin(t*1.3),lambda t:.4+0*t,True)*e,s5,.085); m.add(nz(len(t),160,900)*e,s5,.045); m.add(nz(len(t),40,140)*(.7+.3*np.sin(t*9))*e,s5,.09)
for k in range(5):
    for a,q in((k*1.55,.8),(k*1.55+.62,1)):
        if a<W-.3: m.add(norm(nz(int(.5*SR),500,2200)*np.sin(np.pi*np.arange(int(.5*SR))/int(.5*SR))**1.3),s5+a+.06,.020*q,-.2 if q<1 else .2); m.add(thud(.16),s5+a,.055,0)
m.wind(card,end,.04)
# voice
dk=np.ones(m.n); VB_=np.zeros_like(m.b)
for p,a,b_,at in((VA,.0,7.65,.30),(VA,9.33,12.85,s2+.18),(VB,.10,1.66,s3a+1.10),(VB,1.76,3.24,s3b+.42),(VB,3.54,4.42,s3b+1.92),(VB,6.14,8.0,s3b+5.30)):
    x=voice(p,a,b_)*(1.45 if a>6 and p==VB else 1); i=int(at*SR); q=min(len(x),m.n-i); VB_[i:i+q]+=x[:q,None]*1.0; m.add(x,at,1); e=np.convolve(np.abs(x),np.ones(6000)/6000,'same'); e=np.clip(e/.05,0,1); q=min(len(e),m.n-i); dk[i:i+q]=np.minimum(dk[i:i+q],1-.35*e[:q]); print('voice',round(at,2),'to',round(at+b_-a,2))
dk=np.convolve(dk,np.ones(9600)/9600,'same'); dk2=1-(1-dk)*1.35; m.b=(m.b-VB_)*dk2[:,None]+VB_+mus*dk[:,None]; m.save(sys.argv[3],1.15,.05,.7)
