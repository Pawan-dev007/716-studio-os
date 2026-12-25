"""Episode 1 sound: voice, foley, city plow, quiet piano. python ep1_sound.py voice.mp3 out.wav"""
import sys; from foley import *; from foley import shovel as dig
VO=sys.argv[1]; F=[106,128,126,62,104,100,60]; S=np.cumsum([0]+F)/24; m=Mix(S[-1]); s1,s2,s3,s3w,s4,s5,card,end=S; print('cuts',S.round(2))
def step(hard=1): n=int(.22*SR); t=np.arange(n)/SR; return norm(np.sin(2*np.pi*(74*t+1.4*(1-np.exp(-t*40))))*np.exp(-t*26)+.35*nz(n,300,2400)*np.exp(-t*70)*hard)
def ting(f=2350,d=1.1): n=int(d*SR); t=np.arange(n)/SR; return norm(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,7),(1.51,.6,10),(2.36,.45,14),(3.9,.3,22))))
def click(): n=int(.05*SR); t=np.arange(n)/SR; return norm(nz(n,1200,6000)*np.exp(-t*160)+.6*np.sin(2*np.pi*420*t)*np.exp(-t*90))
def creak(d=1.1): n=int(d*SR); u=np.arange(n)/n; f=95+55*np.sin(np.pi*u)+9*np.sin(2*np.pi*3.1*u*d); ph=np.cumsum(f)/SR; p=(np.mod(ph,1)<.10).astype('f'); return norm(filt(p*(1+.4*rs.randn(n)),500,2600))*np.sin(np.pi*u)**.6*(.55+.45*np.sin(2*np.pi*2.3*u+1))
def plow(D,near,pan,dop):
    n=int(D*SR); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(46*dop(t))/SR; eng=np.tanh(1.9*(np.sin(ph)+.7*np.sin(2*ph+.4)+.5*np.sin(3*ph)+.35*np.sin(4.5*ph)+.25*rs.randn(n))); eng=norm(filt(eng,38,650)); chat=1+.5*np.sin(2*np.pi*23*t+2*np.sin(2*np.pi*5*t)); scr=norm(nz(n,700,3800)*chat+.5*norm(filt(rs.randn(n),1650,2100,4))*chat); g=near(t); p=pan(t); a=(p+1)*np.pi/4; x=eng*.34*g+scr*.17*g**1.6+nz(n,250,5000)*.13*g**1.6; return np.stack([x*np.cos(a),x*np.sin(a)],1)
# quiet felt piano
def key(mi,vel=1,d=4.5):
    n=int(d*SR); t=np.arange(n)/SR; f=440*2**((mi-69)/12); x=sum((1/k**1.55)*np.exp(-k*.18)*np.sin(2*np.pi*f*k*np.sqrt(1+.00035*k*k)*t+k)*(.7*np.exp(-t*(1.1+.35*k)*(f/220)**.4)+.3*np.exp(-t*.45*(f/220)**.4)) for k in range(1,11)); a=np.clip(t/.006,0,1); return (x*a+.05*filt(rs.randn(n),120,900)*np.exp(-t*55))*vel*np.clip((d-t)/.6,0,1)
rv=[filt(rs.randn(int(2.2*SR)),180,3600)*np.exp(-np.arange(int(2.2*SR))/SR*2.6) for _ in(0,1)]; pno=np.zeros((m.n+SR*3,2))
def note(at,mi,vel=1,pan=0): x=key(mi,vel); i=int(at*SR); e=min(len(x),len(pno)-i); a=(pan+1)*np.pi/4; pno[i:i+e,0]+=x[:e]*np.cos(a); pno[i:i+e,1]+=x[:e]*np.sin(a)
G=lambda at,ns,v=.8,gap=.42:[note(at+i*gap,q,v*(1 if i==0 else .72),(-.25,.0,.15,.3,.1)[i%5]) for i,q in enumerate(ns)]
G(.15,(43,59,62,66),.8); G(s1+2.35,(40,59,64,67),.7); G(s2+.35,(48,60,64,71),.85); G(s2+2.75,(50,62,66,69),.75); G(s3+.2,(43,59,62,66),.7); G(s3+2.7,(40,59,67),.65); G(s3w+.25,(48,64,71),.75,.5)
note(s5+.55,43,.55); note(s5+3.55,59,.45); [note(card+.05+i*.05,q,.62,(i-2)*.2) for i,q in enumerate((43,55,59,62,69))]; note(card+.95,74,.4,.3)
L=2**int(np.ceil(np.log2(len(pno)+3*SR))); wet=np.stack([np.fft.irfft(np.fft.rfft(pno[:,c],L)*np.fft.rfft(rv[c],L),L)[:len(pno)] for c in(0,1)],1); wet/=np.abs(wet).max(); dry=pno/np.abs(pno).max(); mus=(dry*.75+wet*.5)[:m.n]*.115
# 1 kitchen
t=np.arange(int((s2)*SR))/SR; hum=(np.sin(2*np.pi*60*t)+.5*np.sin(2*np.pi*120*t)+.12*nz(len(t),200,900))*.010*np.interp(t,[0,.2,s2-.05,s2],[0,1,1,0]); m.add(hum,0,1); m.add(filt(nz(int(s2*SR),80,300),None,260)*.05,0,1)
for i in range(5): m.add(click(),.32+i,.016 if i%2 else .011,-.5,.4)
for a in(.45,.95,1.42): m.add(step(.5),a,.085,.5,.3)
m.add(cloth(.45),1.78,.05,.1); m.add(cloth(.75),2.25,.085,.15,.2); m.add(ting(),2.44,.045,.1,.4); m.add(ting(1900,.7),2.62,.016,.1,.4)
for a in(3.0,3.55,4.05): m.add(step(.5),a,.07,.7,.3)
# 2 front door
W2=s3-s2; n=int(W2*SR); t=np.arange(n)/SR; op=np.interp(t,[0,.45,1.75,W2],[.05,.07,1,.95])
w=nz(n,90,420)*.085*op+nz(n,500,1400)*.022*op**2+nz(n,3500,9000)*.006*op**2; m.add(w,s2,1); m.add(click(),s2+.40,.16,-.2,.3); m.add(click(),s2+.50,.10,-.2,.3); m.add(creak(1.15),s2+.55,.040,-.3,.5); m.add(step(.7),s2+3.0,.10,0,.3); m.add(step(.7),s2+3.65,.10,0,.3); m.add(breath(.7),s2+2.2,.022)
# 3 shovelling
m.wind(s3,s4,.085); dig(m,s3,s3w-s3); dig(m,s3w,s4-s3w,False)
# 4 the plow
m.wind(s4,s5,.08); m.add(scrape(.25),s4+.32,.06); m.add(breath(.7),s4+.85,.035); TP=1.62; D4=s5-s4
near=lambda t:np.exp(-((t-TP)/np.where(t<TP,.62,.60))**2)*1.0+.13*np.exp(-np.maximum(t-TP,0)/1.3)*(t>TP*.0)*np.clip(t/1.2,0,1); pan=lambda t:np.clip((TP-t)*1.1,-.85,.85); dop=lambda t:1.05-.10/(1+np.exp(-(t-TP)*6)); m.add(plow(D4+.9,near,pan,dop),s4,1.5)
b=int(1.0*SR); u=np.arange(b)/b; m.add(nz(b,120,2600)*np.sin(np.pi*u**.6)**1.4,s4+TP-.30,.30,0)
for a,g in((1.55,.5),(1.78,.42),(1.96,.36),(2.14,.26),(2.35,.15)): m.add(thud(.45),s4+a,g,rs.uniform(-.4,.4))
m.add(patter(1.3),s4+1.9,.10); m.add(patter(.9),s4+2.8,.03); m.add(breath(.9),s4+3.35,.040)
# 5 his face
m.wind(s5,card,.085); m.add(breath(.55),s5+1.12,.030); m.add(breath(.6),s5+3.45,.018); m.wind(card,end,.04)
# voice
g=1; dk=np.ones(m.n)
for a,b_,at in((0,4.10,.35),(4.22,9.05,s2+.42),(9.5,16.0,s3+.63),(17.40,18.96,s5+1.76)):
    x=voice(VO,a,b_); m.add(x,at,1); i=int(at*SR); e=np.convolve(np.abs(x),np.ones(6000)/6000,'same'); e=np.clip(e/.05,0,1); q=min(len(e),m.n-i); dk[i:i+q]=np.minimum(dk[i:i+q],1-.35*e[:q]); print('voice',round(at,2),'to',round(at+b_-a,2))
dk=np.convolve(dk,np.ones(9600)/9600,'same'); m.b+=mus*dk[:,None]; m.save(sys.argv[2],1.15,.05,.7)
