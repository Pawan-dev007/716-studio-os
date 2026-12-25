"""Synthesised sounds for Walt's Stop. Everything but the voice is made here."""
import numpy as np,wave
SR=48000; rs=np.random.RandomState(5)
def filt(x,lo=None,hi=None,o=2):
    f=np.fft.rfftfreq(len(x),1/SR); g=np.ones(len(f))
    if hi: g/=np.sqrt(1+(f/hi)**(2*o))
    if lo: g/=np.sqrt(1+(lo/np.maximum(f,1))**(2*o))
    return np.fft.irfft(np.fft.rfft(x)*g,len(x))
norm=lambda x:x/(np.abs(x).max()+1e-9)
def nz(n,lo,hi): return norm(filt(rs.randn(n),lo,hi))
class Mix:
    def __init__(s,D): s.n=int(D*SR); s.t=np.arange(s.n)/SR; s.b=np.zeros((s.n,2)); s.D=D
    def add(s,x,at,g=1,pan=0,verb=0,far=None):
        if far: x=filt(x,None,far)
        a=(pan+1)*np.pi/4; x=np.asarray(x); x=np.stack([x*np.cos(a),x*np.sin(a)],1)*1.41 if x.ndim==1 else x; i=int(at*SR)
        if i<0: x=x[-i:]; i=0
        m=min(len(x),s.n-i)
        if m>0: s.b[i:i+m]+=x[:m]*g
        if verb:
            for d,q in((.021,.5),(.034,.4),(.053,.3),(.079,.2)): s.add(filt(x[:,0],200,2600),at+d,g*verb*q,pan*-.6)
    def wind(s,a,b,g=.085,edge=.12,hi=1.):
        n=int((b-a)*SR); t=a+np.arange(n)/SR; sl=lambda f,p:.5+.5*np.sin(2*np.pi*f*t+p); w=np.stack([nz(n,90,420)*(.5+.5*sl(.31,q))+.25*hi*nz(n,500,1400)*sl(.23,q+1)**2 for q in(0,1.1)],1); w+=np.stack([nz(n,3500,9000) for _ in(0,1)],1)*.07*hi; e=np.minimum(1,np.minimum((t-a)/edge,(b-t)/edge)); s.add(w*e[:,None],a,g)
    def save(s,p,gain=1.15,fin=.05,fout=.4):
        m=s.b.copy(); i=int(fin*SR); m[:i]*=np.linspace(0,1,i)[:,None]; i=int(fout*SR); m[-i:]*=np.linspace(1,0,i)[:,None]; m=np.tanh(m*gain)*.9; o=wave.open(p,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m*32767).astype('<i2').tobytes()); print(p,'peak',round(np.abs(m).max(),2))
def env(n,a,d,c=3): t=np.arange(n)/SR; return np.clip(t/a,0,1)*np.exp(-np.maximum(t-a,0)/d*c)
def grains(d,rate,lo,hi,shape=None):
    n=int(d*SR); x=np.zeros(n+4000); k=int(rate*d)
    for p,g in zip(rs.randint(0,n,k),rs.rand(k)**2): m=rs.randint(300,2400); x[p:p+m]+=rs.randn(m)*np.exp(-np.arange(m)/m*5)*g
    x=norm(filt(x[:n],lo,hi)); return x*(shape(np.arange(n)/n) if shape else 1)
def scrape(d=.44): u=np.arange(int(d*SR))/int(d*SR); n=len(u); return norm((nz(n,900,5200)*(1+.5*np.sin(2*np.pi*(31*u*d+3*u*u)))+.5*nz(n,1700,2300)+.5*nz(n,180,600))*np.sin(np.pi*u**.7)**.8+.7*grains(d,240,400,4200,lambda q:np.sin(np.pi*q)))
def crunch(d=.20): n=int(d*SR); return norm(grains(d,420,300,3800,lambda q:np.sin(np.pi*q**.5))+.6*nz(n,70,260)*env(n,.01,d*.8))
def thud(d=.35): n=int(d*SR); return norm(nz(n,45,170)*env(n,.006,d)+.35*grains(d,260,500,3500,lambda q:np.exp(-5*q)))
def patter(d=.6): return grains(d,170,350,3000,lambda q:np.sin(np.pi*q**.6))
def breath(d=.55): n=int(d*SR); u=np.arange(n)/n; return nz(n,400,2200)*np.sin(np.pi*u)**1.5
def cloth(d=.5): n=int(d*SR); return norm(filt(rs.randn(n)*np.interp(np.arange(n),np.linspace(0,n,14),rs.rand(14)**1.5),350,5200))*np.sin(np.pi*np.arange(n)/n)**.7
def voice(p,a,b,lvl=.62):
    import subprocess; v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16).astype('f')/32768; f=int(.02*SR); v=v-v.mean(); v[:f]*=np.linspace(0,1,f); v[-f:]*=np.linspace(1,0,f); return filt(v,85)*lvl/VPK[p] if p in VPK else (VPK.__setitem__(p,np.abs(v).max()) or filt(v,85)*lvl/VPK[p])
VPK={}
def shovel(m,at,cut,near=True):
    # one shot of shovelling. b view: cycles start .15 s before the cut. a view: far away
    T=2.15; g=1 if near else .22; far=None if near else 1500; off=.15 if near else 0
    for k in range(-1,4):
        s=at+k*T-off; ev=[(s+.10,crunch(.22),.20,-.15),(s+.36,scrape(.42),.17,-.15),(s+.95,crunch(.12),.08,0),(s+1.50,patter(.35),.07,.4),(s+1.98,thud(.38),.24,.6),(s+1.12,breath(.42),.030,0)]
        for a,x,q,p in ev:
            if at-.02<=a<at+cut-.12: m.add(x,a,g*q,p,.25 if near else .6,far)
