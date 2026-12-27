"""Episode 3 sound: voice, the bus, wipers, wind, air brakes, the door, boots on snow, quiet piano. python ep3_sound.py e3.mp3 out.wav"""
import sys; from foley import *
VA=sys.argv[1]; F=[62,58,114,47,50,50,74,139,60]; S=np.cumsum([0]+F)/24; m=Mix(S[-1]); s1a,s1b,s2,s3a,s3m,s3b,s4,s5,card,end=S; print('cuts',S.round(2))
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
G(.15,(43,59,62,66),.7); G(s1b+.2,(48,60,64,71),.65); G(s2+.15,(40,55,59,64),.75); G(s2+2.6,(45,60,64,67),.55); G(s3a+.1,(47,59,62,66),.5,.5)
note(s3m+.1,40,.45); note(s3m+.1,47,.3,.2); note(s3m+1.0,53,.22,-.2); G(s3b+.45,(48,60,64,67),.62,.38); G(s4+.35,(43,62,66,71),.7,.34); G(s4+1.75,(50,66,69,74),.62,.34)
G(s5+.35,(48,64,67,71),.6,.34); G(s5+1.95,(43,59,62,67,74),.85,.30); G(s5+3.7,(48,64,71,76),.6,.4); [note(card+.05+i*.05,q,.62,(i-2)*.2) for i,q in enumerate((43,55,59,62,69))]; note(card+.95,74,.4,.3)
L=2**int(np.ceil(np.log2(len(pno)+3*SR))); wet=np.stack([np.fft.irfft(np.fft.rfft(pno[:,c],L)*np.fft.rfft(rv[c],L),L)[:len(pno)] for c in(0,1)],1); wet/=np.abs(wet).max(); dry=pno/np.abs(pno).max(); mus=(dry*.75+wet*.5)[:m.n]*.115

def tone(D): return np.arange(int(D*SR))/SR
def bus(D,rpm,load,cab): 
    x=engine(D,rpm,load,cab); t=tone(D); return norm(x+.30*norm(nz(len(t),30,95))*(.8+.2*np.sin(2*np.pi*rpm(t)/60*t%6.28)))
def air(D,q=5.,lo=1400): n=int(D*SR); t=np.arange(n)/SR; return norm(nz(n,lo,9000))*np.clip(t/.012,0,1)*np.exp(-t*q)*np.clip((D-t)/.05,0,1)
def wiper(a,b,g):   # rubber across wet glass, a soft knock at each end. same beat as the picture (1.35 s there and back)
    for k in range(int(a/.675),int(b/.675)+1):
        at=k*.675
        if a<=at<b-.35: n=int(.55*SR); u=np.arange(n)/n; m.add(norm(nz(n,420,1900)+.35*nz(n,2200,4200))*np.sin(np.pi*u)**1.4,at+.05,g,-.15 if k%2 else .15); m.add(thud(.14),at,g*1.7,0)
def coin(): n=int(.35*SR); t=np.arange(n)/SR; return norm(sum(np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,q in((3150,22),(4720,30),(6890,40))))
# 1 inside, driving
W=s2; t=tone(W); m.add(bus(W,lambda t:1080+45*np.sin(t*1.1)-160*np.clip(t-3.8,0,1.2),lambda t:.35+0*t,True),0,.115); m.add(nz(len(t),50,170)*(.75+.25*np.sin(t*8)),0,.055); m.add(nz(len(t),180,700),0,.022); m.wind(0,s2,.030); wiper(0,s2,.030)
for a in(1.35,3.05,4.2): m.add(grains(.35,60,900,3800,lambda q:np.exp(-5*q)),a,.012,.3)   # something loose rattles
# 2 the empty stop. it comes out of the snow and stops
W=s3a-s2; t=tone(W); far=np.interp(t,[0,2.6,4.1,W],[.16,.55,1,.9]); m.wind(s2,s3a,.150); m.add(bus(W,lambda t:np.interp(t,[0,3.,4.1,W],[1150,900,640,620]),lambda t:np.interp(t,[0,3.6,4.2,W],[.5,.2,.12,.12]),False)*far,s2,.125,.25,.25,2600); m.add(nz(len(t),260,2400)*np.interp(t,[0,2.2,3.9,4.2,W],[.05,.6,.5,0,0]),s2,.050,.25)
b=int(.7*SR); u=np.arange(b)/b; m.add(norm(np.sin(2*np.pi*(1180*u*.7-55*u*u))+.5*np.sin(2*np.pi*1770*u*.7))*np.sin(np.pi*u)**1.3*(.7+.3*np.sin(2*np.pi*27*u*.7)),s2+3.42,.011,.25,.35); m.add(air(.75,5.5),s2+4.18,.075,.25,.25)
# 3 inside, waiting. the engine idles, it is very quiet
W=s4-s3a; m.add(bus(W,lambda t:620+0*t,lambda t:.12+0*t,True),s3a,.085); m.wind(s3a,s4,.060); wiper(s3a,s3b,.016); wiper(s3b,s4,.020)
[m.add(thud(.10),s3a+a,.028,-.1) for a in(.36,.62,.88)]; m.add(cloth(.4),s3a+1.2,.030,-.1); m.add(cloth(.5),s3m+.35,.022,.3); m.add(breath(.7),s3m+1.0,.018,.3); m.add(cloth(.6),s3b+.30,.055,-.1); m.add(thud(.14),s3b+.36,.050,-.1); m.add(breath(.9),s3b+.95,.024)
# 4 down the street
W=s5-s4; m.wind(s4,s5,.115); m.add(bus(W,lambda t:620+0*t,lambda t:.12+0*t,True),s4,.060); wiper(s4,s5,.026)
for i in range(16):
    a=i*.189+.04
    if a<W-.1: m.add(crunch(.13),s4+a,.010+.014*a/W,.05,.3,2600)
# 5 at the door
W=card-s5; t=tone(W); m.wind(s5,card,.095); m.add(bus(W,lambda t:620+0*t,lambda t:.12+0*t,False),s5,.070,.35,.15,1500)
for a,g in((.02,.05),(.21,.07),(.40,.09),(.59,.11),(.78,.115),(.97,.11),(1.18,.10),(1.42,.09),(1.72,.07)): m.add(crunch(.17),s5+a,g,.05)
for a in(.30,.72,1.15,1.60,2.05): m.add(breath(.32),s5+a,.022,.05)
m.add(air(.95,3.6),s5+1.42,.085,.1,.2); m.add(scrape(.6),s5+1.55,.020,.1); m.add(thud(.22),s5+2.33,.12,.1); m.add(air(.30,12.),s5+2.36,.040,.1)
m.add(crunch(.16),s5+2.78,.060,.05); [m.add(step(.5),s5+a,g,.1,.15) for a,g in((3.25,.085),(3.90,.080),(4.50,.075),(5.15,.065))]; m.add(cloth(.5),s5+3.4,.030,.1); m.add(coin(),s5+5.45,.014,.15,.3); m.add(coin(),s5+5.58,.010,.15,.3)
m.wind(card,end,.05); m.add(bus(end-card,lambda t:620+0*t,lambda t:.1+0*t,False)*np.linspace(1,0,int((end-card)*SR)),card,.045,.2,.1,900)
# voice
dk=np.ones(m.n); VB_=np.zeros_like(m.b)
for a,b_,at in((0,4.60,.40),(5.72,10.35,5.12),(11.18,12.98,s3a+.12),(12.98,14.85,s3m+.08),(15.16,17.0,s3b+.22),(17.80,18.80,s5+1.98),(19.72,21.32,s5+3.85)):
    x=voice(VA,a,b_); r_=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same')); act=r_>.25*r_.max(); lv=np.sqrt((x[act]**2).mean()); tg=.135 if at<s3b else .120; x=x*min(3.6,tg/lv); x=np.tanh(x/.62)*.62; i=int(at*SR); q=min(len(x),m.n-i); VB_[i:i+q]+=x[:q,None]*1.0; m.add(x,at,1); e=np.convolve(np.abs(x),np.ones(6000)/6000,'same'); e=np.clip(e/.05,0,1); q=min(len(e),m.n-i); dk[i:i+q]=np.minimum(dk[i:i+q],1-.35*e[:q]); print('voice',round(at,2),'to',round(at+b_-a,2),'level',round(float(np.sqrt((x**2).mean())),3))
dk=np.convolve(dk,np.ones(9600)/9600,'same'); dk2=1-(1-dk)*1.35; m.b=(m.b-VB_)*dk2[:,None]+VB_+mus*dk[:,None]; 
for a,b_ in ((.4,4.9),(5.2,9.6),(9.95,11.6),(11.85,13.5),(14.05,15.7),(21.,21.8),(22.85,24.3)):
    i,j=int(a*SR),int(b_*SR); v=VB_[i:j].mean(1); o=(m.b-VB_)[i:j].mean(1); on=np.abs(v)>.02; print('voice over background dB',a,round(float(20*np.log10(np.sqrt((v[on]**2).mean())/np.sqrt((o**2).mean()))),1))
m.save(sys.argv[2],1.15,.05,.7)
